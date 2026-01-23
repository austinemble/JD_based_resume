"""In-memory storage for session data."""

from typing import Optional
from uuid import UUID

from app.models.jd import JobDescription
from app.models.resume import Resume
from app.models.change import ChangeLog


class InMemoryStorage:
    """
    Simple in-memory storage for session data.
    
    Note: This is intentionally session-only storage.
    Data is not persisted and will be lost on server restart.
    """
    
    def __init__(self):
        self._job_descriptions: dict[UUID, JobDescription] = {}
        self._resumes: dict[UUID, Resume] = {}
        self._change_logs: dict[UUID, ChangeLog] = {}
    
    # Job Description operations
    def save_jd(self, jd: JobDescription) -> JobDescription:
        """Save a job description."""
        self._job_descriptions[jd.id] = jd
        return jd
    
    def get_jd(self, jd_id: UUID) -> Optional[JobDescription]:
        """Get a job description by ID."""
        return self._job_descriptions.get(jd_id)
    
    def delete_jd(self, jd_id: UUID) -> bool:
        """Delete a job description."""
        if jd_id in self._job_descriptions:
            del self._job_descriptions[jd_id]
            return True
        return False
    
    # Resume operations
    def save_resume(self, resume: Resume) -> Resume:
        """Save a resume."""
        self._resumes[resume.id] = resume
        return resume
    
    def get_resume(self, resume_id: UUID) -> Optional[Resume]:
        """Get a resume by ID."""
        return self._resumes.get(resume_id)
    
    def update_resume(self, resume: Resume) -> Resume:
        """Update a resume."""
        self._resumes[resume.id] = resume
        return resume
    
    def delete_resume(self, resume_id: UUID) -> bool:
        """Delete a resume."""
        if resume_id in self._resumes:
            del self._resumes[resume_id]
            return True
        return False
    
    # Change Log operations
    def save_change_log(self, change_log: ChangeLog) -> ChangeLog:
        """Save a change log."""
        self._change_logs[change_log.session_id] = change_log
        return change_log
    
    def get_change_log(self, session_id: UUID) -> Optional[ChangeLog]:
        """Get a change log by session ID."""
        return self._change_logs.get(session_id)
    
    def get_change_log_by_resume(self, resume_id: UUID) -> Optional[ChangeLog]:
        """Get a change log by resume ID."""
        for log in self._change_logs.values():
            if log.resume_id == resume_id:
                return log
        return None
    
    def update_change_log(self, change_log: ChangeLog) -> ChangeLog:
        """Update a change log."""
        self._change_logs[change_log.session_id] = change_log
        return change_log
    
    def clear_all(self):
        """Clear all stored data (for testing)."""
        self._job_descriptions.clear()
        self._resumes.clear()
        self._change_logs.clear()


# Singleton instance
_storage: Optional[InMemoryStorage] = None


def get_storage() -> InMemoryStorage:
    """Get or create storage instance."""
    global _storage
    if _storage is None:
        _storage = InMemoryStorage()
    return _storage

