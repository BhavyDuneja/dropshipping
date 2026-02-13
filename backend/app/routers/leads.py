from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional
from uuid import UUID
import math

from app.models.database import get_db
from app.models.lead import Lead, LeadStatus
from app.schemas.lead import (
    LeadCreate, LeadUpdate, LeadResponse, LeadListResponse,
    LeadImportRequest, LeadImportResponse
)

router = APIRouter()


@router.get("", response_model=LeadListResponse)
async def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[LeadStatus] = None,
    campaign_id: Optional[UUID] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List leads with pagination and filters."""
    query = select(Lead)

    # Apply filters
    if status:
        query = query.where(Lead.status == status)
    if campaign_id:
        query = query.where(Lead.campaign_id == campaign_id)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Lead.name.ilike(search_term),
                Lead.phone.ilike(search_term),
                Lead.email.ilike(search_term)
            )
        )

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Apply pagination
    query = query.order_by(Lead.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    leads = result.scalars().all()

    return LeadListResponse(
        items=[LeadResponse.model_validate(lead) for lead in leads],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1
    )


@router.post("", response_model=LeadResponse)
async def create_lead(
    lead_data: LeadCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new lead."""
    # Check for duplicate phone
    existing = await db.execute(
        select(Lead).where(Lead.phone == lead_data.phone)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="Lead with this phone number already exists"
        )

    lead = Lead(**lead_data.model_dump())
    db.add(lead)
    await db.commit()
    await db.refresh(lead)

    return LeadResponse.model_validate(lead)


@router.post("/import", response_model=LeadImportResponse)
async def import_leads(
    import_data: LeadImportRequest,
    db: AsyncSession = Depends(get_db)
):
    """Bulk import leads from CSV data."""
    imported = 0
    duplicates = 0
    errors = 0
    error_details = []

    for i, lead_data in enumerate(import_data.leads):
        try:
            # Check for duplicate
            existing = await db.execute(
                select(Lead).where(Lead.phone == lead_data.phone)
            )
            if existing.scalar_one_or_none():
                duplicates += 1
                continue

            lead = Lead(
                **lead_data.model_dump(),
                campaign_id=import_data.campaign_id
            )
            db.add(lead)
            imported += 1

        except Exception as e:
            errors += 1
            error_details.append({
                "row": i + 1,
                "phone": lead_data.phone,
                "error": str(e)
            })

    await db.commit()

    return LeadImportResponse(
        total=len(import_data.leads),
        imported=imported,
        duplicates=duplicates,
        errors=errors,
        error_details=error_details
    )


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific lead by ID."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    return LeadResponse.model_validate(lead)


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: UUID,
    lead_data: LeadUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a lead."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # Update only provided fields
    update_data = lead_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(lead, key, value)

    await db.commit()
    await db.refresh(lead)

    return LeadResponse.model_validate(lead)


@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a lead."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    await db.delete(lead)
    await db.commit()

    return {"status": "deleted", "id": str(lead_id)}


@router.post("/bulk/assign")
async def bulk_assign_campaign(
    lead_ids: list[UUID],
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Assign multiple leads to a campaign."""
    updated = 0
    for lead_id in lead_ids:
        result = await db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if lead:
            lead.campaign_id = campaign_id
            updated += 1

    await db.commit()

    return {"updated": updated, "campaign_id": str(campaign_id)}


@router.post("/bulk/delete")
async def bulk_delete_leads(
    lead_ids: list[UUID],
    db: AsyncSession = Depends(get_db)
):
    """Delete multiple leads."""
    deleted = 0
    for lead_id in lead_ids:
        result = await db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if lead:
            await db.delete(lead)
            deleted += 1

    await db.commit()

    return {"deleted": deleted}
