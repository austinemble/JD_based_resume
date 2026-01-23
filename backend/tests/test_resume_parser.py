"""Tests for Resume Parser Service."""

import pytest
from io import BytesIO
from docx import Document

from app.services.resume_parser import (
    detect_section,
    is_heading,
    extract_contact_info,
    extract_skills,
    parse_experience_entry,
    parse_education_entry,
    ResumeParserService,
    InvalidFileError,
)


def create_test_docx(paragraphs: list[tuple[str, bool]]) -> bytes:
    """
    Create a test DOCX file with given paragraphs.
    
    Args:
        paragraphs: List of (text, is_bold) tuples
        
    Returns:
        DOCX file content as bytes
    """
    doc = Document()
    for text, is_bold in paragraphs:
        para = doc.add_paragraph()
        run = para.add_run(text)
        run.bold = is_bold
    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()


class TestSectionDetection:
    """Tests for section detection."""
    
    def test_detect_experience_section(self):
        """Test detecting experience section."""
        assert detect_section("Experience") == "experience"
        assert detect_section("WORK EXPERIENCE") == "experience"
        assert detect_section("Professional Experience") == "experience"
        assert detect_section("Employment History") == "experience"
    
    def test_detect_education_section(self):
        """Test detecting education section."""
        assert detect_section("Education") == "education"
        assert detect_section("EDUCATION") == "education"
        assert detect_section("Academic Background") == "education"
    
    def test_detect_skills_section(self):
        """Test detecting skills section."""
        assert detect_section("Skills") == "skills"
        assert detect_section("Technical Skills") == "skills"
        assert detect_section("SKILLS") == "skills"
    
    def test_detect_projects_section(self):
        """Test detecting projects section."""
        assert detect_section("Projects") == "projects"
        assert detect_section("Personal Projects") == "projects"
    
    def test_detect_summary_section(self):
        """Test detecting summary section."""
        assert detect_section("Summary") == "summary"
        assert detect_section("Professional Summary") == "summary"
        assert detect_section("Career Objective") == "summary"
        assert detect_section("Profile") == "summary"
    
    def test_unknown_section_returns_none(self):
        """Test that unknown section returns None."""
        assert detect_section("Random Header") is None
        assert detect_section("Some Other Text") is None


class TestContactInfoExtraction:
    """Tests for contact info extraction."""
    
    def test_extract_email(self):
        """Test extracting email."""
        paragraphs = [
            "John Doe",
            "john.doe@example.com",
            "San Francisco, CA"
        ]
        contact = extract_contact_info(paragraphs)
        assert contact.email == "john.doe@example.com"
    
    def test_extract_phone(self):
        """Test extracting phone number."""
        paragraphs = [
            "John Doe",
            "+1-555-123-4567",
        ]
        contact = extract_contact_info(paragraphs)
        assert contact.phone is not None
        assert "555" in contact.phone
    
    def test_extract_linkedin(self):
        """Test extracting LinkedIn URL."""
        paragraphs = [
            "John Doe",
            "linkedin.com/in/johndoe",
        ]
        contact = extract_contact_info(paragraphs)
        assert contact.linkedin is not None
        assert "johndoe" in contact.linkedin
    
    def test_extract_name(self):
        """Test extracting name."""
        paragraphs = [
            "John Doe",
            "john@example.com",
        ]
        contact = extract_contact_info(paragraphs)
        assert contact.name == "John Doe"
    
    def test_extract_location(self):
        """Test extracting location."""
        paragraphs = [
            "John Doe",
            "San Francisco, CA",
        ]
        contact = extract_contact_info(paragraphs)
        assert contact.location is not None
        assert "San Francisco" in contact.location


class TestSkillsExtraction:
    """Tests for skills extraction."""
    
    def test_extract_comma_separated_skills(self):
        """Test extracting comma-separated skills."""
        paragraphs = ["Python, JavaScript, React, Node.js, PostgreSQL"]
        skills = extract_skills(paragraphs)
        assert "Python" in skills
        assert "JavaScript" in skills
        assert "React" in skills
    
    def test_extract_bullet_point_skills(self):
        """Test extracting bullet point skills."""
        paragraphs = [
            "• Python",
            "• JavaScript", 
            "• React"
        ]
        skills = extract_skills(paragraphs)
        assert "Python" in skills
        assert "JavaScript" in skills
    
    def test_deduplicate_skills(self):
        """Test that duplicate skills are removed."""
        paragraphs = ["Python, Python, JavaScript"]
        skills = extract_skills(paragraphs)
        python_count = sum(1 for s in skills if s == "Python")
        assert python_count == 1


class TestExperienceEntryParsing:
    """Tests for experience entry parsing."""
    
    def test_parse_standard_entry(self):
        """Test parsing standard experience entry."""
        lines = [
            "Software Engineer at Google",
            "Jan 2020 - Present",
            "• Built scalable microservices",
            "• Led team of 5 engineers"
        ]
        exp = parse_experience_entry(lines)
        assert exp is not None
        assert exp.title == "Software Engineer"
        assert "Google" in exp.company
        assert len(exp.bullets) >= 1
    
    def test_parse_entry_with_pipe_separator(self):
        """Test parsing entry with pipe separator."""
        lines = [
            "Senior Developer | Tech Corp",
            "2018 - 2020",
            "• Developed features"
        ]
        exp = parse_experience_entry(lines)
        assert exp is not None
        assert exp.title == "Senior Developer"
        assert "Tech" in exp.company


class TestEducationEntryParsing:
    """Tests for education entry parsing."""
    
    def test_parse_standard_entry(self):
        """Test parsing standard education entry."""
        lines = [
            "Bachelor of Science in Computer Science",
            "Stanford University",
            "2018",
            "GPA: 3.8"
        ]
        edu = parse_education_entry(lines)
        assert edu is not None
        assert "Bachelor" in edu.degree or "Computer Science" in edu.degree
        assert edu.gpa == "3.8"
    
    def test_parse_entry_with_abbreviated_degree(self):
        """Test parsing entry with abbreviated degree."""
        lines = [
            "B.S. Computer Science",
            "MIT",
            "2020"
        ]
        edu = parse_education_entry(lines)
        assert edu is not None
        assert "B.S." in edu.degree or "Computer Science" in edu.degree


class TestResumeParserService:
    """Tests for ResumeParserService class."""
    
    def test_parse_simple_resume(self):
        """Test parsing a simple resume."""
        paragraphs = [
            ("John Doe", True),
            ("john@example.com | San Francisco, CA", False),
            ("Summary", True),
            ("Experienced software engineer with 5 years of experience.", False),
            ("Experience", True),
            ("Software Engineer at Google", True),
            ("Jan 2020 - Present", False),
            ("• Built scalable services", False),
            ("Education", True),
            ("B.S. Computer Science", False),
            ("Stanford University, 2018", False),
            ("Skills", True),
            ("Python, JavaScript, React, AWS", False),
        ]
        
        content = create_test_docx(paragraphs)
        parser = ResumeParserService()
        resume = parser.parse(content, "test_resume.docx")
        
        assert resume.filename == "test_resume.docx"
        assert resume.sections.contact.name == "John Doe"
        assert "software engineer" in resume.sections.summary.lower()
    
    def test_parse_invalid_file_raises_error(self):
        """Test that invalid file raises error."""
        parser = ResumeParserService()
        
        with pytest.raises(InvalidFileError):
            parser.parse(b"not a valid docx file", "test.docx")
    
    def test_parse_empty_resume(self):
        """Test parsing empty resume returns defaults."""
        doc = Document()
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        content = buffer.read()
        
        parser = ResumeParserService()
        resume = parser.parse(content, "empty.docx")
        
        assert resume.filename == "empty.docx"
        assert resume.sections.contact.name == "Unknown"


class TestResumeAPIEndpoints:
    """Tests for Resume API endpoints."""
    
    def test_parse_invalid_file_type_returns_400(self, client):
        """Test that non-DOCX file returns 400."""
        response = client.post(
            "/api/resume/parse",
            files={"file": ("test.txt", b"Hello world", "text/plain")}
        )
        assert response.status_code == 400
        assert "DOCX" in response.json()["detail"]
    
    def test_parse_valid_docx(self, client):
        """Test parsing a valid DOCX file."""
        paragraphs = [
            ("Test User", True),
            ("test@example.com", False),
            ("Summary", True),
            ("Test summary.", False),
        ]
        content = create_test_docx(paragraphs)
        
        response = client.post(
            "/api/resume/parse",
            files={"file": ("resume.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "resume" in data
    
    def test_get_nonexistent_resume_returns_404(self, client):
        """Test that getting non-existent resume returns 404."""
        response = client.get("/api/resume/123e4567-e89b-12d3-a456-426614174000")
        assert response.status_code == 404
    
    def test_get_invalid_resume_id_returns_400(self, client):
        """Test that invalid resume ID format returns 400."""
        response = client.get("/api/resume/not-a-valid-uuid")
        assert response.status_code == 400

