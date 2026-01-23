"""Tests for JD Scraper Service."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.jd_scraper import (
    validate_url,
    extract_job_title,
    extract_company_name,
    extract_skills,
    extract_keywords,
    extract_list_items,
    clean_text,
    InvalidURLError,
    JDScraperService,
)


class TestURLValidation:
    """Tests for URL validation."""
    
    def test_valid_linkedin_url(self):
        """Test valid LinkedIn URL."""
        url = "https://www.linkedin.com/jobs/view/123456"
        assert validate_url(url) is True
    
    def test_valid_indeed_url(self):
        """Test valid Indeed URL."""
        url = "https://indeed.com/viewjob?jk=abc123"
        assert validate_url(url) is True
    
    def test_valid_glassdoor_url(self):
        """Test valid Glassdoor URL."""
        url = "https://www.glassdoor.com/job-listing/software-engineer"
        assert validate_url(url) is True
    
    def test_valid_lever_url(self):
        """Test valid Lever URL."""
        url = "https://jobs.lever.co/company/position-id"
        assert validate_url(url) is True
    
    def test_valid_greenhouse_url(self):
        """Test valid Greenhouse URL."""
        url = "https://boards.greenhouse.io/company/jobs/123"
        assert validate_url(url) is True
    
    def test_invalid_domain(self):
        """Test URL from unsupported domain."""
        url = "https://example.com/jobs/123"
        with pytest.raises(InvalidURLError) as exc:
            validate_url(url)
        assert "not in the allowed list" in str(exc.value)
    
    def test_invalid_url_format(self):
        """Test invalid URL format."""
        url = "not-a-valid-url"
        with pytest.raises(InvalidURLError):
            validate_url(url)
    
    def test_empty_url(self):
        """Test empty URL."""
        with pytest.raises(InvalidURLError):
            validate_url("")


class TestJobTitleExtraction:
    """Tests for job title extraction."""
    
    def test_extract_from_page_title(self):
        """Test extracting title from page title."""
        text = "Some job description text"
        page_title = "Senior Software Engineer | LinkedIn"
        title = extract_job_title(text, page_title)
        assert title == "Senior Software Engineer"
    
    def test_extract_from_page_title_indeed(self):
        """Test extracting title from Indeed page title."""
        text = "Some job description text"
        page_title = "Data Scientist - Indeed"
        title = extract_job_title(text, page_title)
        assert title == "Data Scientist"
    
    def test_fallback_to_unknown(self):
        """Test fallback when no title found."""
        text = ""
        page_title = ""
        title = extract_job_title(text, page_title)
        assert title == "Unknown Position"


class TestCompanyNameExtraction:
    """Tests for company name extraction."""
    
    def test_extract_company_with_at(self):
        """Test extracting company with 'at' keyword."""
        text = "Senior Engineer at Google Inc."
        company = extract_company_name(text)
        assert company is not None
        assert "Google" in company
    
    def test_no_company_found(self):
        """Test when no company name found."""
        text = "This is a job posting"
        company = extract_company_name(text)
        assert company is None


class TestSkillsExtraction:
    """Tests for skills extraction."""
    
    def test_extract_common_skills(self):
        """Test extracting common technical skills."""
        text = """
        We are looking for a developer with experience in:
        - Python
        - JavaScript
        - React
        - PostgreSQL
        - Docker
        - AWS
        """
        skills = extract_skills(text)
        assert "Python" in skills
        assert "JavaScript" in skills
        assert "React" in skills
        assert "PostgreSQL" in skills
        assert "Docker" in skills
        assert "AWS" in skills
    
    def test_extract_skills_case_insensitive(self):
        """Test that skill extraction is case insensitive."""
        text = "Must have experience with python, JAVASCRIPT, and react"
        skills = extract_skills(text)
        skill_lower = [s.lower() for s in skills]
        assert "python" in skill_lower
        assert "javascript" in skill_lower
        assert "react" in skill_lower
    
    def test_skill_limit(self):
        """Test that skills are limited to 30."""
        # Create text with many skills
        text = " ".join(["Python"] * 100)
        skills = extract_skills(text)
        assert len(skills) <= 30


class TestKeywordsExtraction:
    """Tests for keywords extraction."""
    
    def test_extract_work_mode_keywords(self):
        """Test extracting work mode keywords."""
        text = "This is a remote position for a full-time senior engineer"
        keywords = extract_keywords(text)
        assert "remote" in keywords
        assert "full-time" in keywords
        assert "senior" in keywords
    
    def test_extract_domain_keywords(self):
        """Test extracting domain keywords."""
        text = "Join our fintech startup working on B2B SaaS products"
        keywords = extract_keywords(text)
        assert "fintech" in keywords
        assert "startup" in keywords
        assert "b2b" in keywords
        assert "saas" in keywords


class TestListItemsExtraction:
    """Tests for list items extraction."""
    
    def test_extract_responsibilities(self):
        """Test extracting responsibilities."""
        text = """
        Responsibilities:
        - Design and implement features
        - Write unit tests
        - Collaborate with team members
        """
        items = extract_list_items(text, ['responsibilities'])
        assert len(items) >= 2
    
    def test_extract_requirements(self):
        """Test extracting requirements."""
        text = """
        Requirements:
        • 5+ years of experience
        • Strong Python skills
        • Experience with cloud platforms
        """
        items = extract_list_items(text, ['requirements'])
        assert len(items) >= 2


class TestTextCleaning:
    """Tests for text cleaning."""
    
    def test_remove_extra_whitespace(self):
        """Test removing extra whitespace."""
        text = "Hello    world\n\n\ntest"
        cleaned = clean_text(text)
        assert "    " not in cleaned
        assert "\n\n" not in cleaned
    
    def test_remove_ui_elements(self):
        """Test removing UI element text."""
        text = "Sign in to apply Save job Share This is the actual content"
        cleaned = clean_text(text)
        assert "Sign in" not in cleaned
        assert "Save job" not in cleaned
        assert "actual content" in cleaned


class TestJDScraperService:
    """Tests for JDScraperService class."""
    
    @pytest.mark.asyncio
    async def test_invalid_url_raises_error(self):
        """Test that invalid URL raises error."""
        scraper = JDScraperService()
        
        # This should raise without making any network calls
        with pytest.raises(InvalidURLError):
            await scraper.scrape("https://invalid-domain.com/job")


class TestJDAPIEndpoints:
    """Tests for JD API endpoints."""
    
    def test_scrape_invalid_url_returns_400(self, client):
        """Test that invalid URL returns 400 error."""
        response = client.post(
            "/api/jd/scrape",
            json={"url": "https://invalid-domain.com/job"}
        )
        assert response.status_code == 400
        assert "not in the allowed list" in response.json()["detail"]
    
    def test_get_nonexistent_jd_returns_404(self, client):
        """Test that getting non-existent JD returns 404."""
        response = client.get("/api/jd/123e4567-e89b-12d3-a456-426614174000")
        assert response.status_code == 404
    
    def test_get_invalid_jd_id_returns_400(self, client):
        """Test that invalid JD ID format returns 400."""
        response = client.get("/api/jd/not-a-valid-uuid")
        assert response.status_code == 400
        assert "Invalid" in response.json()["detail"]

