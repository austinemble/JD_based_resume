"""Job Description data models."""

from datetime import datetime, UTC
from typing import Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


def utc_now() -> datetime:
    """Return current UTC time."""
    return datetime.now(UTC)


class JobDescription(BaseModel):
    """Structured job description data."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "url": "https://www.linkedin.com/jobs/view/123456",
                "title": "Senior Software Engineer",
                "company": "Tech Corp",
                "responsibilities": [
                    "Design and implement scalable systems",
                    "Lead technical discussions"
                ],
                "required_skills": ["Python", "FastAPI", "PostgreSQL"],
                "preferred_skills": ["React", "TypeScript"],
                "keywords": ["microservices", "REST API", "agile"],
                "raw_text": "Full job description text...",
                "extracted_at": "2024-01-15T10:30:00Z"
            }
        }
    )
    
    id: UUID = Field(default_factory=uuid4)
    url: HttpUrl
    title: str
    company: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    raw_text: str = ""
    extracted_at: datetime = Field(default_factory=utc_now)

