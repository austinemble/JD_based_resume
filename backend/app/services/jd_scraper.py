"""Job Description scraping service using Playwright."""

import re
from typing import Optional
from urllib.parse import urlparse
from uuid import uuid4

from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeout

from app.config import settings
from app.models.jd import JobDescription


class JDScraperError(Exception):
    """Custom exception for JD scraping errors."""
    pass


class InvalidURLError(JDScraperError):
    """Raised when URL is invalid or from unsupported domain."""
    pass


class ScrapeFailedError(JDScraperError):
    """Raised when scraping fails."""
    pass


def validate_url(url: str) -> bool:
    """
    Validate if the URL is from an allowed job posting domain.
    
    Args:
        url: The URL to validate
        
    Returns:
        True if URL is valid and from allowed domain
        
    Raises:
        InvalidURLError: If URL is invalid or from unsupported domain
    """
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise InvalidURLError(f"Invalid URL format: {url}")
        
        domain = parsed.netloc.lower()
        # Remove 'www.' prefix if present
        if domain.startswith('www.'):
            domain = domain[4:]
        
        # Check if domain is in allowed list
        is_allowed = any(
            domain == allowed or domain.endswith('.' + allowed)
            for allowed in settings.allowed_jd_domains
        )
        
        if not is_allowed:
            raise InvalidURLError(
                f"Domain '{domain}' is not in the allowed list. "
                f"Supported domains: {', '.join(settings.allowed_jd_domains)}"
            )
        
        return True
    except InvalidURLError:
        raise
    except Exception as e:
        raise InvalidURLError(f"URL validation failed: {str(e)}")


def extract_job_title(text: str, page_title: str) -> str:
    """Extract job title from page content or title."""
    # Common patterns for job titles
    patterns = [
        r'(?:job\s*title|position|role)\s*[:\-]\s*([^\n\r]+)',
        r'<h1[^>]*>([^<]+)</h1>',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            if len(title) > 5 and len(title) < 200:
                return title
    
    # Fallback to page title, cleaned up
    if page_title:
        # Remove common suffixes like "| LinkedIn", "- Indeed"
        cleaned = re.sub(r'\s*[\|\-]\s*(LinkedIn|Indeed|Glassdoor|Monster|ZipRecruiter).*$', '', page_title, flags=re.IGNORECASE)
        cleaned = re.sub(r'\s*[\|\-]\s*Job\s*$', '', cleaned, flags=re.IGNORECASE)
        return cleaned.strip()
    
    return "Unknown Position"


def extract_company_name(text: str) -> Optional[str]:
    """Extract company name from page content."""
    patterns = [
        r'(?:company|employer|organization)\s*[:\-]\s*([^\n\r]+)',
        r'(?:at|@)\s+([A-Z][A-Za-z0-9\s&,\.]+?)(?:\s*[\|\-\n]|$)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            company = match.group(1).strip()
            if len(company) > 1 and len(company) < 100:
                return company
    
    return None


def extract_list_items(text: str, section_keywords: list[str]) -> list[str]:
    """Extract bullet points or list items from a section."""
    items = []
    
    # Find section by keywords
    for keyword in section_keywords:
        pattern = rf'{keyword}[:\s]*\n?((?:[\s•\-\*\d\.]+[^\n]+\n?)+)'
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            section_text = match.group(1)
            # Extract individual items
            lines = re.split(r'\n|(?:[\•\-\*]|\d+\.)\s*', section_text)
            for line in lines:
                cleaned = line.strip()
                if cleaned and len(cleaned) > 10:
                    items.append(cleaned)
    
    return items[:20]  # Limit to 20 items


def extract_skills(text: str) -> list[str]:
    """Extract skills from job description text."""
    skills = set()
    
    # Common technical skills to look for
    common_skills = [
        'Python', 'JavaScript', 'TypeScript', 'Java', 'C\\+\\+', 'C#', 'Go', 'Rust', 'Ruby',
        'React', 'Angular', 'Vue', 'Node\\.js', 'Django', 'Flask', 'FastAPI', 'Spring',
        'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Terraform',
        'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch',
        'Git', 'CI/CD', 'Jenkins', 'GitHub Actions',
        'REST', 'GraphQL', 'gRPC', 'Microservices',
        'Agile', 'Scrum', 'Kanban',
        'Machine Learning', 'AI', 'Deep Learning', 'NLP',
        'HTML', 'CSS', 'SASS', 'Tailwind',
        'Linux', 'Unix', 'Bash', 'Shell',
        'SQL', 'NoSQL', 'Data Analysis', 'ETL',
    ]
    
    for skill in common_skills:
        if re.search(rf'\b{skill}\b', text, re.IGNORECASE):
            # Normalize skill name
            normalized = skill.replace('\\', '').replace('.', '.')
            skills.add(normalized)
    
    # Also look for skills sections
    skill_section_items = extract_list_items(text, ['skills', 'requirements', 'qualifications', 'tech stack'])
    for item in skill_section_items:
        # Extract short phrases that might be skills
        words = item.split(',')
        for word in words:
            cleaned = word.strip()
            if 2 < len(cleaned) < 50:
                skills.add(cleaned)
    
    return list(skills)[:30]  # Limit to 30 skills


def extract_keywords(text: str) -> list[str]:
    """Extract important keywords from job description."""
    keywords = set()
    
    # Industry/domain keywords
    domain_keywords = [
        'fintech', 'healthcare', 'e-commerce', 'saas', 'b2b', 'b2c',
        'startup', 'enterprise', 'scale-up',
        'remote', 'hybrid', 'on-site', 'full-time', 'part-time', 'contract',
        'senior', 'junior', 'lead', 'principal', 'staff', 'manager', 'director',
        'backend', 'frontend', 'full-stack', 'devops', 'sre', 'data engineer',
        'product', 'platform', 'infrastructure', 'security',
    ]
    
    text_lower = text.lower()
    for keyword in domain_keywords:
        if keyword in text_lower:
            keywords.add(keyword)
    
    return list(keywords)[:20]


def clean_text(text: str) -> str:
    """Clean extracted text by removing extra whitespace and irrelevant content."""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove common navigation/UI elements
    text = re.sub(r'(Sign in|Log in|Apply now|Save job|Share|Report)[\s\|]*', '', text, flags=re.IGNORECASE)
    return text.strip()


class JDScraperService:
    """Service for scraping job descriptions from URLs."""
    
    def __init__(self):
        self._browser: Optional[Browser] = None
    
    async def _get_browser(self) -> Browser:
        """Get or create browser instance."""
        if self._browser is None:
            playwright = await async_playwright().start()
            self._browser = await playwright.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
        return self._browser
    
    async def close(self):
        """Close browser instance."""
        if self._browser:
            await self._browser.close()
            self._browser = None
    
    async def scrape(self, url: str) -> JobDescription:
        """
        Scrape job description from URL.
        
        Args:
            url: The job posting URL
            
        Returns:
            Structured JobDescription object
            
        Raises:
            InvalidURLError: If URL is invalid or unsupported
            ScrapeFailedError: If scraping fails
        """
        # Validate URL first
        validate_url(url)
        
        try:
            browser = await self._get_browser()
            page: Page = await browser.new_page()
            
            try:
                # Navigate to page with timeout
                await page.goto(url, timeout=settings.scrape_timeout, wait_until='domcontentloaded')
                
                # Wait for content to load
                await page.wait_for_timeout(2000)
                
                # Get page title
                page_title = await page.title()
                
                # Try to get main content area
                content_selectors = [
                    'article',
                    '[class*="job-description"]',
                    '[class*="job-details"]',
                    '[class*="description"]',
                    'main',
                    '.content',
                    '#content',
                ]
                
                text_content = ""
                for selector in content_selectors:
                    try:
                        element = await page.query_selector(selector)
                        if element:
                            text_content = await element.inner_text()
                            if len(text_content) > 200:
                                break
                    except Exception:
                        continue
                
                # Fallback to body text if no specific content found
                if len(text_content) < 200:
                    text_content = await page.inner_text('body')
                
                # Clean the text
                raw_text = clean_text(text_content)
                
                # Extract structured data
                title = extract_job_title(raw_text, page_title)
                company = extract_company_name(raw_text)
                responsibilities = extract_list_items(raw_text, ['responsibilities', 'duties', 'what you will do', 'your role'])
                required_skills = extract_list_items(raw_text, ['required', 'must have', 'requirements', 'qualifications'])
                preferred_skills = extract_list_items(raw_text, ['preferred', 'nice to have', 'bonus', 'plus'])
                skills = extract_skills(raw_text)
                keywords = extract_keywords(raw_text)
                
                # Create JobDescription object
                return JobDescription(
                    id=uuid4(),
                    url=url,
                    title=title,
                    company=company,
                    responsibilities=responsibilities,
                    required_skills=required_skills,
                    preferred_skills=preferred_skills,
                    keywords=list(set(keywords + skills)),  # Combine keywords and skills
                    raw_text=raw_text[:10000],  # Limit raw text size
                )
                
            finally:
                await page.close()
                
        except PlaywrightTimeout:
            raise ScrapeFailedError(f"Timeout while loading page: {url}")
        except InvalidURLError:
            raise
        except Exception as e:
            raise ScrapeFailedError(f"Failed to scrape job description: {str(e)}")


# Singleton instance
_scraper_service: Optional[JDScraperService] = None


def get_jd_scraper() -> JDScraperService:
    """Get or create JD scraper service instance."""
    global _scraper_service
    if _scraper_service is None:
        _scraper_service = JDScraperService()
    return _scraper_service
