from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from typing import Optional
from uuid import UUID
from datetime import datetime
import math

from app.models.database import get_db
from app.models.call import Call, CallStatus, CallOutcome
from app.models.lead import Lead
from app.schemas.call import CallResponse, CallListResponse, CallTranscript

router = APIRouter()


@router.get("", response_model=CallListResponse)
async def list_calls(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    campaign_id: Optional[UUID] = None,
    status: Optional[CallStatus] = None,
    outcome: Optional[CallOutcome] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List calls with pagination and filters."""
    query = select(Call).options(selectinload(Call.lead))

    # Apply filters
    if campaign_id:
        query = query.where(Call.campaign_id == campaign_id)
    if status:
        query = query.where(Call.status == status)
    if outcome:
        query = query.where(Call.outcome == outcome)
    if start_date:
        query = query.where(Call.created_at >= start_date)
    if end_date:
        query = query.where(Call.created_at <= end_date)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Call.phone_number.ilike(search_term),
                Call.lead.has(Lead.name.ilike(search_term))
            )
        )

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Apply pagination
    query = query.order_by(Call.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    calls = result.scalars().all()

    # Build response with lead names
    items = []
    for call in calls:
        call_data = CallResponse.model_validate(call)
        if call.lead:
            call_data.lead_name = call.lead.name
        items.append(call_data)

    return CallListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1
    )


@router.get("/{call_id}", response_model=CallResponse)
async def get_call(
    call_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific call by ID."""
    result = await db.execute(
        select(Call)
        .options(selectinload(Call.lead))
        .where(Call.id == call_id)
    )
    call = result.scalar_one_or_none()

    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    call_data = CallResponse.model_validate(call)
    if call.lead:
        call_data.lead_name = call.lead.name

    return call_data


@router.get("/{call_id}/recording")
async def get_call_recording(
    call_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get signed URL for call recording."""
    result = await db.execute(select(Call).where(Call.id == call_id))
    call = result.scalar_one_or_none()

    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    if not call.recording_url:
        raise HTTPException(status_code=404, detail="No recording available")

    # TODO: Generate signed URL from S3/MinIO
    # For now, return the raw URL
    return {
        "url": call.recording_url,
        "expires_in": 3600  # 1 hour
    }


@router.get("/{call_id}/transcript", response_model=CallTranscript)
async def get_call_transcript(
    call_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get transcript for a call."""
    result = await db.execute(select(Call).where(Call.id == call_id))
    call = result.scalar_one_or_none()

    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    if not call.transcript:
        raise HTTPException(status_code=404, detail="No transcript available")

    return CallTranscript(
        messages=call.transcript.get("messages", []),
        summary=call.transcript.get("summary"),
        language_detected=call.transcript.get("language_detected")
    )


@router.post("/{call_id}/notes")
async def add_call_notes(
    call_id: UUID,
    notes: str,
    db: AsyncSession = Depends(get_db)
):
    """Add notes to a call (by human agent)."""
    result = await db.execute(select(Call).where(Call.id == call_id))
    call = result.scalar_one_or_none()

    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    # Add notes to collected_info
    if not call.collected_info:
        call.collected_info = {}

    call.collected_info["agent_notes"] = notes
    await db.commit()

    return {"status": "notes_added", "call_id": str(call_id)}
