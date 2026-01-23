"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
def sample_jd_url():
    """Sample job description URL for testing."""
    return "https://www.linkedin.com/jobs/view/123456"


@pytest.fixture
def sample_resume_data():
    """Sample resume data for testing."""
    return {
        "filename": "test_resume.docx",
        "sections": {
            "contact": {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "+1-555-0123",
                "location": "San Francisco, CA"
            },
            "summary": "Experienced software engineer with 5+ years of experience.",
            "experience": [
                {
                    "title": "Senior Software Engineer",
                    "company": "Tech Corp",
                    "start_date": "2020-01",
                    "end_date": "Present",
                    "bullets": [
                        "Led development of microservices architecture",
                        "Improved system performance by 40%"
                    ]
                }
            ],
            "skills": ["Python", "JavaScript", "React", "PostgreSQL"],
            "projects": [],
            "education": [
                {
                    "degree": "B.S. Computer Science",
                    "institution": "State University",
                    "graduation_date": "2018"
                }
            ],
            "certifications": []
        }
    }

