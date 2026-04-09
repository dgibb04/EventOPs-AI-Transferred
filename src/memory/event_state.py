"""Event State Object — the persistent, structured context memory for planning sessions."""

import json
import os
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class LearningModule(BaseModel):
    """A single learning module within the workshop curriculum."""
    id: str
    title: str
    description: str = ""
    duration_minutes: int
    time_slot: str = ""
    module_type: str = "content"  # content, setup, break, lunch, wrap_up
    dependencies: list[str] = Field(default_factory=list)
    learning_objectives: list[str] = Field(default_factory=list)
    bandwidth_requirements: str = ""
    setup_requirements: list[str] = Field(default_factory=list)
    hands_on_ratio: float = 0.5
    notes: str = ""


class VenueConstraints(BaseModel):
    """Physical and technical constraints of the event venue."""
    venue_type: str = ""
    capacity: int = 0
    wifi_bandwidth_mbps: float = 0.0
    power_outlets_per_seat: float = 0.0
    has_wired_ethernet: bool = False
    projector_resolution: str = ""
    max_booking_hours: float = 8.0
    mandatory_break_interval_minutes: int = 90
    accessibility_features: list[str] = Field(default_factory=list)
    firewall_restrictions: list[str] = Field(default_factory=list)
    notes: str = ""


class OutstandingItem(BaseModel):
    """An unresolved coordination task or pending action."""
    id: str
    category: str  # setup, venue, communication, hardware, content
    description: str
    priority: str = "medium"  # low, medium, high, critical
    assigned_to: str = ""
    deadline: str = ""
    resolved: bool = False


class InteractionEntry(BaseModel):
    """A record of a clarifying question and user response."""
    timestamp: str
    question: str
    response: str
    stage: str  # intake, clarification, validation, generation


class EventState(BaseModel):
    """The central Event State Object that tracks all planning decisions."""

    # Workshop Profile
    workshop_title: str = ""
    workshop_topic: str = ""
    target_audience: str = ""
    audience_skill_level: str = ""  # beginner, intermediate, advanced, mixed
    total_duration_hours: float = 0.0
    event_date: str = ""
    start_time: str = "09:00"  # 24-hour HH:MM format
    learning_outcomes: list[str] = Field(default_factory=list)
    instructor_notes: str = ""

    # Planned session structure captured at intake (organiser's intended agenda)
    # Each entry: {title, duration_minutes, description, activities, outcomes}
    planned_sessions: list[dict] = Field(default_factory=list)

    # Confirmed Module Registry
    modules: list[LearningModule] = Field(default_factory=list)

    # Venue and Logistics Constraints
    venue: VenueConstraints = Field(default_factory=VenueConstraints)
    expected_attendees: int = 0

    # Outstanding Items
    outstanding_items: list[OutstandingItem] = Field(default_factory=list)

    # Interaction History
    interaction_history: list[InteractionEntry] = Field(default_factory=list)

    # Conflict Flags
    conflict_flags: list[dict] = Field(default_factory=list)

    # Metadata
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    workflow_stage: str = "intake"  # intake, clarification, decomposition, validation, generation, complete

    def add_module(self, module: LearningModule):
        """Add a learning module to the registry."""
        self.modules.append(module)
        self._update_timestamp()

    def remove_module(self, module_id: str):
        """Remove a module by ID."""
        self.modules = [m for m in self.modules if m.id != module_id]
        self._update_timestamp()

    def reorder_modules(self, module_ids: list[str]):
        """Reorder modules according to the given ID sequence."""
        module_map = {m.id: m for m in self.modules}
        self.modules = [module_map[mid] for mid in module_ids if mid in module_map]
        self._update_timestamp()

    def add_outstanding_item(self, item: OutstandingItem):
        """Add an outstanding coordination item."""
        self.outstanding_items.append(item)
        self._update_timestamp()

    def resolve_outstanding_item(self, item_id: str):
        """Mark an outstanding item as resolved."""
        for item in self.outstanding_items:
            if item.id == item_id:
                item.resolved = True
                break
        self._update_timestamp()

    def add_interaction(self, question: str, response: str, stage: str):
        """Record a clarifying interaction."""
        entry = InteractionEntry(
            timestamp=datetime.now().isoformat(),
            question=question,
            response=response,
            stage=stage,
        )
        self.interaction_history.append(entry)
        self._update_timestamp()

    def add_conflict(self, conflict: dict):
        """Add a detected logistical conflict."""
        self.conflict_flags.append(conflict)
        self._update_timestamp()

    def get_total_module_duration(self) -> int:
        """Calculate total duration of all modules in minutes."""
        return sum(m.duration_minutes for m in self.modules)

    def get_content_modules(self) -> list[LearningModule]:
        """Get only content-type modules (excluding breaks and lunch)."""
        return [m for m in self.modules if m.module_type == "content"]

    def get_unresolved_items(self) -> list[OutstandingItem]:
        """Get all unresolved outstanding items."""
        return [item for item in self.outstanding_items if not item.resolved]

    def _update_timestamp(self):
        """Update the last-modified timestamp."""
        self.updated_at = datetime.now().isoformat()

    def to_json(self) -> str:
        """Serialize the event state to JSON."""
        return self.model_dump_json(indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "EventState":
        """Deserialize an event state from JSON."""
        return cls.model_validate_json(json_str)

    def save(self, filepath: str):
        """Save the event state to a JSON file."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            f.write(self.to_json())

    @classmethod
    def load(cls, filepath: str) -> Optional["EventState"]:
        """Load an event state from a JSON file."""
        if not os.path.exists(filepath):
            return None
        with open(filepath, "r") as f:
            return cls.from_json(f.read())

    def get_summary(self) -> str:
        """Get a human-readable summary of the current event state."""
        lines = [
            f"Workshop: {self.workshop_title or '(untitled)'}",
            f"Topic: {self.workshop_topic or '(not set)'}",
            f"Audience: {self.target_audience or '(not set)'} ({self.audience_skill_level or 'unknown'} level)",
            f"Duration: {self.total_duration_hours} hours",
            f"Start Time: {self.start_time or '09:00'}",
            f"Event Date: {self.event_date or '(not set)'}",
            f"Attendees: {self.expected_attendees}",
            f"Venue: {self.venue.venue_type or '(not set)'}",
            f"Venue Capacity: {self.venue.capacity or '(not set)'}",
            f"Wi-Fi Bandwidth: {self.venue.wifi_bandwidth_mbps or '(not set)'} Mbps",
            f"Power Outlets/Seat: {self.venue.power_outlets_per_seat or '(not set)'}",
            f"Firewall Restrictions: {', '.join(self.venue.firewall_restrictions) if self.venue.firewall_restrictions else 'none'}",
            f"Modules: {len(self.modules)} ({self.get_total_module_duration()} min total)",
            f"Outstanding Items: {len(self.get_unresolved_items())} unresolved",
            f"Conflicts: {len(self.conflict_flags)} detected",
            f"Stage: {self.workflow_stage}",
        ]
        if self.learning_outcomes:
            lines.append(f"Learning Outcomes: {'; '.join(self.learning_outcomes)}")
        if self.instructor_notes:
            lines.append(f"Instructor Notes: {self.instructor_notes[:300]}")
        if self.planned_sessions:
            lines.append("\nOrganiser's Intended Session Plan (treat as primary structure for module generation):")
            for s in self.planned_sessions:
                duration = f" ({s.get('duration_minutes')} min)" if s.get('duration_minutes') else ""
                lines.append(f"  - {s.get('title', 'Unnamed')}{duration}: {s.get('description', '')}")
                if s.get('activities'):
                    lines.append(f"    Activities: {s['activities']}")
                if s.get('outcomes'):
                    lines.append(f"    Outcomes: {s['outcomes']}")
        if self.interaction_history:
            lines.append("\nConfirmed decisions from prior clarification:")
            for entry in self.interaction_history:
                lines.append(f"  [{entry.stage}] Q: {entry.question[:120]}")
                lines.append(f"           A: {entry.response[:200]}")
        return "\n".join(lines)
