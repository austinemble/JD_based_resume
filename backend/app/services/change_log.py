"""Change log service for tracking modifications."""

from typing import Optional
from uuid import UUID

from app.models.change import ChangeLog, ChangeObject, ChangeStatus
from app.services.storage import get_storage


class ChangeLogService:
    """Service for managing change logs."""
    
    def get_log(self, session_id: UUID) -> Optional[ChangeLog]:
        """Get a change log by session ID."""
        storage = get_storage()
        return storage.get_change_log(session_id)
    
    def get_log_by_resume(self, resume_id: UUID) -> Optional[ChangeLog]:
        """Get a change log by resume ID."""
        storage = get_storage()
        return storage.get_change_log_by_resume(resume_id)
    
    def save_log(self, change_log: ChangeLog) -> ChangeLog:
        """Save a change log."""
        storage = get_storage()
        return storage.save_change_log(change_log)
    
    def update_log(self, change_log: ChangeLog) -> ChangeLog:
        """Update a change log."""
        storage = get_storage()
        return storage.update_change_log(change_log)
    
    def get_pending_changes(self, session_id: UUID) -> list[ChangeObject]:
        """Get all pending changes for a session."""
        change_log = self.get_log(session_id)
        if not change_log:
            return []
        return change_log.get_pending_changes()
    
    def get_accepted_changes(self, session_id: UUID) -> list[ChangeObject]:
        """Get all accepted changes for a session."""
        change_log = self.get_log(session_id)
        if not change_log:
            return []
        return change_log.get_accepted_changes()
    
    def get_change_summary(self, session_id: UUID) -> dict:
        """Get a summary of changes for a session."""
        change_log = self.get_log(session_id)
        if not change_log:
            return {
                "total": 0,
                "pending": 0,
                "accepted": 0,
                "rejected": 0,
                "reverted": 0
            }
        
        return {
            "total": len(change_log.changes),
            "pending": len([c for c in change_log.changes if c.status == ChangeStatus.PENDING]),
            "accepted": len([c for c in change_log.changes if c.status == ChangeStatus.ACCEPTED]),
            "rejected": len([c for c in change_log.changes if c.status == ChangeStatus.REJECTED]),
            "reverted": len([c for c in change_log.changes if c.status == ChangeStatus.REVERTED]),
        }


# Singleton instance
_change_log_service: Optional[ChangeLogService] = None


def get_change_log_service() -> ChangeLogService:
    """Get or create change log service instance."""
    global _change_log_service
    if _change_log_service is None:
        _change_log_service = ChangeLogService()
    return _change_log_service
