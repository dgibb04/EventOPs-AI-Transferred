"""Streamlit web application for EventOps AI — the main user interface."""

import streamlit as st
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.workflow.controller import WorkflowController
from src.output.curriculum_generator import save_curriculum_bundle, generate_full_bundle
from src.output.checklist_generator import save_checklist, generate_full_checklist
from src.rag.vector_store import build_vector_store, load_vector_store
from src.config import CHROMA_PERSIST_DIR


def init_session_state():
    """Initialize Streamlit session state variables."""
    if "controller" not in st.session_state:
        st.session_state.controller = WorkflowController()
    if "stage" not in st.session_state:
        st.session_state.stage = "input"
    if "gaps" not in st.session_state:
        st.session_state.gaps = []
    if "questions" not in st.session_state:
        st.session_state.questions = ""
    if "validation_result" not in st.session_state:
        st.session_state.validation_result = {}
    if "curriculum_bundle" not in st.session_state:
        st.session_state.curriculum_bundle = {}
    if "checklist" not in st.session_state:
        st.session_state.checklist = {}
    if "error" not in st.session_state:
        st.session_state.error = ""


def render_sidebar():
    """Render the sidebar with workflow progress and event state."""
    with st.sidebar:
        st.title("EventOps AI")
        st.markdown("---")

        st.subheader("Workflow Progress")
        stages = [
            ("input", "1. Input & Intake"),
            ("clarification", "2. Clarification"),
            ("decomposition", "3. Module Design"),
            ("validation", "4. Validation"),
            ("generation", "5. Generation"),
            ("complete", "6. Complete"),
        ]

        for stage_key, stage_name in stages:
            if st.session_state.stage == stage_key:
                st.markdown(f"**→ {stage_name}**")
            elif stages.index((stage_key, stage_name)) < stages.index(
                (st.session_state.stage, dict(stages)[st.session_state.stage])
            ):
                st.markdown(f"~~{stage_name}~~  ✓")
            else:
                st.markdown(f"  {stage_name}")

        st.markdown("---")

        state = st.session_state.controller.get_state()
        if state.workshop_title:
            st.subheader("Event Summary")
            st.text(state.get_summary())

        st.markdown("---")
        if st.button("🔄 Reset Planning Session"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


def render_input_stage():
    """Render Stage 1: User input and intake."""
    st.header("Step 1: Describe Your Workshop")
    st.markdown(
        "Provide your workshop details below — topic, audience, duration, venue, "
        "and any instructor notes or raw planning materials."
    )

    with st.form("intake_form"):
        user_input = st.text_area(
            "Workshop Description",
            height=300,
            placeholder=(
                "Example: I'm planning a full-day Introduction to Machine Learning "
                "workshop for 35 undergraduate CS students. We have a university "
                "lecture hall booked for 7 hours. Students know basic Python but "
                "have no ML experience. I want to cover data preprocessing, "
                "classification with scikit-learn, and a brief intro to neural "
                "networks. The venue has Wi-Fi but it's shared with the whole building..."
            ),
        )
        submitted = st.form_submit_button("Begin Planning", type="primary")

    if submitted and user_input.strip():
        with st.spinner("Analyzing your input and extracting planning details..."):
            try:
                st.session_state.controller.step_intake(user_input)
                st.session_state.stage = "clarification"
                st.rerun()
            except Exception as e:
                st.error(f"Error during intake: {str(e)}")


def render_clarification_stage():
    """Render Stage 2: Clarification questions and responses."""
    st.header("Step 2: Clarification Questions")

    state = st.session_state.controller.get_state()
    st.info(f"**Workshop:** {state.workshop_title}\n\n**Topic:** {state.workshop_topic}")

    if not st.session_state.questions:
        with st.spinner("Generating clarification questions based on your input..."):
            try:
                st.session_state.questions = st.session_state.controller.step_clarification_questions()
            except Exception as e:
                st.error(f"Error generating questions: {str(e)}")
                return

    st.markdown("Please answer the following questions to refine the workshop plan:")
    st.markdown(st.session_state.questions)

    with st.form("clarification_form"):
        user_response = st.text_area(
            "Your Answers",
            height=200,
            placeholder="Answer the questions above. You can answer in natural language.",
        )

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("Submit Answers", type="primary")
        with col2:
            skipped = st.form_submit_button("Skip Clarification →")

    if submitted and user_response.strip():
        with st.spinner("Processing your responses..."):
            try:
                st.session_state.controller.step_clarification_response(user_response)
                st.session_state.stage = "decomposition"
                st.rerun()
            except Exception as e:
                st.error(f"Error processing responses: {str(e)}")

    if skipped:
        st.session_state.controller.get_state().workflow_stage = "decomposition"
        st.session_state.stage = "decomposition"
        st.rerun()


def render_decomposition_stage():
    """Render Stage 3: Module decomposition and sequencing."""
    st.header("Step 3: Module Decomposition")
    st.markdown("Generating the workshop module structure...")

    with st.spinner("Breaking down your workshop into structured learning modules..."):
        try:
            st.session_state.controller.step_decomposition()
        except Exception as e:
            st.error(f"Error during decomposition: {str(e)}")
            return

    state = st.session_state.controller.get_state()

    st.success(f"Generated {len(state.modules)} modules ({state.get_total_module_duration()} minutes total)")

    for i, module in enumerate(state.modules, 1):
        icon = {
            "setup": "🔧", "content": "📚", "break": "☕",
            "lunch": "🍽️", "wrap_up": "🎯",
        }.get(module.module_type, "📄")

        with st.expander(f"{icon} Module {i}: {module.title} ({module.duration_minutes} min)"):
            st.markdown(f"**Type:** {module.module_type}")
            st.markdown(f"**Duration:** {module.duration_minutes} minutes")
            if module.learning_objectives:
                st.markdown("**Learning Objectives:**")
                for obj in module.learning_objectives:
                    st.markdown(f"- {obj}")
            if module.description:
                st.markdown(f"**Description:** {module.description}")
            if module.dependencies:
                st.markdown(f"**Dependencies:** {', '.join(module.dependencies)}")
            if module.bandwidth_requirements:
                st.markdown(f"**Bandwidth:** {module.bandwidth_requirements}")

    if st.button("Proceed to Validation →", type="primary"):
        st.session_state.stage = "validation"
        st.rerun()


def render_validation_stage():
    """Render Stage 4: Constraint validation."""
    st.header("Step 4: Constraint Validation")
    st.markdown("Checking your workshop plan against venue and technical constraints...")

    with st.spinner("Validating constraints and identifying potential conflicts..."):
        try:
            _, validation_result = st.session_state.controller.step_validation()
            st.session_state.validation_result = validation_result
        except Exception as e:
            st.error(f"Error during validation: {str(e)}")
            return

    is_valid = validation_result.get("is_valid", True)
    conflicts = validation_result.get("conflicts", [])
    recommendations = validation_result.get("recommendations", [])

    if is_valid:
        st.success("Plan validation passed! No critical conflicts detected.")
    else:
        st.warning("Conflicts detected — review the items below before proceeding.")

    if conflicts:
        st.subheader("Detected Conflicts")
        for conflict in conflicts:
            severity = conflict.get("severity", "medium")
            color = {
                "critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"
            }.get(severity, "⚪")

            with st.expander(f"{color} [{severity.upper()}] {conflict.get('type', 'UNKNOWN')}: {conflict.get('description', '')[:80]}"):
                st.markdown(f"**Type:** {conflict.get('type')}")
                st.markdown(f"**Severity:** {severity}")
                st.markdown(f"**Description:** {conflict.get('description')}")
                if conflict.get("affected_modules"):
                    st.markdown(f"**Affected Modules:** {', '.join(conflict['affected_modules'])}")
                st.markdown(f"**Suggested Resolution:** {conflict.get('suggested_resolution', 'No suggestion')}")

    if recommendations:
        st.subheader("Recommendations")
        for rec in recommendations:
            st.markdown(f"- {rec}")

    if st.button("Generate Deliverables →", type="primary"):
        st.session_state.stage = "generation"
        st.rerun()


def render_generation_stage():
    """Render Stage 5: Artifact generation."""
    st.header("Step 5: Generating Deliverables")

    with st.spinner("Generating curriculum bundle and coordination checklist..."):
        try:
            curriculum_bundle, checklist = st.session_state.controller.step_generation()
            state = st.session_state.controller.get_state()

            full_bundle = generate_full_bundle(state, curriculum_bundle)
            full_checklist = generate_full_checklist(state, checklist)

            bundle_path = save_curriculum_bundle(state, full_bundle)
            checklist_path = save_checklist(state, full_checklist)

            st.session_state.curriculum_bundle = full_bundle
            st.session_state.checklist = full_checklist
            st.session_state.bundle_path = bundle_path
            st.session_state.checklist_path = checklist_path
            st.session_state.stage = "complete"
            st.rerun()
        except Exception as e:
            st.error(f"Error during generation: {str(e)}")


def render_complete_stage():
    """Render the completion stage with generated artifacts."""
    st.header("Planning Complete!")
    st.success("Your workshop planning deliverables have been generated.")

    state = st.session_state.controller.get_state()

    # Curriculum Bundle
    st.subheader("📄 Curriculum Bundle (Markdown)")
    bundle = st.session_state.curriculum_bundle

    for filename, content in bundle.items():
        with st.expander(f"📝 {filename}"):
            st.markdown(content)
            st.download_button(
                label=f"Download {filename}",
                data=content,
                file_name=filename,
                mime="text/markdown",
                key=f"dl_{filename}",
            )

    # Coordination Checklist
    st.subheader("📋 Coordination Checklist (JSON)")
    checklist = st.session_state.checklist

    checklist_json = json.dumps(checklist, indent=2, ensure_ascii=False)
    with st.expander("View Full Checklist JSON"):
        st.json(checklist)

    st.download_button(
        label="Download Checklist JSON",
        data=checklist_json,
        file_name="coordination_checklist.json",
        mime="application/json",
    )

    # Display key sections
    if "day_of_runsheet" in checklist:
        st.subheader("📅 Day-Of Run Sheet")
        for entry in checklist["day_of_runsheet"]:
            st.markdown(f"**{entry['time']}** — {entry['module']} ({entry['type']})")
            for action in entry.get("action_items", []):
                st.markdown(f"  - {action}")

    if checklist.get("conflict_flags"):
        st.subheader("⚠️ Unresolved Conflict Flags")
        for flag in checklist["conflict_flags"]:
            st.warning(f"**[{flag['severity'].upper()}] {flag['type']}:** {flag['description']}")
            if flag.get("suggested_resolution"):
                st.info(f"Suggested: {flag['suggested_resolution']}")

    # Event State Export
    st.subheader("💾 Event State Object")
    state_json = state.to_json()
    st.download_button(
        label="Download Event State JSON",
        data=state_json,
        file_name="event_state.json",
        mime="application/json",
    )

    st.markdown("---")
    st.markdown(
        f"**Output saved to:** `{st.session_state.get('bundle_path', 'output_artifacts/')}`"
    )


def check_vector_store():
    """Check if vector store exists and offer to build it."""
    if not os.path.exists(CHROMA_PERSIST_DIR) or not os.listdir(CHROMA_PERSIST_DIR):
        st.warning("Knowledge base has not been indexed yet.")
        if st.button("Build Knowledge Base Index", type="primary"):
            with st.spinner("Building vector store from knowledge base documents... This may take a minute."):
                try:
                    build_vector_store()
                    st.success("Knowledge base indexed successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error building vector store: {str(e)}")
        return False
    return True


def main():
    """Main Streamlit application entry point."""
    st.set_page_config(
        page_title="EventOps AI — Workshop Planner",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_session_state()
    render_sidebar()

    st.title("🎓 EventOps AI — Workshop Planning Assistant")
    st.markdown(
        "Transform unstructured workshop ideas into structured, deployment-ready "
        "curriculum and logistics plans — powered by RAG and agentic AI."
    )
    st.markdown("---")

    if not check_vector_store():
        return

    stage_renderers = {
        "input": render_input_stage,
        "clarification": render_clarification_stage,
        "decomposition": render_decomposition_stage,
        "validation": render_validation_stage,
        "generation": render_generation_stage,
        "complete": render_complete_stage,
    }

    renderer = stage_renderers.get(st.session_state.stage, render_input_stage)
    renderer()


if __name__ == "__main__":
    main()
