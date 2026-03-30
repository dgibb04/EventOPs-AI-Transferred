"""Tests for the output generators (curriculum and checklist)."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.memory.event_state import EventState, LearningModule, VenueConstraints
from src.output.curriculum_generator import (
    generate_schedule_table,
    generate_overview_page,
    generate_module_page,
    generate_full_bundle,
)
from src.output.checklist_generator import (
    generate_day_of_runsheet,
    generate_full_checklist,
)


def _create_sample_state():
    state = EventState(
        workshop_title="Intro to Machine Learning",
        workshop_topic="Machine Learning",
        target_audience="CS undergraduate students",
        audience_skill_level="beginner",
        total_duration_hours=6.0,
        event_date="2026-04-15",
        expected_attendees=35,
        learning_outcomes=["Understand ML basics", "Build a classification model"],
        venue=VenueConstraints(
            venue_type="University Lecture Hall",
            capacity=50,
            wifi_bandwidth_mbps=100,
            power_outlets_per_seat=0.5,
        ),
    )
    state.add_module(LearningModule(
        id="mod_01", title="Environment Setup", duration_minutes=60,
        module_type="setup", setup_requirements=["Python 3.x", "Anaconda"],
        learning_objectives=["Set up ML environment"],
    ))
    state.add_module(LearningModule(
        id="mod_02", title="Data Exploration", duration_minutes=60,
        module_type="content",
        learning_objectives=["Load and explore datasets"],
    ))
    state.add_module(LearningModule(
        id="mod_03", title="Morning Break", duration_minutes=15,
        module_type="break",
    ))
    state.add_module(LearningModule(
        id="mod_04", title="Classification", duration_minutes=75,
        module_type="content",
        learning_objectives=["Train a classification model"],
    ))
    return state


def test_schedule_table():
    state = _create_sample_state()
    table = generate_schedule_table(state)
    assert "Environment Setup" in table
    assert "Data Exploration" in table
    assert "|" in table


def test_overview_page():
    state = _create_sample_state()
    overview = generate_overview_page(state)
    assert "Intro to Machine Learning" in overview
    assert "Beginner" in overview
    assert "35" in overview


def test_module_page():
    state = _create_sample_state()
    page = generate_module_page(state.modules[1], 2)
    assert "Data Exploration" in page
    assert "60 minutes" in page


def test_full_bundle():
    state = _create_sample_state()
    bundle = generate_full_bundle(state, {})
    assert "overview.md" in bundle
    assert "setup_guide.md" in bundle
    assert len(bundle) >= 3  # overview + modules + setup guide


def test_day_of_runsheet():
    state = _create_sample_state()
    runsheet = generate_day_of_runsheet(state)
    assert len(runsheet) == 4
    assert runsheet[0]["module"] == "Environment Setup"
    assert runsheet[0]["type"] == "setup"


def test_full_checklist():
    state = _create_sample_state()
    state.conflict_flags = [
        {"type": "BANDWIDTH", "severity": "medium", "description": "Test conflict", "suggested_resolution": "Use USB drives"}
    ]
    checklist = generate_full_checklist(state, {})
    assert checklist["workshop_title"] == "Intro to Machine Learning"
    assert "pre_event_setup" in checklist
    assert "venue_readiness" in checklist
    assert "day_of_runsheet" in checklist
    assert len(checklist["conflict_flags"]) == 1


if __name__ == "__main__":
    test_schedule_table()
    test_overview_page()
    test_module_page()
    test_full_bundle()
    test_day_of_runsheet()
    test_full_checklist()
    print("All output generator tests passed!")
