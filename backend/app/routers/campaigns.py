from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from uuid import UUID

from app.models.database import get_db
from app.models.campaign import Campaign, CampaignStatus
from app.models.lead import Lead
from app.schemas.campaign import (
    CampaignCreate, CampaignUpdate, CampaignResponse,
    CampaignListResponse, CampaignStats
)

router = APIRouter()


@router.get("", response_model=CampaignListResponse)
async def list_campaigns(
    status: Optional[CampaignStatus] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all campaigns."""
    query = select(Campaign)

    if status:
        query = query.where(Campaign.status == status)

    query = query.order_by(Campaign.created_at.desc())

    result = await db.execute(query)
    campaigns = result.scalars().all()

    return CampaignListResponse(
        items=[CampaignResponse.model_validate(c) for c in campaigns],
        total=len(campaigns)
    )


@router.post("", response_model=CampaignResponse)
async def create_campaign(
    campaign_data: CampaignCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new campaign."""
    campaign = Campaign(
        **campaign_data.model_dump(exclude_none=True)
    )
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)

    return CampaignResponse.model_validate(campaign)


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific campaign."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    return CampaignResponse.model_validate(campaign)


@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: UUID,
    campaign_data: CampaignUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a campaign."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    update_data = campaign_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(campaign, key, value)

    await db.commit()
    await db.refresh(campaign)

    return CampaignResponse.model_validate(campaign)


@router.delete("/{campaign_id}")
async def delete_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a campaign."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Unassign leads from this campaign
    leads_result = await db.execute(
        select(Lead).where(Lead.campaign_id == campaign_id)
    )
    for lead in leads_result.scalars():
        lead.campaign_id = None

    await db.delete(campaign)
    await db.commit()

    return {"status": "deleted", "id": str(campaign_id)}


@router.post("/{campaign_id}/start")
async def start_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Start a campaign (change status to active)."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if campaign.status == CampaignStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Campaign is already active")

    # Check if campaign has leads
    lead_count = await db.execute(
        select(func.count()).select_from(Lead).where(Lead.campaign_id == campaign_id)
    )
    if lead_count.scalar() == 0:
        raise HTTPException(status_code=400, detail="Campaign has no leads")

    campaign.status = CampaignStatus.ACTIVE
    await db.commit()

    return {"status": "started", "campaign_id": str(campaign_id)}


@router.post("/{campaign_id}/pause")
async def pause_campaign(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Pause a campaign."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    campaign.status = CampaignStatus.PAUSED
    await db.commit()

    return {"status": "paused", "campaign_id": str(campaign_id)}


@router.get("/{campaign_id}/stats", response_model=CampaignStats)
async def get_campaign_stats(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get detailed statistics for a campaign."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Calculate stats
    from app.models.lead import LeadStatus

    total_leads = (await db.execute(
        select(func.count()).select_from(Lead).where(Lead.campaign_id == campaign_id)
    )).scalar() or 0

    leads_called = (await db.execute(
        select(func.count()).select_from(Lead).where(
            Lead.campaign_id == campaign_id,
            Lead.status != LeadStatus.NEW
        )
    )).scalar() or 0

    leads_interested = (await db.execute(
        select(func.count()).select_from(Lead).where(
            Lead.campaign_id == campaign_id,
            Lead.status == LeadStatus.INTERESTED
        )
    )).scalar() or 0

    leads_not_interested = (await db.execute(
        select(func.count()).select_from(Lead).where(
            Lead.campaign_id == campaign_id,
            Lead.status == LeadStatus.NOT_INTERESTED
        )
    )).scalar() or 0

    meetings_scheduled = (await db.execute(
        select(func.count()).select_from(Lead).where(
            Lead.campaign_id == campaign_id,
            Lead.status == LeadStatus.SCHEDULED
        )
    )).scalar() or 0

    conversion_rate = (leads_interested / leads_called * 100) if leads_called > 0 else 0

    return CampaignStats(
        campaign_id=campaign_id,
        total_leads=total_leads,
        leads_called=leads_called,
        leads_interested=leads_interested,
        leads_not_interested=leads_not_interested,
        meetings_scheduled=meetings_scheduled,
        conversion_rate=round(conversion_rate, 2),
        avg_call_duration=0  # TODO: Calculate from calls table
    )


@router.post("/{campaign_id}/leads")
async def assign_leads_to_campaign(
    campaign_id: UUID,
    lead_ids: list[UUID],
    db: AsyncSession = Depends(get_db)
):
    """Assign leads to a campaign."""
    # Verify campaign exists
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    assigned = 0
    for lead_id in lead_ids:
        result = await db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if lead:
            lead.campaign_id = campaign_id
            assigned += 1

    # Update campaign total leads
    campaign.total_leads = (await db.execute(
        select(func.count()).select_from(Lead).where(Lead.campaign_id == campaign_id)
    )).scalar() or 0

    await db.commit()

    return {"assigned": assigned, "campaign_id": str(campaign_id)}
