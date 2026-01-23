"""Tests for Resume Export Service."""

import pytest
from uuid import uuid4
from io import BytesIO
from docx import Document

from app.models.resume import Resume, ResumeSection, ContactInfo, Experience, Education
from app.services.resume_generator import ResumeGeneratorService, ResumeGeneratorError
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
                email="john@example.com",
                phone="+1-555-123-4567",
                location="San Francisco, CA",
                linkedin="linkedin.com/in/johndoe"
            ),
            summary="Experienced software engineer with 5+ years of experience building scalable applications.",
            experience=[
                Experience(
                    id=uuid4(),
                    title="Senior Software Engineer",
                    company="Tech Corp",
                    start_date="Jan 2020",
                    end_date="Present",
                    bullets=[
                        "Led development of microservices architecture serving 1M+ users",
                        "Improved system performance by 40% through caching optimization",
                        "Mentored team of 3 junior engineers"
                    ]
                ),
                Experience(
                    id=uuid4(),
                    title="Software Engineer",
                    company="Startup Inc",
                    start_date="Jun 2017",
                    end_date="Dec 2019",
                    bullets=[
                        "Built REST APIs using Python and FastAPI",
                        "Implemented CI/CD pipelines with GitHub Actions"
                    ]
                )
            ],
            skills=["Python", "JavaScript", "React", "AWS", "Docker", "PostgreSQL"],
            projects=[],
            education=[
                Education(
                    id=uuid4(),
                    degree="B.S. Computer Science",
                    institution="State University",
                    graduation_date="2017",
                    gpa="3.8"
                )
            ],
            certifications=["AWS Certified Developer", "Python Professional Certificate"]
        )
    )


class TestResumeGeneratorService:
    """Tests for ResumeGeneratorService."""
    
    def test_generate_creates_valid_docx(self, sample_resume):
        """Test that generator creates a valid DOCX file."""
        generator = ResumeGeneratorService()
        content = generator.generate(sample_resume)
        
        # Verify it's a valid DOCX by opening it
        doc = Document(BytesIO(content))
        
        # Check that content exists
        assert len(doc.paragraphs) > 0
    
    def test_generate_includes_contact_info(self, sample_resume):
        """Test that contact info is included in the document."""
        generator = ResumeGeneratorService()
        content = generator.generate(sample_resume)
        
        doc = Document(BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
        
        assert "John Doe" in text
        assert "john@example.com" in text
    
    def test_generate_includes_experience(self, sample_resume):
        """Test that experience is included in the document."""
        generator = ResumeGeneratorService()
        content = generator.generate(sample_resume)
        
        doc = Document(BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
        
        assert "Senior Software Engineer" in text
        assert "Tech Corp" in text
        assert "microservices" in text
    
    def test_generate_includes_skills(self, sample_resume):
        """Test that skills are included in the document."""
        generator = ResumeGeneratorService()
        content = generator.generate(sample_resume)
        
        doc = Document(BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
        
        assert "Python" in text
        assert "React" in text
        assert "AWS" in text
    
    def test_generate_includes_education(self, sample_resume):
        """Test that education is included in the document."""
        generator = ResumeGeneratorService()
        content = generator.generate(sample_resume)
        
        doc = Document(BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
        
        assert "B.S. Computer Science" in text
        assert "State University" in text
    
    def test_generate_includes_certifications(self, sample_resume):
        """Test that certifications are included in the document."""
        generator = ResumeGeneratorService()
        content = generator.generate(sample_resume)
        
        doc = Document(BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
        
        assert "AWS Certified Developer" in text
    
    def test_generate_handles_minimal_resume(self):
        """Test generating a resume with minimal information."""
        minimal_resume = Resume(
            id=uuid4(),
            filename="minimal.docx",
            sections=ResumeSection(
                contact=ContactInfo(name="Jane Smith"),
                summary="",
                experience=[],
                skills=[],
                projects=[],
                education=[],
                certifications=[]
            )
        )
        
        generator = ResumeGeneratorService()
        content = generator.generate(minimal_resume)
        
        doc = Document(BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
        
        assert "Jane Smith" in text


class TestExportAPIEndpoints:
    """Tests for Export API endpoints."""
    
    def setup_method(self):
        """Setup for each test."""
        storage = get_storage()
        storage.clear_all()
    
    def test_export_nonexistent_resume_returns_404(self, client):
        """Test that exporting non-existent resume returns 404."""
        response = client.post(
            f"/api/resume/{uuid4()}/export",
            json={"format": "docx"}
        )
        assert response.status_code == 404
    
    def test_export_invalid_format_returns_400(self, client, sample_resume):
        """Test that invalid format returns 400."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        
        response = client.post(
            f"/api/resume/{sample_resume.id}/export",
            json={"format": "pdf"}
        )
        assert response.status_code == 400
        assert "DOCX" in response.json()["detail"]
    
    def test_export_valid_resume_returns_docx(self, client, sample_resume):
        """Test that exporting valid resume returns DOCX."""
        storage = get_storage()
        storage.save_resume(sample_resume)
        
        response = client.post(
            f"/api/resume/{sample_resume.id}/export",
            json={"format": "docx"}
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        assert "attachment" in response.headers["content-disposition"]
        
        # Verify it's a valid DOCX
        doc = Document(BytesIO(response.content))
        assert len(doc.paragraphs) > 0
    
    def test_export_invalid_uuid_returns_400(self, client):
        """Test that invalid UUID returns 400."""
        response = client.post(
            "/api/resume/not-a-uuid/export",
            json={"format": "docx"}
        )
        assert response.status_code == 400

