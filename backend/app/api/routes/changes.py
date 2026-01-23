"""Change management API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.models.change import ChangeLog, ChangeObject
from app.models.resume import Resume
from app.services.change_engine import (
    get_change_engine,
    ChangeEngineError,
    ChangeNotFoundError,
    ChangeAlreadyProcessedError,
)

router = APIRouter()


class GenerateChangesRequest(BaseModel):
    """Request model for generating changes."""
    resume_id: str
    jd_id: str


class GenerateChangesResponse(BaseModel):
    """Response model for change generation."""
    success: bool
    session_id: str
    changes: list[ChangeObject]


class AcceptRejectRequest(BaseModel):
    """Request model for accept/reject/revert operations."""
    session_id: str


class ChangeActionResponse(BaseModel):
    """Response model for change actions."""
    success: bool
    change: ChangeObject
    resume: Resume | None = None


@router.post("/changes/generate", response_model=GenerateChangesResponse)
async def generate_changes(request: GenerateChangesRequest):
    """
    Generate suggested changes based on resume and JD comparison.
    
    Args:
        request: Contains resume_id and jd_id
        
    Returns:
        Session ID and list of suggested changes
    """
    engine = get_change_engine()
    
    try:
        resume_uuid = UUID(request.resume_id)
        jd_uuid = UUID(request.jd_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
    
    try:
        change_log = await engine.generate_changes(resume_uuid, jd_uuid)
        return GenerateChangesResponse(
            success=True,
            session_id=str(change_log.session_id),
            changes=change_log.changes
        )
    except ChangeEngineError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/changes/{change_id}/accept", response_model=ChangeActionResponse)
async def accept_change(change_id: str, request: AcceptRejectRequest):
    """
    Accept a suggested change.
    
    Args:
        change_id: The change ID to accept
        request: Contains session_id
        
    Returns:
        Updated change and resume state
    """
    engine = get_change_engine()
    
    try:
        change_uuid = UUID(change_id)
        session_uuid = UUID(request.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
    
    try:
        resume, change_log = engine.accept_change(session_uuid, change_uuid)
        change = change_log.find_change(change_uuid)
        return ChangeActionResponse(
            success=True,
            change=change,
            resume=resume
        )
    except ChangeNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ChangeAlreadyProcessedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ChangeEngineError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/changes/{change_id}/reject", response_model=ChangeActionResponse)
async def reject_change(change_id: str, request: AcceptRejectRequest):
    """
    Reject a suggested change.
    
    Args:
        change_id: The change ID to reject
        request: Contains session_id
        
    Returns:
        Updated change status
    """
    engine = get_change_engine()
    
    try:
        change_uuid = UUID(change_id)
        session_uuid = UUID(request.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
    
    try:
        change_log = engine.reject_change(session_uuid, change_uuid)
        change = change_log.find_change(change_uuid)
        return ChangeActionResponse(
            success=True,
            change=change,
            resume=None
        )
    except ChangeNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ChangeAlreadyProcessedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ChangeEngineError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/changes/{change_id}/revert", response_model=ChangeActionResponse)
async def revert_change(change_id: str, request: AcceptRejectRequest):
    """
    Revert a previously accepted change.
    
    Args:
        change_id: The change ID to revert
        request: Contains session_id
        
    Returns:
        Updated resume state
    """
    engine = get_change_engine()
    
    try:
        change_uuid = UUID(change_id)
        session_uuid = UUID(request.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
    
    try:
        resume, change_log = engine.revert_change(session_uuid, change_uuid)
        change = change_log.find_change(change_uuid)
        return ChangeActionResponse(
            success=True,
            change=change,
            resume=resume
        )
    except ChangeNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ChangeEngineError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/changes/session/{session_id}", response_model=ChangeLog)
async def get_change_session(session_id: str):
    """
    Get a change session by ID.
    
    Args:
        session_id: The session ID
        
    Returns:
        Change log for the session
    """
    engine = get_change_engine()
    
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
    
    change_log = engine.get_change_log(session_uuid)
    if not change_log:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return change_log

