"""Tests for data models."""

import pytest
from uuid import UUID
from datetime import datetime

from app.models.jd import JobDescription
from app.models.resume import Resume, ResumeSection, ContactInfo, Experience, Education
from app.models.change import ChangeObject, ChangeLog, ChangeType, ChangeStatus


class TestJobDescription:
    """Tests for JobDescription model."""
    
    def test_create_job_description(self):
        """Test creating a job description."""
        jd = JobDescription(
            url="https://www.linkedin.com/jobs/view/123",
            title="Software Engineer",
            company="Tech Corp",
            responsibilities=["Build software", "Write tests"],
            required_skills=["Python", "FastAPI"],
        )
        
        assert jd.title == "Software Engineer"
        assert jd.company == "Tech Corp"
        assert len(jd.responsibilities) == 2
        assert len(jd.required_skills) == 2
        assert isinstance(jd.id, UUID)
        assert isinstance(jd.extracted_at, datetime)
    
    def test_job_description_defaults(self):
        """Test job description default values."""
        jd = JobDescription(
            url="https://www.linkedin.com/jobs/view/123",
            title="Software Engineer",
        )
        
        assert jd.company is None
        assert jd.responsibilities == []
        assert jd.required_skills == []
        assert jd.preferred_skills == []
        assert jd.keywords == []
        assert jd.raw_text == ""


class TestResume:
    """Tests for Resume model."""
    
    def test_create_resume(self):
        """Test creating a resume."""
        contact = ContactInfo(
            name="John Doe",
            email="john@example.com"
        )
        sections = ResumeSection(
            contact=contact,
            summary="Experienced engineer",
            skills=["Python", "React"]
        )
        resume = Resume(
            filename="test.docx",
            sections=sections
        )
        
        assert resume.filename == "test.docx"
        assert resume.sections.contact.name == "John Doe"
        assert resume.sections.summary == "Experienced engineer"
        assert len(resume.sections.skills) == 2
        assert isinstance(resume.id, UUID)
    
    def test_experience_model(self):
        """Test Experience model."""
        exp = Experience(
            title="Senior Engineer",
            company="Tech Corp",
            start_date="2020-01",
            bullets=["Led team", "Built systems"]
        )
        
        assert exp.title == "Senior Engineer"
        assert exp.company == "Tech Corp"
        assert exp.end_date is None
        assert len(exp.bullets) == 2
    
    def test_education_model(self):
        """Test Education model."""
        edu = Education(
            degree="B.S. Computer Science",
            institution="State University",
            graduation_date="2018",
            gpa="3.8"
        )
        
        assert edu.degree == "B.S. Computer Science"
        assert edu.gpa == "3.8"


class TestChangeObject:
    """Tests for ChangeObject model."""
    
    def test_create_change_object(self):
        """Test creating a change object."""
        change = ChangeObject(
            type=ChangeType.MODIFY,
            section="experience",
            path="sections.experience[0].bullets[0]",
            original_value="Led team",
            suggested_value="Led cross-functional team of 5 engineers",
            reason="JD emphasizes leadership experience",
            jd_reference="5+ years of team leadership",
            confidence=0.9
        )
        
        assert change.type == ChangeType.MODIFY
        assert change.section == "experience"
        assert change.status == ChangeStatus.PENDING
        assert change.confidence == 0.9
        assert change.applied_at is None
    
    def test_change_types(self):
        """Test all change types."""
        assert ChangeType.ADD == "add"
        assert ChangeType.MODIFY == "modify"
        assert ChangeType.REMOVE == "remove"
    
    def test_change_statuses(self):
        """Test all change statuses."""
        assert ChangeStatus.PENDING == "pending"
        assert ChangeStatus.ACCEPTED == "accepted"
        assert ChangeStatus.REJECTED == "rejected"
        assert ChangeStatus.REVERTED == "reverted"


class TestChangeLog:
    """Tests for ChangeLog model."""
    
    def test_create_change_log(self):
        """Test creating a change log."""
        from uuid import uuid4
        
        resume_id = uuid4()
        jd_id = uuid4()
        
        log = ChangeLog(
            resume_id=resume_id,
            jd_id=jd_id
        )
        
        assert log.resume_id == resume_id
        assert log.jd_id == jd_id
        assert log.changes == []
    
    def test_add_change_to_log(self):
        """Test adding a change to the log."""
        from uuid import uuid4
        
        log = ChangeLog(
            resume_id=uuid4(),
            jd_id=uuid4()
        )
        
        change = ChangeObject(
            type=ChangeType.ADD,
            section="skills",
            path="sections.skills",
            suggested_value="Docker",
            reason="JD requires Docker experience"
        )
        
        log.add_change(change)
        
        assert len(log.changes) == 1
        assert log.changes[0].type == ChangeType.ADD
    
    def test_get_pending_changes(self):
        """Test getting pending changes."""
        from uuid import uuid4
        
        log = ChangeLog(
            resume_id=uuid4(),
            jd_id=uuid4()
        )
        
        pending_change = ChangeObject(
            type=ChangeType.ADD,
            section="skills",
            path="sections.skills",
            suggested_value="Docker",
            reason="JD requires Docker"
        )
        
        accepted_change = ChangeObject(
            type=ChangeType.MODIFY,
            section="summary",
            path="sections.summary",
            original_value="Old summary",
            suggested_value="New summary",
            reason="Align with JD",
            status=ChangeStatus.ACCEPTED
        )
        
        log.add_change(pending_change)
        log.add_change(accepted_change)
        
        pending = log.get_pending_changes()
        assert len(pending) == 1
        assert pending[0].type == ChangeType.ADD
    
    def test_find_change(self):
        """Test finding a change by ID."""
        from uuid import uuid4
        
        log = ChangeLog(
            resume_id=uuid4(),
            jd_id=uuid4()
        )
        
        change = ChangeObject(
            type=ChangeType.ADD,
            section="skills",
            path="sections.skills",
            suggested_value="Docker",
            reason="JD requires Docker"
        )
        
        log.add_change(change)
        
        found = log.find_change(change.id)
        assert found is not None
        assert found.id == change.id
        
        not_found = log.find_change(uuid4())
        assert not_found is None

