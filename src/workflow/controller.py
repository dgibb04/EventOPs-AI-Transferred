"""Workflow Controller — the central orchestrator for the EventOps AI multi-step planning pipeline."""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import GOOGLE_API_KEY, LLM_MODEL
from src.memory.event_state import EventState, LearningModule, VenueConstraints, OutstandingItem
from src.rag.retriever import (
    retrieve_relevant_context,
    retrieve_setup_guides,
    retrieve_syllabus_templates,
    retrieve_venue_constraints,
    retrieve_scheduling_guidelines,
    retrieve_accessibility_standards,
    retrieve_user_templates,
    retrieve_user_content,
    retrieve_user_planning_details,
)
from src.workflow.prompts import (
    INTAKE_SYSTEM_PROMPT,
    CLARIFICATION_SYSTEM_PROMPT,
    MODULE_DECOMPOSITION_PROMPT,
    CONSTRAINT_VALIDATION_PROMPT,
    ARTIFACT_GENERATION_PROMPT,
    CHECKLIST_GENERATION_PROMPT,
    STATE_CORRECTION_PROMPT,
    MODULE_CORRECTION_PROMPT,
)


def get_llm():
    """Initialize the LLM."""
    return ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=GOOGLE_API_KEY,
        max_output_tokens=4096,
        temperature=0.3,
    )


def _invoke_llm(system_prompt: str, user_message: str) -> str:
    """Invoke the LLM with a system prompt and user message."""
    llm = get_llm()
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message),
    ]
    response = llm.invoke(messages)
    content = response.content
    if isinstance(content, list):
        content = "".join(
            part["text"] if isinstance(part, dict) else str(part)
            for part in content
        )
    return content


def _parse_json_response(response: str) -> dict | list:
    """Parse a JSON response from the LLM, handling markdown code blocks."""
    text = response.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]  # Remove opening ```json
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)


# ─── Stage 1: Semantic Parsing and Intake ─────────────────────────────────────

def run_intake(user_input: str, event_state: EventState, pathway_id: str | None = None) -> tuple[EventState, list[str]]:
    """Stage 1: Parse unstructured user input into structured event planning data.

    Also queries any user-uploaded documents for the pathway so that planning
    details embedded in uploaded files are extracted even if the free-text
    description is sparse.

    Returns the updated event state and a list of identified information gaps.
    """
    user_doc_context = retrieve_user_planning_details(pathway_id)

    if user_doc_context["context"]:
        augmented_input = (
            f"{user_input.strip()}\n\n"
            f"---\nThe following planning details were extracted from uploaded documents "
            f"and should be treated as authoritative:\n\n"
            f"{user_doc_context['context']}"
        )
    else:
        augmented_input = user_input

    response = _invoke_llm(INTAKE_SYSTEM_PROMPT, augmented_input)
    parsed = _parse_json_response(response)

    event_state.workshop_title = parsed.get("workshop_title", "")
    event_state.workshop_topic = parsed.get("workshop_topic", "")
    event_state.target_audience = parsed.get("target_audience", "")
    event_state.audience_skill_level = parsed.get("audience_skill_level", "beginner")
    event_state.total_duration_hours = parsed.get("total_duration_hours", 0)
    event_state.event_date = parsed.get("event_date", "")
    if parsed.get("start_time"):
        event_state.start_time = parsed["start_time"]
    event_state.learning_outcomes = parsed.get("learning_outcomes", [])
    event_state.expected_attendees = parsed.get("expected_attendees", 0)
    event_state.instructor_notes = parsed.get("instructor_notes_summary", "")
    if parsed.get("planned_sessions"):
        event_state.planned_sessions = parsed["planned_sessions"]

    venue_type = parsed.get("venue_type", "")
    if venue_type:
        event_state.venue.venue_type = venue_type

    gaps = parsed.get("identified_gaps", [])
    event_state.workflow_stage = "clarification"

    return event_state, gaps


# ─── Stage 2: Interactive Clarification ───────────────────────────────────────

def generate_clarification_questions(event_state: EventState, gaps: list[str]) -> str:
    """Stage 2: Generate clarifying questions based on identified gaps.

    Returns the formatted questions as a string for display to the user.
    """
    rag_context = retrieve_relevant_context(
        f"{event_state.workshop_topic} workshop planning constraints"
    )

    prompt = CLARIFICATION_SYSTEM_PROMPT.format(
        event_state=event_state.get_summary(),
        gaps="\n".join(f"- {g}" for g in gaps),
        rag_context=rag_context["context"],
    )

    questions = _invoke_llm(prompt, "Generate clarifying questions for the workshop organizer.")
    return questions


def process_clarification_response(
    event_state: EventState, questions: str, user_response: str
) -> EventState:
    """Process the user's responses to clarification questions and update the event state."""
    update_prompt = f"""Based on the user's responses to clarification questions, extract and return a JSON object with any updated fields.

Questions asked:
{questions}

User's responses:
{user_response}

Current state:
{event_state.get_summary()}

Return a JSON object with ONLY the fields that should be updated. Possible fields:
- audience_skill_level: string
- total_duration_hours: number
- expected_attendees: number
- event_date: string
- venue_type: string
- venue_wifi_bandwidth_mbps: number
- venue_capacity: number
- venue_power_outlets_per_seat: number
- venue_firewall_restrictions: list of strings
- additional_learning_outcomes: list of strings
- additional_notes: string

Only include fields that were actually addressed in the user's response."""

    response = _invoke_llm(
        "You extract structured data from conversational responses. Return ONLY valid JSON.",
        update_prompt,
    )

    updates = _parse_json_response(response)

    if "audience_skill_level" in updates:
        event_state.audience_skill_level = updates["audience_skill_level"]
    if "total_duration_hours" in updates:
        event_state.total_duration_hours = updates["total_duration_hours"]
    if "expected_attendees" in updates:
        event_state.expected_attendees = updates["expected_attendees"]
    if "event_date" in updates:
        event_state.event_date = updates["event_date"]
    if "start_time" in updates:
        event_state.start_time = updates["start_time"]
    if "venue_type" in updates:
        event_state.venue.venue_type = updates["venue_type"]
    if "venue_wifi_bandwidth_mbps" in updates:
        event_state.venue.wifi_bandwidth_mbps = updates["venue_wifi_bandwidth_mbps"]
    if "venue_capacity" in updates:
        event_state.venue.capacity = updates["venue_capacity"]
    if "venue_power_outlets_per_seat" in updates:
        event_state.venue.power_outlets_per_seat = updates["venue_power_outlets_per_seat"]
    if "venue_firewall_restrictions" in updates:
        event_state.venue.firewall_restrictions = updates["venue_firewall_restrictions"]
    if "additional_learning_outcomes" in updates:
        event_state.learning_outcomes.extend(updates["additional_learning_outcomes"])
    if "additional_notes" in updates:
        event_state.instructor_notes += "\n" + updates.get("additional_notes", "")

    event_state.add_interaction(questions, user_response, "clarification")
    event_state.workflow_stage = "decomposition"

    return event_state


# ─── Stage 3: Module Decomposition and Sequencing ────────────────────────────

def run_module_decomposition(event_state: EventState, pathway_id: str | None = None) -> EventState:
    """Stage 3: Break down the workshop topic into discrete, sequential learning modules."""
    syllabus_context = retrieve_syllabus_templates(event_state.workshop_topic)
    scheduling_context = retrieve_scheduling_guidelines(
        event_state.audience_skill_level,
        str(event_state.total_duration_hours),
    )

    combined_context = (
        syllabus_context["context"] + "\n\n---\n\n" + scheduling_context["context"]
    )

    user_templates = retrieve_user_templates(pathway_id)
    user_content = retrieve_user_content(
        pathway_id,
        f"{event_state.workshop_topic} session plan activities exercises schedule agenda modules topics outcomes metrics",
        k=6,
    )

    prompt = MODULE_DECOMPOSITION_PROMPT.format(
        event_state=event_state.get_summary(),
        rag_context=combined_context,
        total_duration=event_state.total_duration_hours,
        skill_level=event_state.audience_skill_level,
        user_template_context=user_templates["context"] or "No format templates provided.",
        user_content_context=user_content["context"] or "No reference content provided.",
    )

    planned_sessions_text = ""
    if event_state.planned_sessions:
        session_lines = []
        for s in event_state.planned_sessions:
            duration = f" ({s.get('duration_minutes')} min)" if s.get('duration_minutes') else ""
            line = f"- {s.get('title', 'Unnamed')}{duration}: {s.get('description', '')}"
            if s.get('activities'):
                line += f" | Activities: {s['activities']}"
            if s.get('outcomes'):
                line += f" | Outcomes: {s['outcomes']}"
            session_lines.append(line)
        planned_sessions_text = (
            "\n\nORGANISER'S INTENDED SESSION PLAN — use this as the primary module structure:\n"
            + "\n".join(session_lines)
        )

    response = _invoke_llm(
        prompt,
        f"Decompose this workshop into modules: {event_state.workshop_topic}\n\n"
        f"Instructor notes: {event_state.instructor_notes}\n"
        f"Learning outcomes: {', '.join(event_state.learning_outcomes)}"
        f"{planned_sessions_text}",
    )

    modules_data = _parse_json_response(response)

    event_state.modules = []
    for mod in modules_data:
        module = LearningModule(
            id=mod["id"],
            title=mod["title"],
            description=mod.get("description", ""),
            duration_minutes=mod["duration_minutes"],
            module_type=mod.get("module_type", "content"),
            dependencies=mod.get("dependencies", []),
            learning_objectives=mod.get("learning_objectives", []),
            bandwidth_requirements=mod.get("bandwidth_requirements", ""),
            setup_requirements=mod.get("setup_requirements", []),
            hands_on_ratio=mod.get("hands_on_ratio", 0.5),
            notes=mod.get("notes", ""),
        )
        event_state.add_module(module)

    event_state.workflow_stage = "validation"
    return event_state


# ─── Stage 4: Constraint Validation and Conflict Resolution ──────────────────

def run_constraint_validation(event_state: EventState, pathway_id: str | None = None) -> tuple[EventState, dict]:
    """Stage 4: Validate the proposed schedule against venue and technical constraints."""
    venue_context = retrieve_venue_constraints(event_state.venue.venue_type)
    setup_context = retrieve_setup_guides(event_state.workshop_topic)
    accessibility_context = retrieve_accessibility_standards()

    combined_context = "\n\n---\n\n".join([
        venue_context["context"],
        setup_context["context"],
        accessibility_context["context"],
    ])

    user_content = retrieve_user_content(
        pathway_id,
        f"venue capacity wifi bandwidth power firewall technical requirements {event_state.workshop_topic}",
    )

    modules_json = json.dumps([m.model_dump() for m in event_state.modules], indent=2)
    venue_json = json.dumps(event_state.venue.model_dump(), indent=2)

    prompt = CONSTRAINT_VALIDATION_PROMPT.format(
        event_state=event_state.get_summary(),
        modules=modules_json,
        venue_constraints=venue_json,
        rag_context=combined_context,
        user_content_context=user_content["context"] or "No user-uploaded content available.",
    )

    response = _invoke_llm(prompt, "Validate the proposed workshop plan against all constraints.")
    validation_result = _parse_json_response(response)

    event_state.conflict_flags = validation_result.get("conflicts", [])

    for conflict in event_state.conflict_flags:
        if conflict.get("severity") in ("high", "critical"):
            event_state.add_outstanding_item(OutstandingItem(
                id=f"conflict_{len(event_state.outstanding_items) + 1}",
                category="venue" if conflict["type"] in ("BANDWIDTH", "POWER", "CAPACITY", "FIREWALL") else "content",
                description=conflict["description"],
                priority=conflict["severity"],
            ))

    event_state.workflow_stage = "generation"
    return event_state, validation_result


# ─── Correction Helpers (available after any stage) ─────────────────────────

def apply_state_corrections(event_state: EventState, user_corrections: str) -> EventState:
    """Apply free-text user corrections to the top-level event state fields."""
    prompt = STATE_CORRECTION_PROMPT.format(
        event_state=event_state.get_summary(),
        corrections=user_corrections,
    )
    response = _invoke_llm(
        "You extract structured data from correction requests. Return ONLY valid JSON.",
        prompt,
    )
    updates = _parse_json_response(response)

    if "workshop_title" in updates:
        event_state.workshop_title = updates["workshop_title"]
    if "workshop_topic" in updates:
        event_state.workshop_topic = updates["workshop_topic"]
    if "target_audience" in updates:
        event_state.target_audience = updates["target_audience"]
    if "audience_skill_level" in updates:
        event_state.audience_skill_level = updates["audience_skill_level"]
    if "total_duration_hours" in updates:
        event_state.total_duration_hours = updates["total_duration_hours"]
    if "event_date" in updates:
        event_state.event_date = updates["event_date"]
    if "expected_attendees" in updates:
        event_state.expected_attendees = updates["expected_attendees"]
    if "venue_type" in updates:
        event_state.venue.venue_type = updates["venue_type"]
    if "venue_wifi_bandwidth_mbps" in updates:
        event_state.venue.wifi_bandwidth_mbps = updates["venue_wifi_bandwidth_mbps"]
    if "venue_capacity" in updates:
        event_state.venue.capacity = updates["venue_capacity"]
    if "venue_power_outlets_per_seat" in updates:
        event_state.venue.power_outlets_per_seat = updates["venue_power_outlets_per_seat"]
    if "venue_firewall_restrictions" in updates:
        event_state.venue.firewall_restrictions = updates["venue_firewall_restrictions"]
    if "learning_outcomes" in updates:
        event_state.learning_outcomes = updates["learning_outcomes"]
    if "instructor_notes" in updates:
        event_state.instructor_notes = updates["instructor_notes"]

    event_state.add_interaction(
        "User applied corrections to extracted workshop details",
        user_corrections,
        "intake_review",
    )
    return event_state


def apply_module_corrections(event_state: EventState, user_corrections: str) -> EventState:
    """Apply free-text user corrections to the module list."""
    modules_json = json.dumps([m.model_dump() for m in event_state.modules], indent=2)
    prompt = MODULE_CORRECTION_PROMPT.format(
        modules=modules_json,
        corrections=user_corrections,
    )
    response = _invoke_llm(
        "You update workshop module structures based on correction instructions. Return ONLY valid JSON.",
        prompt,
    )
    modules_data = _parse_json_response(response)

    event_state.modules = []
    for mod in modules_data:
        module = LearningModule(
            id=mod["id"],
            title=mod["title"],
            description=mod.get("description", ""),
            duration_minutes=mod["duration_minutes"],
            module_type=mod.get("module_type", "content"),
            dependencies=mod.get("dependencies", []),
            learning_objectives=mod.get("learning_objectives", []),
            bandwidth_requirements=mod.get("bandwidth_requirements", ""),
            setup_requirements=mod.get("setup_requirements", []),
            hands_on_ratio=mod.get("hands_on_ratio", 0.5),
            notes=mod.get("notes", ""),
        )
        event_state.add_module(module)

    event_state.add_interaction(
        "User applied corrections to module schedule",
        user_corrections,
        "decomposition_review",
    )
    return event_state


# ─── Stage 5: Artifact Generation ────────────────────────────────────────────

def run_artifact_generation(event_state: EventState, pathway_id: str | None = None) -> tuple[dict, list[str]]:
    """Stage 5: Generate the deployment-ready curriculum bundle (Markdown files).

    Returns the curriculum bundle dict and the list of RAG source filenames used.
    """
    rag_context = retrieve_relevant_context(
        f"{event_state.workshop_topic} curriculum content setup guide"
    )

    # Also retrieve topic-specific sources for broader citation coverage
    topic_context = retrieve_relevant_context(
        f"{event_state.workshop_topic} workshop syllabus template scheduling pacing"
    )

    user_templates = retrieve_user_templates(pathway_id)
    user_content = retrieve_user_content(
        pathway_id,
        f"{event_state.workshop_topic} curriculum content setup guide",
    )

    # Merge contexts and deduplicate sources
    all_sources = list(set(
        rag_context["sources"] + topic_context["sources"]
        + user_templates["sources"] + user_content["sources"]
    ))
    combined_context = rag_context["context"] + "\n\n---\n\n" + topic_context["context"]

    prompt = ARTIFACT_GENERATION_PROMPT.format(
        event_state=event_state.to_json(),
        rag_context=combined_context,
        available_sources="\n".join(f"- {s}" for s in all_sources),
        user_template_context=user_templates["context"] or "No format templates provided.",
        user_content_context=user_content["context"] or "No reference content provided.",
    )

    response = _invoke_llm(
        prompt,
        "Generate the complete Markdown curriculum bundle for this workshop.",
    )

    curriculum_bundle = _parse_json_response(response)
    return curriculum_bundle, all_sources


def run_checklist_generation(event_state: EventState) -> dict:
    """Generate the coordination checklist (JSON export)."""
    active_conflicts = [
        c for c in event_state.conflict_flags
        if not c.get("dismissed", False)
    ]
    prompt = CHECKLIST_GENERATION_PROMPT.format(
        event_state=event_state.to_json(),
        conflicts=json.dumps(active_conflicts, indent=2),
    )

    response = _invoke_llm(
        prompt,
        "Generate the comprehensive coordination checklist for this workshop.",
    )

    checklist = _parse_json_response(response)
    return checklist


# ─── Full Pipeline ────────────────────────────────────────────────────────────

class WorkflowController:
    """Orchestrates the complete multi-step EventOps AI planning workflow."""

    def __init__(self, pathway_id: str | None = None):
        self.event_state = EventState()
        self.pathway_id = pathway_id
        self.gaps = []
        self.clarification_questions = ""
        self.validation_result = {}
        self.curriculum_bundle = {}
        self.coordination_checklist = {}
        self.rag_sources = []

    def step_intake(self, user_input: str) -> tuple[EventState, list[str]]:
        """Run Stage 1: Intake."""
        self.event_state, self.gaps = run_intake(user_input, self.event_state, self.pathway_id)
        return self.event_state, self.gaps

    def step_clarification_questions(self) -> str:
        """Run Stage 2a: Generate clarification questions."""
        self.clarification_questions = generate_clarification_questions(
            self.event_state, self.gaps
        )
        return self.clarification_questions

    def step_clarification_response(self, user_response: str) -> EventState:
        """Run Stage 2b: Process clarification responses."""
        self.event_state = process_clarification_response(
            self.event_state, self.clarification_questions, user_response
        )
        return self.event_state

    def step_apply_state_corrections(self, user_corrections: str) -> EventState:
        """Apply free-text corrections to the top-level event state fields."""
        self.event_state = apply_state_corrections(self.event_state, user_corrections)
        return self.event_state

    def step_apply_module_corrections(self, user_corrections: str) -> EventState:
        """Apply free-text corrections to the module schedule."""
        self.event_state = apply_module_corrections(self.event_state, user_corrections)
        return self.event_state

    def step_dismiss_conflict(self, conflict_index: int, note: str = "") -> EventState:
        """Dismiss a conflict flag with an optional resolution note."""
        if 0 <= conflict_index < len(self.event_state.conflict_flags):
            self.event_state.conflict_flags[conflict_index]["dismissed"] = True
            self.event_state.conflict_flags[conflict_index]["resolution_note"] = note
            # Resolve any matching outstanding item
            conflict_desc = self.event_state.conflict_flags[conflict_index].get("description", "")
            for item in self.event_state.outstanding_items:
                if conflict_desc and conflict_desc[:40] in item.description:
                    self.event_state.resolve_outstanding_item(item.id)
        self.event_state._update_timestamp()
        return self.event_state

    def step_decomposition(self) -> EventState:
        """Run Stage 3: Module Decomposition."""
        self.event_state = run_module_decomposition(self.event_state, self.pathway_id)
        return self.event_state

    def step_validation(self) -> tuple[EventState, dict]:
        """Run Stage 4: Constraint Validation."""
        self.event_state, self.validation_result = run_constraint_validation(
            self.event_state, self.pathway_id
        )
        return self.event_state, self.validation_result

    def step_generation(self) -> tuple[dict, dict, list[str]]:
        """Run Stage 5: Artifact Generation."""
        self.curriculum_bundle, self.rag_sources = run_artifact_generation(self.event_state, self.pathway_id)
        self.coordination_checklist = run_checklist_generation(self.event_state)
        self.event_state.workflow_stage = "complete"
        return self.curriculum_bundle, self.coordination_checklist, self.rag_sources

    def get_state(self) -> EventState:
        """Get the current event state."""
        return self.event_state
