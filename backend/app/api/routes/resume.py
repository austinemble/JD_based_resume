"""Resume API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from app.models.resume import Resume
from app.services.resume_parser import (
    get_resume_parser,
    InvalidFileError,
    ParseFailedError,
)
from app.services.storage import get_storage

router = APIRouter()


class ParseResponse(BaseModel):
    """Response model for resume parsing."""
    success: bool
    resume: Resume


@router.post("/resume/parse", response_model=ParseResponse)
async def parse_resume(file: UploadFile = File(...)):
    """
    Parse uploaded resume DOCX file.
    
    Args:
        file: The DOCX file to parse
        
    Returns:
        Structured resume data
    """
    # Validate file type
    if not file.filename or not file.filename.endswith('.docx'):
        raise HTTPException(
            status_code=400, 
            detail="Invalid file type. Only DOCX files are accepted."
        )
    
    parser = get_resume_parser()
    storage = get_storage()
    
    try:
        # Read file content
        content = await file.read()
        
        # Parse the resume
        resume = parser.parse(content, file.filename)
        
        # Save to storage
        storage.save_resume(resume)
        
        return ParseResponse(success=True, resume=resume)
    except InvalidFileError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ParseFailedError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/resume/{resume_id}", response_model=Resume)
async def get_resume(resume_id: str):
    """
    Get resume by ID.
    
    Args:
        resume_id: The resume ID
        
    Returns:
        Resume data
    """
    storage = get_storage()
    
    try:
        uuid = UUID(resume_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid resume ID format")
    
    resume = storage.get_resume(uuid)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    return resume

