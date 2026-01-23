"""Change tracking data models."""

from datetime import datetime, UTC
from enum import Enum
from typing import Any, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    """Return current UTC time."""
    return datetime.now(UTC)


class ChangeType(str, Enum):
    """Types of changes that can be made."""
    ADD = "add"
    MODIFY = "modify"
    REMOVE = "remove"


class ChangeStatus(str, Enum):
    """Status of a change."""
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    REVERTED = "reverted"


class ChangeObject(BaseModel):
    """A single change to be applied to the resume."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174010",
                "type": "modify",
                "section": "experience",
                "target_id": "123e4567-e89b-12d3-a456-426614174002",
                "path": "sections.experience[0].bullets[1]",
                "original_value": "Improved system performance",
                "suggested_value": "Improved system performance by 40% using caching and query optimization",
                "reason": "JD emphasizes performance optimization experience",
                "jd_reference": "Experience with performance optimization required",
                "confidence": 0.85,
                "status": "pending",
                "created_at": "2024-01-15T10:30:00Z",
                "applied_at": None
            }
        }
    )
    
    id: UUID = Field(default_factory=uuid4)
    type: ChangeType
    section: str  # e.g., "experience", "skills", "summary"
    target_id: Optional[UUID] = None  # ID of specific item (for experience/project)
    path: str  # JSON path to the field being changed
    original_value: Any = None
    suggested_value: Any = None
    reason: str  # Explanation tied to JD
    jd_reference: str = ""  # Quote from JD supporting this change
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)
    status: ChangeStatus = ChangeStatus.PENDING
    created_at: datetime = Field(default_factory=utc_now)
    applied_at: Optional[datetime] = None


class ChangeLog(BaseModel):
    """Log of all changes for a session."""
    
    session_id: UUID = Field(default_factory=uuid4)
    resume_id: UUID
    jd_id: UUID
    changes: list[ChangeObject] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)
    last_modified: datetime = Field(default_factory=utc_now)
    
    def add_change(self, change: ChangeObject) -> None:
        """Add a change to the log."""
        self.changes.append(change)
        self.last_modified = utc_now()
    
    def get_pending_changes(self) -> list[ChangeObject]:
        """Get all pending changes."""
        return [c for c in self.changes if c.status == ChangeStatus.PENDING]
    
    def get_accepted_changes(self) -> list[ChangeObject]:
        """Get all accepted changes."""
        return [c for c in self.changes if c.status == ChangeStatus.ACCEPTED]
    
    def find_change(self, change_id: UUID) -> Optional[ChangeObject]:
        """Find a change by ID."""
        for change in self.changes:
            if change.id == change_id:
                return change
        return None

