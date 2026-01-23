"""Export API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional

from app.services.storage import get_storage
from app.services.resume_generator import get_resume_generator, ResumeGeneratorError

router = APIRouter()


class ExportRequest(BaseModel):
    """Request model for resume export."""
    format: str = "docx"
    template: Optional[str] = None


@router.post("/resume/{resume_id}/export")
async def export_resume(resume_id: str, request: ExportRequest):
    """
    Export resume to DOCX format.
    
    Args:
        resume_id: The resume ID to export
        request: Export options (format, template)
        
    Returns:
        DOCX file download
    """
    # Validate format
    if request.format != "docx":
        raise HTTPException(status_code=400, detail="Only DOCX format is supported")
    
    # Get resume from storage
    storage = get_storage()
    
    try:
        uuid = UUID(resume_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid resume ID format")
    
    resume = storage.get_resume(uuid)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Generate DOCX
    generator = get_resume_generator()
    
    try:
        docx_content = generator.generate(resume, request.template)
    except ResumeGeneratorError as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    # Generate filename
    contact_name = resume.sections.contact.name.replace(" ", "_")
    filename = f"{contact_name}_Resume.docx"
    
    return Response(
        content=docx_content,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )

