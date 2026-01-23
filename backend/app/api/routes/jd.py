"""Job Description API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from app.models.jd import JobDescription
from app.services.jd_scraper import (
    get_jd_scraper,
    InvalidURLError,
    ScrapeFailedError,
)
from app.services.storage import get_storage

router = APIRouter()


class ScrapeRequest(BaseModel):
    """Request model for JD scraping."""
    url: HttpUrl


class ScrapeResponse(BaseModel):
    """Response model for JD scraping."""
    success: bool
    job_description: JobDescription


@router.post("/jd/scrape", response_model=ScrapeResponse)
async def scrape_jd(request: ScrapeRequest):
    """
    Scrape job description from URL.
    
    Args:
        request: Contains the URL to scrape
        
    Returns:
        Structured job description data
    """
    scraper = get_jd_scraper()
    storage = get_storage()
    
    try:
        jd = await scraper.scrape(str(request.url))
        storage.save_jd(jd)
        return ScrapeResponse(success=True, job_description=jd)
    except InvalidURLError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ScrapeFailedError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/jd/{jd_id}", response_model=JobDescription)
async def get_jd(jd_id: str):
    """
    Get job description by ID.
    
    Args:
        jd_id: The job description ID
        
    Returns:
        Job description data
    """
    storage = get_storage()
    
    try:
        uuid = UUID(jd_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid job description ID format")
    
    jd = storage.get_jd(uuid)
    if jd is None:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    return jd

