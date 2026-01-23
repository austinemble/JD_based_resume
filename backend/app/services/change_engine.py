"""Change engine service for generating and managing resume changes."""

import copy
from datetime import datetime, UTC
from typing import Any, Optional
from uuid import UUID, uuid4

from app.models.jd import JobDescription
from app.models.resume import Resume, Experience, Project, Education
from app.models.change import ChangeObject, ChangeLog, ChangeType, ChangeStatus
from app.services.ai_service import get_ai_service, AIServiceError
from app.services.storage import get_storage


class ChangeEngineError(Exception):
    """Custom exception for change engine errors."""
    pass


class ChangeNotFoundError(ChangeEngineError):
    """Raised when a change is not found."""
    pass


class ChangeAlreadyProcessedError(ChangeEngineError):
    """Raised when trying to process an already processed change."""
    pass


def get_nested_value(obj: Any, path: str) -> Any:
    """
    Get a nested value from an object using dot notation path.
    
    Args:
        obj: The object to traverse
        path: Dot notation path (e.g., "sections.experience[0].bullets[1]")
        
    Returns:
        The value at the path
    """
    import re
    
    parts = re.split(r'\.|\[|\]', path)
    parts = [p for p in parts if p]  # Remove empty strings
    
    current = obj
    for part in parts:
        if isinstance(current, dict):
            current = current.get(part)
        elif isinstance(current, list):
            try:
                index = int(part)
                current = current[index]
            except (ValueError, IndexError):
                return None
        elif hasattr(current, part):
            current = getattr(current, part)
        elif hasattr(current, '__getitem__'):
            try:
                index = int(part)
                current = current[index]
            except (ValueError, IndexError, TypeError):
                return None
        else:
            return None
    
    return current


def set_nested_value(obj: Any, path: str, value: Any) -> bool:
    """
    Set a nested value in an object using dot notation path.
    
    Args:
        obj: The object to modify
        path: Dot notation path
        value: The value to set
        
    Returns:
        True if successful, False otherwise
    """
    import re
    
    parts = re.split(r'\.|\[|\]', path)
    parts = [p for p in parts if p]  # Remove empty strings
    
    if not parts:
        return False
    
    # Navigate to parent
    current = obj
    for part in parts[:-1]:
        if isinstance(current, dict):
            if part not in current:
                current[part] = {}
            current = current[part]
        elif isinstance(current, list):
            try:
                index = int(part)
                current = current[index]
            except (ValueError, IndexError):
                return False
        elif hasattr(current, part):
            current = getattr(current, part)
        elif hasattr(current, '__getitem__'):
            try:
                index = int(part)
                current = current[index]
            except (ValueError, IndexError, TypeError):
                return False
        else:
            return False
    
    # Set the final value
    final_part = parts[-1]
    if isinstance(current, dict):
        current[final_part] = value
        return True
    elif isinstance(current, list):
        try:
            index = int(final_part)
            current[index] = value
            return True
        except (ValueError, IndexError):
            return False
    elif hasattr(current, final_part):
        setattr(current, final_part, value)
        return True
    
    return False


def apply_change_to_resume(resume: Resume, change: ChangeObject) -> Resume:
    """
    Apply a single change to the resume.
    
    Args:
        resume: The resume to modify
        change: The change to apply
        
    Returns:
        Modified resume (copy)
    """
    # Create a deep copy to avoid mutating original
    resume_dict = resume.model_dump()
    
    if change.type == ChangeType.ADD:
        # For ADD, we need to add the suggested value
        if 'skills' in change.path and change.suggested_value:
            # Adding a skill
            if isinstance(change.suggested_value, str):
                resume_dict['sections']['skills'].append(change.suggested_value)
            elif isinstance(change.suggested_value, list):
                resume_dict['sections']['skills'].extend(change.suggested_value)
        elif 'bullets' in change.path and change.suggested_value:
            # Adding a bullet point
            # Parse path to get experience/project index
            import re
            match = re.search(r'(experience|projects)\[(\d+)\]', change.path)
            if match:
                section = match.group(1)
                index = int(match.group(2))
                if index < len(resume_dict['sections'][section]):
                    resume_dict['sections'][section][index]['bullets'].append(change.suggested_value)
    
    elif change.type == ChangeType.MODIFY:
        # For MODIFY, replace the original value with suggested value
        set_nested_value(resume_dict, change.path, change.suggested_value)
    
    elif change.type == ChangeType.REMOVE:
        # For REMOVE, we need to remove the item
        if 'skills' in change.path and change.original_value:
            # Removing a skill
            skills = resume_dict['sections']['skills']
            if change.original_value in skills:
                skills.remove(change.original_value)
        elif 'bullets' in change.path:
            # Removing a bullet point
            import re
            match = re.search(r'(experience|projects)\[(\d+)\]\.bullets\[(\d+)\]', change.path)
            if match:
                section = match.group(1)
                sec_index = int(match.group(2))
                bullet_index = int(match.group(3))
                if sec_index < len(resume_dict['sections'][section]):
                    bullets = resume_dict['sections'][section][sec_index]['bullets']
                    if bullet_index < len(bullets):
                        bullets.pop(bullet_index)
    
    # Reconstruct Resume object
    return Resume.model_validate(resume_dict)


def revert_change_from_resume(resume: Resume, change: ChangeObject) -> Resume:
    """
    Revert a previously applied change from the resume.
    
    Args:
        resume: The current resume state
        change: The change to revert
        
    Returns:
        Resume with change reverted
    """
    # Create a deep copy
    resume_dict = resume.model_dump()
    
    if change.type == ChangeType.ADD:
        # Revert ADD by removing the added value
        if 'skills' in change.path and change.suggested_value:
            skills = resume_dict['sections']['skills']
            if change.suggested_value in skills:
                skills.remove(change.suggested_value)
        elif 'bullets' in change.path and change.suggested_value:
            import re
            match = re.search(r'(experience|projects)\[(\d+)\]', change.path)
            if match:
                section = match.group(1)
                index = int(match.group(2))
                if index < len(resume_dict['sections'][section]):
                    bullets = resume_dict['sections'][section][index]['bullets']
                    if change.suggested_value in bullets:
                        bullets.remove(change.suggested_value)
    
    elif change.type == ChangeType.MODIFY:
        # Revert MODIFY by restoring original value
        set_nested_value(resume_dict, change.path, change.original_value)
    
    elif change.type == ChangeType.REMOVE:
        # Revert REMOVE by adding back the removed value
        if 'skills' in change.path and change.original_value:
            resume_dict['sections']['skills'].append(change.original_value)
        elif 'bullets' in change.path and change.original_value:
            import re
            match = re.search(r'(experience|projects)\[(\d+)\]\.bullets', change.path)
            if match:
                section = match.group(1)
                sec_index = int(match.group(2))
                if sec_index < len(resume_dict['sections'][section]):
                    resume_dict['sections'][section][sec_index]['bullets'].append(change.original_value)
    
    return Resume.model_validate(resume_dict)


class ChangeEngineService:
    """Service for managing resume changes."""
    
    async def generate_changes(
        self,
        resume_id: UUID,
        jd_id: UUID
    ) -> ChangeLog:
        """
        Generate suggested changes for a resume based on a job description.
        
        Args:
            resume_id: The resume ID
            jd_id: The job description ID
            
        Returns:
            ChangeLog with suggested changes
            
        Raises:
            ChangeEngineError: If generation fails
        """
        storage = get_storage()
        
        # Get resume and JD
        resume = storage.get_resume(resume_id)
        if not resume:
            raise ChangeEngineError(f"Resume not found: {resume_id}")
        
        jd = storage.get_jd(jd_id)
        if not jd:
            raise ChangeEngineError(f"Job description not found: {jd_id}")
        
        # Check if we already have a change log for this combination
        existing_log = storage.get_change_log_by_resume(resume_id)
        if existing_log and existing_log.jd_id == jd_id:
            return existing_log
        
        # Generate changes using AI
        ai_service = get_ai_service()
        
        try:
            changes = await ai_service.generate_changes(jd, resume)
        except AIServiceError as e:
            raise ChangeEngineError(f"Failed to generate changes: {str(e)}")
        
        # Create change log
        change_log = ChangeLog(
            session_id=uuid4(),
            resume_id=resume_id,
            jd_id=jd_id,
            changes=changes
        )
        
        # Save to storage
        storage.save_change_log(change_log)
        
        return change_log
    
    def accept_change(self, session_id: UUID, change_id: UUID) -> tuple[Resume, ChangeLog]:
        """
        Accept a suggested change.
        
        Args:
            session_id: The change log session ID
            change_id: The change ID to accept
            
        Returns:
            Tuple of (updated resume, updated change log)
            
        Raises:
            ChangeNotFoundError: If change not found
            ChangeAlreadyProcessedError: If change already processed
        """
        storage = get_storage()
        
        change_log = storage.get_change_log(session_id)
        if not change_log:
            raise ChangeNotFoundError(f"Change log not found: {session_id}")
        
        change = change_log.find_change(change_id)
        if not change:
            raise ChangeNotFoundError(f"Change not found: {change_id}")
        
        if change.status != ChangeStatus.PENDING:
            raise ChangeAlreadyProcessedError(
                f"Change already processed with status: {change.status}"
            )
        
        # Get current resume
        resume = storage.get_resume(change_log.resume_id)
        if not resume:
            raise ChangeEngineError(f"Resume not found: {change_log.resume_id}")
        
        # Apply the change
        updated_resume = apply_change_to_resume(resume, change)
        
        # Update change status
        change.status = ChangeStatus.ACCEPTED
        change.applied_at = datetime.now(UTC)
        
        # Save updates
        storage.update_resume(updated_resume)
        storage.update_change_log(change_log)
        
        return updated_resume, change_log
    
    def reject_change(self, session_id: UUID, change_id: UUID) -> ChangeLog:
        """
        Reject a suggested change.
        
        Args:
            session_id: The change log session ID
            change_id: The change ID to reject
            
        Returns:
            Updated change log
            
        Raises:
            ChangeNotFoundError: If change not found
            ChangeAlreadyProcessedError: If change already processed
        """
        storage = get_storage()
        
        change_log = storage.get_change_log(session_id)
        if not change_log:
            raise ChangeNotFoundError(f"Change log not found: {session_id}")
        
        change = change_log.find_change(change_id)
        if not change:
            raise ChangeNotFoundError(f"Change not found: {change_id}")
        
        if change.status != ChangeStatus.PENDING:
            raise ChangeAlreadyProcessedError(
                f"Change already processed with status: {change.status}"
            )
        
        # Update change status
        change.status = ChangeStatus.REJECTED
        
        # Save updates
        storage.update_change_log(change_log)
        
        return change_log
    
    def revert_change(self, session_id: UUID, change_id: UUID) -> tuple[Resume, ChangeLog]:
        """
        Revert a previously accepted change.
        
        Args:
            session_id: The change log session ID
            change_id: The change ID to revert
            
        Returns:
            Tuple of (updated resume, updated change log)
            
        Raises:
            ChangeNotFoundError: If change not found
            ChangeEngineError: If change cannot be reverted
        """
        storage = get_storage()
        
        change_log = storage.get_change_log(session_id)
        if not change_log:
            raise ChangeNotFoundError(f"Change log not found: {session_id}")
        
        change = change_log.find_change(change_id)
        if not change:
            raise ChangeNotFoundError(f"Change not found: {change_id}")
        
        if change.status != ChangeStatus.ACCEPTED:
            raise ChangeEngineError(
                f"Can only revert accepted changes. Current status: {change.status}"
            )
        
        # Get current resume
        resume = storage.get_resume(change_log.resume_id)
        if not resume:
            raise ChangeEngineError(f"Resume not found: {change_log.resume_id}")
        
        # Revert the change
        updated_resume = revert_change_from_resume(resume, change)
        
        # Update change status
        change.status = ChangeStatus.REVERTED
        change.applied_at = None
        
        # Save updates
        storage.update_resume(updated_resume)
        storage.update_change_log(change_log)
        
        return updated_resume, change_log
    
    def get_change_log(self, session_id: UUID) -> Optional[ChangeLog]:
        """Get a change log by session ID."""
        storage = get_storage()
        return storage.get_change_log(session_id)


# Singleton instance
_change_engine: Optional[ChangeEngineService] = None


def get_change_engine() -> ChangeEngineService:
    """Get or create change engine service instance."""
    global _change_engine
    if _change_engine is None:
        _change_engine = ChangeEngineService()
    return _change_engine
