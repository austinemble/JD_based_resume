"""Tests for Change Engine Service."""

import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, patch, MagicMock

from app.models.jd import JobDescription
from app.models.resume import Resume, ResumeSection, ContactInfo, Experience
from app.models.change import ChangeObject, ChangeLog, ChangeType, ChangeStatus
from app.services.change_engine import (
    get_nested_value,
    set_nested_value,
    apply_change_to_resume,
    revert_change_from_resume,
    ChangeEngineService,
    ChangeNotFoundError,
    ChangeAlreadyProcessedError,
    ChangeEngineError,
)
from app.services.storage import get_storage


@pytest.fixture
def sample_resume():
    """Create a sample resume for testing."""
    return Resume(
        id=uuid4(),
        filename="test_resume.docx",
        sections=ResumeSection(
            contact=ContactInfo(
                name="John Doe",
                email="john@example.com"
            ),
            summary="Experienced software engineer",
            experience=[
                Experience(
                    id=uuid4(),
                    title="Software Engineer",
                    company="Tech Corp",
                    start_date="2020-01",
                    end_date="Present",
                    bullets=[
                        "Built web applications",
                        "Led team of 3 engineers"
                    ]
                )
            ],
            skills=["Python", "JavaScript", "React"],
            projects=[],
            education=[],
            certifications=[]
        )
    )


@pytest.fixture
def sample_jd():
    """Create a sample job description for testing."""
    return JobDescription(
        id=uuid4(),
        url="https://linkedin.com/jobs/view/123",
        title="Senior Software Engineer",
        company="Tech Corp",
        responsibilities=["Build scalable systems", "Lead technical discussions"],
        required_skills=["Python", "AWS", "Docker"],
        preferred_skills=["Kubernetes"],
        keywords=["microservices", "cloud", "agile"]
    )


class TestNestedValueOperations:
    """Tests for nested value get/set operations."""
    
    def test_get_nested_value_simple(self):
        """Test getting a simple nested value."""
        obj = {"sections": {"summary": "Test summary"}}
        value = get_nested_value(obj, "sections.summary")
        assert value == "Test summary"
    
    def test_get_nested_value_with_array(self):
        """Test getting value from array."""
        obj = {"sections": {"skills": ["Python", "JavaScript"]}}
        value = get_nested_value(obj, "sections.skills[0]")
        assert value == "Python"
    
    def test_get_nested_value_deep(self):
        """Test getting deeply nested value."""
        obj = {
            "sections": {
                "experience": [
                    {"bullets": ["Bullet 1", "Bullet 2"]}
                ]
            }
        }
        value = get_nested_value(obj, "sections.experience[0].bullets[1]")
        assert value == "Bullet 2"
    
    def test_get_nested_value_missing_returns_none(self):
        """Test getting missing value returns None."""
        obj = {"sections": {}}
        value = get_nested_value(obj, "sections.missing.path")
        assert value is None
    
    def test_set_nested_value_simple(self):
        """Test setting a simple nested value."""
        obj = {"sections": {"summary": "Old summary"}}
        success = set_nested_value(obj, "sections.summary", "New summary")
        assert success is True
        assert obj["sections"]["summary"] == "New summary"
    
    def test_set_nested_value_with_array(self):
        """Test setting value in array."""
        obj = {"sections": {"skills": ["Python", "JavaScript"]}}
        success = set_nested_value(obj, "sections.skills[0]", "Java")
        assert success is True
        assert obj["sections"]["skills"][0] == "Java"


class TestApplyChange:
    """Tests for applying changes to resume."""
    
    def test_apply_modify_change(self, sample_resume):
        """Test applying a modify change."""
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value="Experienced software engineer",
            suggested_value="Senior software engineer with 5+ years experience",
            reason="Better alignment with job requirements"
        )
        
        updated = apply_change_to_resume(sample_resume, change)
        assert updated.sections.summary == "Senior software engineer with 5+ years experience"
        # Original should be unchanged
        assert sample_resume.sections.summary == "Experienced software engineer"
    
    def test_apply_add_skill_change(self, sample_resume):
        """Test applying an add skill change."""
        change = ChangeObject(
            type=ChangeType.ADD,
            section="skills",
            path="sections.skills",
            original_value=None,
            suggested_value="Docker",
            reason="JD requires Docker experience"
        )
        
        updated = apply_change_to_resume(sample_resume, change)
        assert "Docker" in updated.sections.skills
        assert len(updated.sections.skills) == len(sample_resume.sections.skills) + 1
    
    def test_apply_remove_skill_change(self, sample_resume):
        """Test applying a remove skill change."""
        change = ChangeObject(
            type=ChangeType.REMOVE,
            section="skills",
            path="sections.skills",
            original_value="React",
            suggested_value=None,
            reason="Not relevant to this position"
        )
        
        updated = apply_change_to_resume(sample_resume, change)
        assert "React" not in updated.sections.skills


class TestRevertChange:
    """Tests for reverting changes from resume."""
    
    def test_revert_modify_change(self, sample_resume):
        """Test reverting a modify change."""
        # First apply the change
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value="Experienced software engineer",
            suggested_value="Senior software engineer with expertise",
            reason="Better alignment"
        )
        
        modified = apply_change_to_resume(sample_resume, change)
        assert modified.sections.summary == "Senior software engineer with expertise"
        
        # Now revert
        reverted = revert_change_from_resume(modified, change)
        assert reverted.sections.summary == "Experienced software engineer"
    
    def test_revert_add_skill_change(self, sample_resume):
        """Test reverting an add skill change."""
        change = ChangeObject(
            type=ChangeType.ADD,
            section="skills",
            path="sections.skills",
            original_value=None,
            suggested_value="Docker",
            reason="JD requirement"
        )
        
        # Apply then revert
        modified = apply_change_to_resume(sample_resume, change)
        assert "Docker" in modified.sections.skills
        
        reverted = revert_change_from_resume(modified, change)
        assert "Docker" not in reverted.sections.skills


class TestChangeEngineService:
    """Tests for ChangeEngineService."""
    
    def setup_method(self):
        """Setup for each test."""
        # Clear storage before each test
        storage = get_storage()
        storage.clear_all()
    
    def test_accept_change_updates_status(self, sample_resume, sample_jd):
        """Test that accepting a change updates its status."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        storage.save_jd(sample_jd)
        
        # Create a change log with a pending change
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value=sample_resume.sections.summary,
            suggested_value="Updated summary",
            reason="Test reason"
        )
        
        change_log = ChangeLog(
            resume_id=sample_resume.id,
            jd_id=sample_jd.id,
            changes=[change]
        )
        storage.save_change_log(change_log)
        
        # Accept the change
        engine = ChangeEngineService()
        updated_resume, updated_log = engine.accept_change(
            change_log.session_id,
            change.id
        )
        
        assert updated_log.changes[0].status == ChangeStatus.ACCEPTED
        assert updated_resume.sections.summary == "Updated summary"
    
    def test_reject_change_updates_status(self, sample_resume, sample_jd):
        """Test that rejecting a change updates its status."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        storage.save_jd(sample_jd)
        
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value=sample_resume.sections.summary,
            suggested_value="Updated summary",
            reason="Test reason"
        )
        
        change_log = ChangeLog(
            resume_id=sample_resume.id,
            jd_id=sample_jd.id,
            changes=[change]
        )
        storage.save_change_log(change_log)
        
        # Reject the change
        engine = ChangeEngineService()
        updated_log = engine.reject_change(change_log.session_id, change.id)
        
        assert updated_log.changes[0].status == ChangeStatus.REJECTED
    
    def test_revert_accepted_change(self, sample_resume, sample_jd):
        """Test reverting an accepted change."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        storage.save_jd(sample_jd)
        
        original_summary = sample_resume.sections.summary
        
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value=original_summary,
            suggested_value="Updated summary",
            reason="Test reason",
            status=ChangeStatus.ACCEPTED
        )
        
        # Create resume with applied change
        modified_resume = apply_change_to_resume(sample_resume, change)
        storage.save_resume(modified_resume)
        
        change_log = ChangeLog(
            resume_id=modified_resume.id,
            jd_id=sample_jd.id,
            changes=[change]
        )
        storage.save_change_log(change_log)
        
        # Revert the change
        engine = ChangeEngineService()
        reverted_resume, updated_log = engine.revert_change(
            change_log.session_id,
            change.id
        )
        
        assert updated_log.changes[0].status == ChangeStatus.REVERTED
        assert reverted_resume.sections.summary == original_summary
    
    def test_accept_already_processed_raises_error(self, sample_resume, sample_jd):
        """Test that accepting already processed change raises error."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value=sample_resume.sections.summary,
            suggested_value="Updated",
            reason="Test",
            status=ChangeStatus.ACCEPTED  # Already accepted
        )
        
        change_log = ChangeLog(
            resume_id=sample_resume.id,
            jd_id=sample_jd.id,
            changes=[change]
        )
        storage.save_change_log(change_log)
        
        engine = ChangeEngineService()
        with pytest.raises(ChangeAlreadyProcessedError):
            engine.accept_change(change_log.session_id, change.id)
    
    def test_change_not_found_raises_error(self, sample_resume, sample_jd):
        """Test that missing change raises error."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        
        change_log = ChangeLog(
            resume_id=sample_resume.id,
            jd_id=sample_jd.id,
            changes=[]
        )
        storage.save_change_log(change_log)
        
        engine = ChangeEngineService()
        with pytest.raises(ChangeNotFoundError):
            engine.accept_change(change_log.session_id, uuid4())


class TestChangeAPIEndpoints:
    """Tests for Change API endpoints."""
    
    def setup_method(self):
        """Setup for each test."""
        storage = get_storage()
        storage.clear_all()
    
    def test_accept_invalid_uuid_returns_400(self, client):
        """Test that invalid UUID returns 400."""
        response = client.post(
            "/api/changes/not-a-uuid/accept",
            json={"session_id": "also-not-a-uuid"}
        )
        assert response.status_code == 400
    
    def test_get_nonexistent_session_returns_404(self, client):
        """Test that getting non-existent session returns 404."""
        response = client.get(
            f"/api/changes/session/{uuid4()}"
        )
        assert response.status_code == 404

