"""Resume data models."""

from datetime import datetime, UTC
from typing import Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    """Return current UTC time."""
    return datetime.now(UTC)


class ContactInfo(BaseModel):
    """Contact information section."""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None


class Experience(BaseModel):
    """Work experience entry."""
    id: UUID = Field(default_factory=uuid4)
    title: str
    company: str
    start_date: str
    end_date: Optional[str] = None
    bullets: list[str] = Field(default_factory=list)


class Project(BaseModel):
    """Project entry."""
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str = ""
    technologies: list[str] = Field(default_factory=list)
    bullets: list[str] = Field(default_factory=list)


class Education(BaseModel):
    """Education entry."""
    id: UUID = Field(default_factory=uuid4)
    degree: str
    institution: str
    graduation_date: Optional[str] = None
    gpa: Optional[str] = None


class ResumeSection(BaseModel):
    """All resume sections."""
    contact: ContactInfo
    summary: str = ""
    experience: list[Experience] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class Resume(BaseModel):
    """Complete resume data structure."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174001",
                "filename": "john_doe_resume.docx",
                "sections": {
                    "contact": {
                        "name": "John Doe",
                        "email": "john@example.com",
                        "phone": "+1-555-0123",
                        "location": "San Francisco, CA",
                        "linkedin": "linkedin.com/in/johndoe"
                    },
                    "summary": "Experienced software engineer with 5+ years...",
                    "experience": [
                        {
                            "id": "123e4567-e89b-12d3-a456-426614174002",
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
                            "id": "123e4567-e89b-12d3-a456-426614174003",
                            "degree": "B.S. Computer Science",
                            "institution": "State University",
                            "graduation_date": "2018",
                            "gpa": "3.8"
                        }
                    ],
                    "certifications": ["AWS Certified Developer"]
                },
                "parsed_at": "2024-01-15T10:30:00Z"
            }
        }
    )
    
    id: UUID = Field(default_factory=uuid4)
    filename: str
    sections: ResumeSection
    parsed_at: datetime = Field(default_factory=utc_now)

