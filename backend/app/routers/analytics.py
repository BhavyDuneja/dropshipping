from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, extract
from datetime import datetime, timedelta
from typing import Optional

from app.models.database import get_db
from app.models.call import Call, CallStatus, CallOutcome
from app.models.lead import Lead, LeadStatus
from app.models.campaign import Campaign

router = APIRouter()


@router.get("/overview")
async def get_overview(
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard overview metrics."""
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())

    # Calls today
    calls_today = (await db.execute(
        select(func.count()).select_from(Call).where(
            Call.created_at >= today_start
        )
    )).scalar() or 0

    # Interested leads today
    interested_today = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(
                Call.created_at >= today_start,
                Call.outcome == CallOutcome.INTERESTED
            )
        )
    )).scalar() or 0

    # Meetings scheduled today
    meetings_today = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(
                Call.created_at >= today_start,
                Call.outcome == CallOutcome.SCHEDULED
            )
        )
    )).scalar() or 0

    # Active campaigns
    active_campaigns = (await db.execute(
        select(func.count()).select_from(Campaign).where(
            Campaign.status == "active"
        )
    )).scalar() or 0

    # Total leads
    total_leads = (await db.execute(
        select(func.count()).select_from(Lead)
    )).scalar() or 0

    # Avg call duration today
    avg_duration = (await db.execute(
        select(func.avg(Call.duration_seconds)).where(
            and_(
                Call.created_at >= today_start,
                Call.duration_seconds.isnot(None)
            )
        )
    )).scalar() or 0

    return {
        "calls_today": calls_today,
        "interested_today": interested_today,
        "meetings_today": meetings_today,
        "active_campaigns": active_campaigns,
        "total_leads": total_leads,
        "avg_call_duration": round(avg_duration, 1),
        "conversion_rate": round((interested_today / calls_today * 100) if calls_today > 0 else 0, 1)
    }


@router.get("/calls")
async def get_call_volume(
    period: str = Query("daily", enum=["daily", "weekly", "monthly"]),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    campaign_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get call volume analytics."""
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        if period == "daily":
            start_date = end_date - timedelta(days=30)
        elif period == "weekly":
            start_date = end_date - timedelta(weeks=12)
        else:
            start_date = end_date - timedelta(days=365)

    query = select(Call).where(
        and_(
            Call.created_at >= start_date,
            Call.created_at <= end_date
        )
    )

    if campaign_id:
        query = query.where(Call.campaign_id == campaign_id)

    result = await db.execute(query)
    calls = result.scalars().all()

    # Group by date
    data = {}
    for call in calls:
        if period == "daily":
            key = call.created_at.strftime("%Y-%m-%d")
        elif period == "weekly":
            key = call.created_at.strftime("%Y-W%W")
        else:
            key = call.created_at.strftime("%Y-%m")

        if key not in data:
            data[key] = {
                "total": 0,
                "answered": 0,
                "interested": 0,
                "not_interested": 0,
                "no_answer": 0
            }

        data[key]["total"] += 1
        if call.status == CallStatus.ANSWERED or call.status == CallStatus.COMPLETED:
            data[key]["answered"] += 1
        if call.outcome == CallOutcome.INTERESTED:
            data[key]["interested"] += 1
        elif call.outcome == CallOutcome.NOT_INTERESTED:
            data[key]["not_interested"] += 1
        elif call.outcome == CallOutcome.NO_ANSWER:
            data[key]["no_answer"] += 1

    # Convert to list sorted by date
    result_list = [
        {"date": k, **v}
        for k, v in sorted(data.items())
    ]

    return {
        "period": period,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "data": result_list
    }


@router.get("/conversions")
async def get_conversion_funnel(
    campaign_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get conversion funnel data."""
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)

    base_query = and_(
        Call.created_at >= start_date,
        Call.created_at <= end_date
    )

    if campaign_id:
        base_query = and_(base_query, Call.campaign_id == campaign_id)

    # Total calls
    total_calls = (await db.execute(
        select(func.count()).select_from(Call).where(base_query)
    )).scalar() or 0

    # Answered calls
    answered_calls = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(base_query, Call.status.in_([CallStatus.ANSWERED, CallStatus.COMPLETED, CallStatus.TRANSFERRED]))
        )
    )).scalar() or 0

    # Interested
    interested = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(base_query, Call.outcome == CallOutcome.INTERESTED)
        )
    )).scalar() or 0

    # Scheduled meetings
    scheduled = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(base_query, Call.outcome == CallOutcome.SCHEDULED)
        )
    )).scalar() or 0

    # Transferred to human
    transferred = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(base_query, Call.status == CallStatus.TRANSFERRED)
        )
    )).scalar() or 0

    return {
        "funnel": [
            {"stage": "Total Calls", "count": total_calls, "percentage": 100},
            {"stage": "Answered", "count": answered_calls, "percentage": round((answered_calls / total_calls * 100) if total_calls > 0 else 0, 1)},
            {"stage": "Interested", "count": interested, "percentage": round((interested / total_calls * 100) if total_calls > 0 else 0, 1)},
            {"stage": "Transferred", "count": transferred, "percentage": round((transferred / total_calls * 100) if total_calls > 0 else 0, 1)},
            {"stage": "Scheduled", "count": scheduled, "percentage": round((scheduled / total_calls * 100) if total_calls > 0 else 0, 1)}
        ],
        "period": {
            "start": start_date.isoformat(),
            "end": end_date.isoformat()
        }
    }


@router.get("/peak-hours")
async def get_peak_hours(
    campaign_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get peak hours analysis - answer rate by hour of day."""
    # Get calls from last 30 days
    start_date = datetime.utcnow() - timedelta(days=30)

    query = select(Call).where(Call.created_at >= start_date)

    if campaign_id:
        query = query.where(Call.campaign_id == campaign_id)

    result = await db.execute(query)
    calls = result.scalars().all()

    # Group by hour
    hourly_data = {hour: {"total": 0, "answered": 0} for hour in range(24)}

    for call in calls:
        hour = call.created_at.hour
        hourly_data[hour]["total"] += 1
        if call.status in [CallStatus.ANSWERED, CallStatus.COMPLETED, CallStatus.TRANSFERRED]:
            hourly_data[hour]["answered"] += 1

    # Calculate answer rate
    result_data = []
    for hour, data in hourly_data.items():
        answer_rate = (data["answered"] / data["total"] * 100) if data["total"] > 0 else 0
        result_data.append({
            "hour": hour,
            "total_calls": data["total"],
            "answered_calls": data["answered"],
            "answer_rate": round(answer_rate, 1)
        })

    return {"hourly_data": result_data}


@router.get("/agents")
async def get_agent_performance(
    db: AsyncSession = Depends(get_db)
):
    """Get AI vs Human agent performance comparison."""
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())

    # AI handled calls (not transferred)
    ai_calls = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(
                Call.created_at >= today_start,
                Call.status != CallStatus.TRANSFERRED
            )
        )
    )).scalar() or 0

    # AI interested rate
    ai_interested = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(
                Call.created_at >= today_start,
                Call.status != CallStatus.TRANSFERRED,
                Call.outcome == CallOutcome.INTERESTED
            )
        )
    )).scalar() or 0

    # Human handled calls (transferred)
    human_calls = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(
                Call.created_at >= today_start,
                Call.status == CallStatus.TRANSFERRED
            )
        )
    )).scalar() or 0

    # Human scheduled meetings
    human_scheduled = (await db.execute(
        select(func.count()).select_from(Call).where(
            and_(
                Call.created_at >= today_start,
                Call.status == CallStatus.TRANSFERRED,
                Call.outcome == CallOutcome.SCHEDULED
            )
        )
    )).scalar() or 0

    return {
        "ai": {
            "calls_handled": ai_calls,
            "interested": ai_interested,
            "conversion_rate": round((ai_interested / ai_calls * 100) if ai_calls > 0 else 0, 1)
        },
        "human": {
            "calls_handled": human_calls,
            "meetings_scheduled": human_scheduled,
            "conversion_rate": round((human_scheduled / human_calls * 100) if human_calls > 0 else 0, 1)
        },
        "date": today.isoformat()
    }
