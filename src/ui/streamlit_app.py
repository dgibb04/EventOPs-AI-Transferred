"""Streamlit web application for EventOps AI — the main user interface."""

import streamlit as st
import json
import os
import sys
import uuid
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.workflow.controller import WorkflowController
from src.output.curriculum_generator import save_curriculum_bundle, generate_full_bundle
from src.output.checklist_generator import save_checklist, generate_full_checklist
from src.rag.vector_store import build_vector_store, load_vector_store
from src.rag.user_document_processor import ingest_user_document, list_user_documents, delete_pathway_documents
from src.config import CHROMA_PERSIST_DIR, GITHUB_TOKEN, RESEND_API_KEY
from src.integrations.github_publisher import create_workshop_repo, validate_token, _sanitize_repo_name
from src.integrations.resend_email import send_schedule_emails


def init_session_state():
    """Initialize Streamlit session state variables."""
    if "pathway_id" not in st.session_state:
        st.session_state.pathway_id = str(uuid.uuid4())
    if "controller" not in st.session_state:
        st.session_state.controller = WorkflowController(pathway_id=st.session_state.pathway_id)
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
    if "dismissed_conflicts" not in st.session_state:
        st.session_state.dismissed_conflicts = {}
    elif isinstance(st.session_state.dismissed_conflicts, set):
        st.session_state.dismissed_conflicts = {}  # migrate old index-based format
    if "decomposition_done" not in st.session_state:
        st.session_state.decomposition_done = False
    if "github_repo_url" not in st.session_state:
        st.session_state.github_repo_url = ""
    # Migrate stale stage keys from older sessions
    if st.session_state.stage == "decomposition_review":
        st.session_state.stage = "decomposition"


def render_sidebar():
    """Render the sidebar with workflow progress and event state."""
    with st.sidebar:
        st.title("EventOps AI")
        st.markdown("---")

        st.subheader("Workflow Progress")
        stages = [
            ("input", "1. Input & Intake"),
            ("intake_review", "2. Review Intake"),
            ("clarification", "3. Clarification"),
            ("decomposition", "4. Module Design"),
            ("validation", "5. Validation"),
            ("generation", "6. Generation"),
            ("complete", "7. Complete"),
        ]

        stages_dict = dict(stages)
        current_index = next(
            (i for i, (k, _) in enumerate(stages) if k == st.session_state.stage), 0
        )
        for i, (stage_key, stage_name) in enumerate(stages):
            if st.session_state.stage == stage_key:
                st.markdown(f"**→ {stage_name}**")
            elif i < current_index:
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
            if "pathway_id" in st.session_state:
                delete_pathway_documents(st.session_state.pathway_id)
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

    # --- Reference document upload ---
    st.subheader("Reference Documents (optional)")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Format Templates**")
        st.caption("Documents that define output structure — e.g. your curriculum template, module format, house style. The LLM will follow these for layout and naming.")
        template_files = st.file_uploader(
            "Upload format templates",
            type=["pdf", "docx", "doc", "pptx", "txt"],
            accept_multiple_files=True,
            key="template_uploader",
            label_visibility="collapsed",
        )

    with col2:
        st.markdown("**Reference Content**")
        st.caption("Domain material the LLM should draw on — e.g. existing course notes, reading lists, technical docs. Treated as additional context about this specific case.")
        content_files = st.file_uploader(
            "Upload reference content",
            type=["pdf", "docx", "doc", "pptx", "txt"],
            accept_multiple_files=True,
            key="content_uploader",
            label_visibility="collapsed",
        )

    already_indexed = set(list_user_documents(st.session_state.pathway_id))

    def _process_uploads(files, doc_role):
        for f in files:
            if f.name in already_indexed:
                st.info(f"{f.name} already indexed.")
                continue
            with st.spinner(f"Processing {f.name}..."):
                try:
                    suffix = Path(f.name).suffix
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(f.read())
                        tmp_path = tmp.name
                    result = ingest_user_document(tmp_path, st.session_state.pathway_id, doc_role=doc_role)
                    os.unlink(tmp_path)
                    already_indexed.add(result["file"])
                    st.success(f"{result['file']} — {result['chunks_added']} chunks indexed as {doc_role}.")
                except Exception as e:
                    st.error(f"Failed to process {f.name}: {e}")

    if template_files:
        _process_uploads(template_files, "template")
    if content_files:
        _process_uploads(content_files, "content")

    existing_docs = list_user_documents(st.session_state.pathway_id)
    if existing_docs:
        st.markdown("**Indexed for this session:** " + ", ".join(f"`{d}`" for d in existing_docs))

    st.markdown("---")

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
                st.session_state.stage = "intake_review"
                st.rerun()
            except Exception as e:
                st.error(f"Error during intake: {str(e)}")


def render_intake_review_stage():
    """Render Stage 2: Review and correct the extracted intake data."""
    st.header("Step 2: Review Extracted Details")
    st.markdown(
        "Here's what was extracted from your description. "
        "Correct anything that's wrong or missing before moving on — or skip if everything looks right."
    )

    state = st.session_state.controller.get_state()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Title:** {state.workshop_title or '(not detected)'}")
        st.markdown(f"**Topic:** {state.workshop_topic or '(not detected)'}")
        st.markdown(f"**Audience:** {state.target_audience or '(not detected)'}")
        st.markdown(f"**Skill Level:** {state.audience_skill_level or '(not detected)'}")
        st.markdown(f"**Duration:** {state.total_duration_hours} hours")
    with col2:
        st.markdown(f"**Attendees:** {state.expected_attendees or '(not detected)'}")
        st.markdown(f"**Venue Type:** {state.venue.venue_type or '(not detected)'}")
        st.markdown(f"**Event Date:** {state.event_date or '(not detected)'}")
        st.markdown(f"**Start Time:** {state.start_time or '(not detected)'}")
        if state.learning_outcomes:
            st.markdown("**Learning Outcomes:**")
            for outcome in state.learning_outcomes:
                st.markdown(f"- {outcome}")

    if state.planned_sessions:
        st.markdown("**Planned Sessions (captured from your input):**")
        for s in state.planned_sessions:
            duration = f" — {s.get('duration_minutes')} min" if s.get('duration_minutes') else ""
            st.markdown(f"- **{s.get('title', 'Unnamed')}**{duration}: {s.get('description', '')}")
            if s.get('activities'):
                st.markdown(f"  - *Activities:* {s['activities']}")
            if s.get('outcomes'):
                st.markdown(f"  - *Outcomes:* {s['outcomes']}")

    st.markdown("---")

    with st.form("intake_review_form"):
        corrections = st.text_area(
            "Corrections (optional)",
            height=120,
            placeholder=(
                "Example: The duration is actually 4 hours, not 8. "
                "The audience is graduate students, not undergrads. "
                "Venue is a corporate training room with 50 Mbps Wi-Fi."
            ),
        )
        col1, col2 = st.columns(2)
        with col1:
            apply_btn = st.form_submit_button("Apply Corrections", type="primary")
        with col2:
            skip_btn = st.form_submit_button("Looks Good, Continue →")

    if apply_btn and corrections.strip():
        with st.spinner("Applying corrections..."):
            try:
                st.session_state.controller.step_apply_state_corrections(corrections)
                st.rerun()
            except Exception as e:
                st.error(f"Error applying corrections: {str(e)}")

    if skip_btn or (apply_btn and not corrections.strip()):
        st.session_state.stage = "clarification"
        st.rerun()


def render_clarification_stage():
    """Render Stage 2: Clarification questions and responses."""
    st.header("Step 3: Clarification Questions")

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
    """Render Stage 4: Module decomposition with inline review and corrections."""
    st.header("Step 4: Module Design")

    if not st.session_state.decomposition_done:
        st.markdown("Generating the workshop module structure...")
        with st.spinner("Breaking down your workshop into structured learning modules..."):
            try:
                st.session_state.controller.step_decomposition()
                st.session_state.decomposition_done = True
            except Exception as e:
                st.error(f"Error during decomposition: {str(e)}")
                return

    state = st.session_state.controller.get_state()

    st.success(f"{len(state.modules)} modules · {state.get_total_module_duration()} minutes total")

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

    st.markdown("---")

    with st.form("decomposition_corrections_form"):
        corrections = st.text_area(
            "Corrections (optional)",
            height=120,
            placeholder=(
                "Example: Make the setup module only 20 minutes. "
                "Split the hands-on lab into two separate modules. "
                "Add a 15-minute retrospective before the wrap-up."
            ),
        )
        col1, col2 = st.columns(2)
        with col1:
            apply_btn = st.form_submit_button("Apply Corrections", type="primary")
        with col2:
            proceed_btn = st.form_submit_button("Proceed to Validation →")

    if apply_btn:
        if corrections.strip():
            with st.spinner("Applying corrections to module schedule..."):
                try:
                    st.session_state.controller.step_apply_module_corrections(corrections)
                    st.rerun()
                except Exception as e:
                    st.error(f"Error applying corrections: {str(e)}")
        else:
            st.info("No corrections entered.")

    if proceed_btn:
        st.session_state.stage = "validation"
        st.rerun()


def _conflict_fingerprint(conflict: dict) -> tuple:
    """Stable identifier for a conflict across re-validation runs."""
    return (conflict.get("type", ""), conflict.get("description", ""))


def _apply_stored_dismissals(validation_result: dict, dismissed: dict) -> dict:
    """Re-apply previously dismissed conflicts to a fresh validation result."""
    for conflict in validation_result.get("conflicts", []):
        fp = _conflict_fingerprint(conflict)
        if fp in dismissed:
            conflict["dismissed"] = True
            conflict["resolution_note"] = dismissed[fp]
    return validation_result


def render_validation_stage():
    """Render Stage 6: Constraint validation with per-conflict resolution controls."""
    st.header("Step 6: Constraint Validation")

    # Only run validation if we don't have a result yet for this visit
    if not st.session_state.validation_result:
        st.markdown("Checking your workshop plan against venue and technical constraints...")
        with st.spinner("Validating constraints and identifying potential conflicts..."):
            try:
                _, validation_result = st.session_state.controller.step_validation()
                _apply_stored_dismissals(validation_result, st.session_state.dismissed_conflicts)
                st.session_state.validation_result = validation_result
            except Exception as e:
                st.error(f"Error during validation: {str(e)}")
                return

    validation_result = st.session_state.validation_result
    conflicts = validation_result.get("conflicts", [])
    recommendations = validation_result.get("recommendations", [])

    active_conflicts = [
        (i, c) for i, c in enumerate(conflicts)
        if not c.get("dismissed", False)
    ]

    if not active_conflicts:
        st.success("No active conflicts — plan is ready to proceed.")
    else:
        st.warning(f"{len(active_conflicts)} conflict(s) detected — review below before proceeding.")

    if conflicts:
        st.subheader("Detected Conflicts")
        for i, conflict in enumerate(conflicts):
            is_dismissed = conflict.get("dismissed", False)
            severity = conflict.get("severity", "medium")
            color = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(severity, "⚪")
            label = f"{color} [{severity.upper()}] {conflict.get('type', 'UNKNOWN')}: {conflict.get('description', '')[:80]}"
            if is_dismissed:
                label = f"~~{label}~~ ✓ Dismissed"

            with st.expander(label, expanded=not is_dismissed):
                st.markdown(f"**Type:** {conflict.get('type')}")
                st.markdown(f"**Severity:** {severity}")
                st.markdown(f"**Description:** {conflict.get('description')}")
                if conflict.get("affected_modules"):
                    st.markdown(f"**Affected Modules:** {', '.join(conflict['affected_modules'])}")
                st.markdown(f"**Suggested Resolution:** {conflict.get('suggested_resolution', 'No suggestion')}")

                if is_dismissed:
                    note = conflict.get("resolution_note", "")
                    if note:
                        st.info(f"Resolution note: {note}")
                else:
                    with st.form(f"dismiss_form_{i}"):
                        resolution_note = st.text_input(
                            "Resolution note (optional)",
                            placeholder="e.g. Will pre-download Docker images before event",
                            key=f"note_{i}",
                        )
                        if st.form_submit_button("Dismiss Conflict ✓"):
                            fp = _conflict_fingerprint(conflict)
                            st.session_state.dismissed_conflicts[fp] = resolution_note
                            st.session_state.controller.step_dismiss_conflict(i, resolution_note)
                            conflict["dismissed"] = True
                            conflict["resolution_note"] = resolution_note
                            st.rerun()

    if recommendations:
        st.subheader("Recommendations")
        for rec in recommendations:
            st.markdown(f"- {rec}")

    st.markdown("---")
    st.subheader("Make Adjustments")
    st.markdown(
        "Describe any changes to address remaining conflicts. "
        "Use the first box for event/venue details and the second for module schedule changes. "
        "After submitting you can re-run validation."
    )

    with st.form("validation_corrections_form"):
        state_corrections = st.text_area(
            "Event / Venue corrections (optional)",
            height=90,
            placeholder=(
                "Example: The venue actually has 100 Mbps Wi-Fi, not shared. "
                "Expected attendees is 20, not 40."
            ),
        )
        module_corrections = st.text_area(
            "Module schedule corrections (optional)",
            height=90,
            placeholder=(
                "Example: Split the hands-on lab into two 45-minute modules. "
                "Add a 15-minute break after mod_03. Remove the Docker module."
            ),
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            apply_and_revalidate = st.form_submit_button("Apply & Re-validate", type="primary")
        with col2:
            apply_only = st.form_submit_button("Apply Corrections Only")
        with col3:
            proceed_btn = st.form_submit_button("Proceed to Generation →")

    if apply_and_revalidate:
        with st.spinner("Applying corrections..."):
            try:
                if state_corrections.strip():
                    st.session_state.controller.step_apply_state_corrections(state_corrections)
                if module_corrections.strip():
                    st.session_state.controller.step_apply_module_corrections(module_corrections)
            except Exception as e:
                st.error(f"Error applying corrections: {str(e)}")
                st.stop()
        st.session_state.validation_result = {}
        st.rerun()

    if apply_only:
        if state_corrections.strip() or module_corrections.strip():
            with st.spinner("Applying corrections..."):
                try:
                    if state_corrections.strip():
                        st.session_state.controller.step_apply_state_corrections(state_corrections)
                    if module_corrections.strip():
                        st.session_state.controller.step_apply_module_corrections(module_corrections)
                    st.success("Corrections applied. Click 'Apply & Re-validate' to re-check conflicts, or proceed when ready.")
                except Exception as e:
                    st.error(f"Error applying corrections: {str(e)}")
        else:
            st.info("No corrections entered.")

    if proceed_btn:
        st.session_state.stage = "generation"
        st.rerun()


def render_generation_stage():
    """Render Stage 5: Artifact generation."""
    st.header("Step 7: Generating Deliverables")

    with st.spinner("Generating curriculum bundle and coordination checklist..."):
        try:
            curriculum_bundle, checklist, rag_sources = st.session_state.controller.step_generation()
            state = st.session_state.controller.get_state()

            full_bundle = generate_full_bundle(state, curriculum_bundle, rag_sources)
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

    if checklist.get("conflict_resolutions"):
        st.subheader("⚠️ Unresolved Conflict Flags")
        for flag in checklist["conflict_resolutions"]:
            priority = flag.get("priority", flag.get("severity", "medium"))
            st.warning(f"**[{priority.upper()}] {flag.get('task', flag.get('description', ''))}**")
            if flag.get("notes") or flag.get("suggested_resolution"):
                st.info(flag.get("notes") or flag.get("suggested_resolution"))

    # Event State Export
    st.subheader("💾 Event State Object")
    state_json = state.to_json()
    st.download_button(
        label="Download Event State JSON",
        data=state_json,
        file_name="event_state.json",
        mime="application/json",
    )

    # GitHub Repository Export
    st.markdown("---")
    st.subheader("GitHub Repository Export")

    if st.session_state.github_repo_url:
        st.success(f"Repository created: [{st.session_state.github_repo_url}]({st.session_state.github_repo_url})")
    else:
        token = GITHUB_TOKEN
        if not token:
            st.info(
                "Add `GITHUB_TOKEN=ghp_...` to your `.env` file to enable GitHub export. "
                "Generate a token at GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic), "
                "with the **repo** scope checked."
            )
        else:
            default_repo_name = _sanitize_repo_name(state.workshop_title or "workshop")
            repo_name_input = st.text_input(
                "Repository name",
                value=default_repo_name,
                help="Letters, numbers, and hyphens only. Will be auto-corrected if invalid.",
            )
            col1, col2 = st.columns([2, 1])
            with col1:
                make_private = st.checkbox("Make repository private", value=False)
            with col2:
                mark_as_template = st.checkbox("Mark as template repo", value=True)

            if st.button("Push to GitHub", type="primary"):
                with st.spinner("Creating GitHub repository and pushing files..."):
                    try:
                        is_valid, login_or_err = validate_token(token)
                        if not is_valid:
                            st.error(f"GitHub token error: {login_or_err}")
                        else:
                            result = create_workshop_repo(
                                token=token,
                                event_state=state,
                                curriculum_bundle=st.session_state.curriculum_bundle,
                                checklist=st.session_state.checklist,
                                private=make_private,
                                is_template=mark_as_template,
                                repo_name_override=repo_name_input.strip() or None,
                            )
                            st.session_state.github_repo_url = result["url"]
                            msg = (
                                f"Repository **{result['name']}** created with "
                                f"{len(result['files_pushed'])} files."
                            )
                            if result["issues_created"]:
                                msg += f" {len(result['issues_created'])} conflict issue(s) opened."
                            st.success(msg)
                            st.markdown(f"[Open repository]({result['url']})")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Failed to create repository: {str(e)}")

    st.markdown("---")
    st.subheader("Email Notifications")
    
    if not RESEND_API_KEY:
        st.info("Add `RESEND_API_KEY=re_...` to your `.env` file to enable email notifications via Resend.")
    else:
        st.markdown("Notify attendees about the workshop schedule and optionally share the generated GitHub repository link.")
        emails_input = st.text_area("Attendee Emails (one per line or comma-separated)", help="e.g. attendee@example.com, speaker@example.com")
        
        if st.button("Send Emails", type="primary"):
            # split by comma or newline
            import re
            emails = [e.strip() for e in re.split(r'[,\n]+', emails_input) if e.strip()]
            
            if not emails:
                st.warning("Please provide at least one valid email address.")
            else:
                with st.spinner("Sending emails via Resend..."):
                    try:
                        github_url = st.session_state.get("github_repo_url")
                        results = send_schedule_emails(
                            email_list=emails,
                            event_state=state,
                            checklist=st.session_state.checklist,
                            github_url=github_url
                        )
                        if results["success"] > 0:
                            st.success(f"Successfully sent {results['success']} email(s).")
                        if results["failed"] > 0:
                            st.error(f"Failed to send {results['failed']} email(s).")
                            for error in results["errors"]:
                                st.error(error)
                    except Exception as e:
                        st.error(f"An error occurred while sending emails: {e}")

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
        "intake_review": render_intake_review_stage,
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
