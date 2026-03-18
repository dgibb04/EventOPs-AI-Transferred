"""Tests for the Event State Object."""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.memory.event_state import EventState, LearningModule, VenueConstraints, OutstandingItem


def test_create_event_state():
    state = EventState()
    assert state.workshop_title == ""
    assert state.workflow_stage == "intake"
    assert len(state.modules) == 0


def test_add_module():
    state = EventState()
    module = LearningModule(
        id="mod_01",
        title="Introduction",
        description="Welcome and overview",
        duration_minutes=30,
        module_type="content",
    )
    state.add_module(module)
    assert len(state.modules) == 1
    assert state.modules[0].title == "Introduction"


def test_get_total_duration():
    state = EventState()
    state.add_module(LearningModule(id="m1", title="A", duration_minutes=60))
    state.add_module(LearningModule(id="m2", title="B", duration_minutes=45))
    state.add_module(LearningModule(id="m3", title="Break", duration_minutes=15, module_type="break"))
    assert state.get_total_module_duration() == 120


def test_content_modules_filter():
    state = EventState()
    state.add_module(LearningModule(id="m1", title="A", duration_minutes=60, module_type="content"))
    state.add_module(LearningModule(id="m2", title="Break", duration_minutes=15, module_type="break"))
    state.add_module(LearningModule(id="m3", title="B", duration_minutes=45, module_type="content"))
    content = state.get_content_modules()
    assert len(content) == 2


def test_outstanding_items():
    state = EventState()
    item = OutstandingItem(
        id="item_1",
        category="setup",
        description="Need Docker installed on lab machines",
        priority="high",
    )
    state.add_outstanding_item(item)
    assert len(state.get_unresolved_items()) == 1

    state.resolve_outstanding_item("item_1")
    assert len(state.get_unresolved_items()) == 0


def test_interaction_history():
    state = EventState()
    state.add_interaction("What skill level?", "Beginner", "clarification")
    assert len(state.interaction_history) == 1
    assert state.interaction_history[0].question == "What skill level?"


def test_serialization_roundtrip():
    state = EventState(
        workshop_title="Test Workshop",
        workshop_topic="Python",
        audience_skill_level="beginner",
        total_duration_hours=4.0,
    )
    state.add_module(LearningModule(id="m1", title="Intro", duration_minutes=60))

    json_str = state.to_json()
    restored = EventState.from_json(json_str)

    assert restored.workshop_title == "Test Workshop"
    assert len(restored.modules) == 1
    assert restored.modules[0].title == "Intro"


def test_save_and_load():
    state = EventState(
        workshop_title="File Test",
        workshop_topic="Testing",
    )

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        filepath = f.name

    try:
        state.save(filepath)
        loaded = EventState.load(filepath)
        assert loaded.workshop_title == "File Test"
    finally:
        os.unlink(filepath)


def test_summary():
    state = EventState(
        workshop_title="ML Workshop",
        workshop_topic="Machine Learning",
        audience_skill_level="beginner",
        total_duration_hours=6.0,
        expected_attendees=30,
    )
    summary = state.get_summary()
    assert "ML Workshop" in summary
    assert "beginner" in summary


if __name__ == "__main__":
    test_create_event_state()
    test_add_module()
    test_get_total_duration()
    test_content_modules_filter()
    test_outstanding_items()
    test_interaction_history()
    test_serialization_roundtrip()
    test_save_and_load()
    test_summary()
    print("All tests passed!")
