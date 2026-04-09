"""Coordination checklist generator — produces structured JSON for logistics management."""

import json
import os
from src.config import OUTPUT_DIR
from src.memory.event_state import EventState


def save_checklist(event_state: EventState, checklist: dict) -> str:
    """Save the coordination checklist as a JSON file.

    Returns the path to the saved file.
    """
    workshop_dir = os.path.join(
        OUTPUT_DIR,
        _sanitize_filename(event_state.workshop_title or "workshop"),
    )
    os.makedirs(workshop_dir, exist_ok=True)

    filepath = os.path.join(workshop_dir, "coordination_checklist.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(checklist, f, indent=2, ensure_ascii=False)

    return filepath


def _parse_start_minutes(start_time: str) -> int:
    """Parse HH:MM string to total minutes since midnight."""
    try:
        h, m = start_time.strip().split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return 9 * 60


def _fmt_time(total_minutes: int) -> str:
    h, m = divmod(total_minutes, 60)
    return f"{h:02d}:{m:02d}"


def generate_day_of_runsheet(event_state: EventState) -> list[dict]:
    """Generate a time-indexed run sheet for event day from the module registry."""
    runsheet = []
    cumulative_minutes = 0
    start_offset = _parse_start_minutes(getattr(event_state, "start_time", "09:00"))

    for module in event_state.modules:
        end_minutes = cumulative_minutes + module.duration_minutes

        entry = {
            "time": f"{_fmt_time(start_offset + cumulative_minutes)} - {_fmt_time(start_offset + end_minutes)}",
            "module": module.title,
            "type": module.module_type,
            "duration_minutes": module.duration_minutes,
            "action_items": [],
        }

        if module.module_type == "setup":
            entry["action_items"] = [
                "Ensure all setup tools are accessible",
                "Have USB drives with offline installers ready",
                "Designate TAs to help with troubleshooting",
            ]
        elif module.module_type == "content":
            entry["action_items"] = [
                f"Instructor delivers: {module.title}",
                "Monitor time and signal 5-minute warning",
            ]
        elif module.module_type == "break":
            entry["action_items"] = [
                "Announce break duration",
                "Ensure refreshments are available",
            ]
        elif module.module_type == "lunch":
            entry["action_items"] = [
                "Direct attendees to lunch area",
                "Verify afternoon AV setup during break",
            ]
        elif module.module_type == "wrap_up":
            entry["action_items"] = [
                "Distribute feedback forms",
                "Share resource links and next steps",
                "Thank attendees and instructors",
            ]

        runsheet.append(entry)
        cumulative_minutes = end_minutes

    return runsheet


def generate_full_checklist(event_state: EventState, llm_checklist: dict) -> dict:
    """Generate the complete coordination checklist, merging LLM output with structured data."""
    checklist = {
        "workshop_title": event_state.workshop_title,
        "event_date": event_state.event_date or "TBD",
        "expected_attendees": event_state.expected_attendees,
        "venue": event_state.venue.venue_type,
    }

    if "pre_event_setup" in llm_checklist:
        checklist["pre_event_setup"] = llm_checklist["pre_event_setup"]
    else:
        checklist["pre_event_setup"] = _generate_default_pre_event_tasks(event_state)

    if "venue_readiness" in llm_checklist:
        checklist["venue_readiness"] = llm_checklist["venue_readiness"]
    else:
        checklist["venue_readiness"] = _generate_default_venue_checks(event_state)

    if "attendee_communications" in llm_checklist:
        checklist["attendee_communications"] = llm_checklist["attendee_communications"]
    else:
        checklist["attendee_communications"] = _generate_default_comms(event_state)

    checklist["day_of_runsheet"] = generate_day_of_runsheet(event_state)

    checklist["conflict_resolutions"] = [
        {
            "type": c.get("type", "UNKNOWN"),
            "severity": c.get("severity", "medium"),
            "description": c.get("description", ""),
            "suggested_resolution": c.get("suggested_resolution", ""),
        }
        for c in event_state.conflict_flags
        if not c.get("dismissed", False)
    ]

    checklist["outstanding_items"] = [
        {
            "id": item.id,
            "category": item.category,
            "description": item.description,
            "priority": item.priority,
            "assigned_to": item.assigned_to,
            "resolved": item.resolved,
        }
        for item in event_state.get_unresolved_items()
    ]

    return checklist


def _generate_default_pre_event_tasks(event_state: EventState) -> list[dict]:
    """Generate default pre-event setup tasks."""
    tasks = [
        {
            "task": "Send setup instructions to all registered attendees",
            "deadline": "T-7 days",
            "assigned_to": "organizer",
            "priority": "high",
            "status": "pending",
            "notes": "Include environment setup guide and prerequisites",
        },
        {
            "task": "Prepare USB drives with offline installers",
            "deadline": "T-3 days",
            "assigned_to": "IT support",
            "priority": "medium",
            "status": "pending",
            "notes": "Include all software packages that attendees may need to install",
        },
        {
            "task": "Test all code examples and exercises end-to-end",
            "deadline": "T-2 days",
            "assigned_to": "instructor",
            "priority": "high",
            "status": "pending",
            "notes": "Verify on all target operating systems",
        },
        {
            "task": "Confirm venue booking and AV equipment",
            "deadline": "T-3 days",
            "assigned_to": "organizer",
            "priority": "high",
            "status": "pending",
            "notes": "Verify projector, microphone, and power strip availability",
        },
    ]
    return tasks


def _generate_default_venue_checks(event_state: EventState) -> list[dict]:
    """Generate default venue readiness checks."""
    checks = [
        {
            "task": "Verify Wi-Fi network access and speed",
            "deadline": "T-1 day",
            "assigned_to": "IT support",
            "priority": "high",
            "status": "pending",
            "notes": f"Target: {event_state.venue.wifi_bandwidth_mbps} Mbps with {event_state.expected_attendees} users",
        },
        {
            "task": "Check power outlet availability and distribution",
            "deadline": "T-1 day",
            "assigned_to": "organizer",
            "priority": "high",
            "status": "pending",
            "notes": "Bring extension cords and power strips as backup",
        },
        {
            "task": "Test projector and screen visibility from all seats",
            "deadline": "Day of, 30 min before start",
            "assigned_to": "organizer",
            "priority": "medium",
            "status": "pending",
            "notes": "Use 18pt+ font for code display",
        },
    ]
    return checks


def _generate_default_comms(event_state: EventState) -> list[dict]:
    """Generate default attendee communication items."""
    comms = [
        {
            "task": "Send registration confirmation with workshop details",
            "deadline": "Upon registration",
            "assigned_to": "organizer",
            "priority": "high",
            "status": "pending",
            "notes": "Include date, time, location, and what to bring",
        },
        {
            "task": "Send environment setup guide",
            "deadline": "T-7 days",
            "assigned_to": "organizer",
            "priority": "high",
            "status": "pending",
            "notes": "Include step-by-step instructions and troubleshooting tips",
        },
        {
            "task": "Send day-before reminder with final logistics",
            "deadline": "T-1 day",
            "assigned_to": "organizer",
            "priority": "medium",
            "status": "pending",
            "notes": "Include parking/transit info, what to bring, and contact info for day-of questions",
        },
    ]
    return comms


def _sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename."""
    return "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in name.lower()).strip("_")[:50]
