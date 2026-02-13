from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from datetime import datetime
import json

from app.models.database import get_db
from app.models.agent import Agent, AgentStatus
from app.schemas.agent import (
    AgentResponse, AgentStatusUpdate, AgentListResponse,
    TransferResponse
)
from app.websocket.manager import transfer_manager

router = APIRouter()


@router.get("/me", response_model=AgentResponse)
async def get_current_agent(
    # TODO: Add auth dependency
    db: AsyncSession = Depends(get_db)
):
    """Get current logged in agent."""
    # For now, return first agent (TODO: implement auth)
    result = await db.execute(select(Agent).limit(1))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    return AgentResponse.model_validate(agent)


@router.get("", response_model=AgentListResponse)
async def list_agents(
    db: AsyncSession = Depends(get_db)
):
    """List all agents."""
    result = await db.execute(select(Agent).order_by(Agent.name))
    agents = result.scalars().all()

    return AgentListResponse(
        items=[AgentResponse.model_validate(a) for a in agents],
        total=len(agents)
    )


@router.post("/status")
async def update_agent_status(
    status_update: AgentStatusUpdate,
    # TODO: Get agent from auth
    db: AsyncSession = Depends(get_db)
):
    """Update agent's online status."""
    # For now, update first agent (TODO: implement auth)
    result = await db.execute(select(Agent).limit(1))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    agent.status = status_update.status
    agent.last_active_at = datetime.utcnow()

    await db.commit()

    # Notify other systems of status change
    await transfer_manager.broadcast_agent_status(
        str(agent.id),
        status_update.status.value
    )

    return {"status": "updated", "new_status": status_update.status.value}


@router.get("/transfers")
async def get_pending_transfers(
    # TODO: Get agent from auth
):
    """Get pending transfers for current agent."""
    # Get from transfer manager
    transfers = transfer_manager.get_pending_transfers()
    return {"transfers": transfers}


@router.post("/transfers/{transfer_id}/accept")
async def accept_transfer(
    transfer_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Accept a transfer."""
    transfer = transfer_manager.get_transfer(str(transfer_id))

    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found or expired")

    # Mark transfer as accepted
    await transfer_manager.accept_transfer(str(transfer_id))

    # Update agent status to busy
    result = await db.execute(select(Agent).limit(1))
    agent = result.scalar_one_or_none()
    if agent:
        agent.status = AgentStatus.BUSY
        agent.current_call_id = transfer.get("call_id")
        await db.commit()

    return {
        "status": "accepted",
        "transfer_id": str(transfer_id),
        "call_id": transfer.get("call_id"),
        "webrtc_token": transfer.get("webrtc_token")  # For browser calling
    }


@router.post("/transfers/{transfer_id}/reject")
async def reject_transfer(
    transfer_id: UUID,
    reason: str = None
):
    """Reject a transfer."""
    transfer = transfer_manager.get_transfer(str(transfer_id))

    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found or expired")

    await transfer_manager.reject_transfer(str(transfer_id), reason)

    return {
        "status": "rejected",
        "transfer_id": str(transfer_id)
    }


@router.get("/online")
async def get_online_agents(
    db: AsyncSession = Depends(get_db)
):
    """Get list of online agents."""
    result = await db.execute(
        select(Agent).where(Agent.status == AgentStatus.ONLINE)
    )
    agents = result.scalars().all()

    return {
        "online_agents": [
            {"id": str(a.id), "name": a.name}
            for a in agents
        ],
        "count": len(agents)
    }


# WebSocket for real-time agent console
@router.websocket("/ws/{agent_id}")
async def agent_websocket(
    websocket: WebSocket,
    agent_id: str
):
    """WebSocket connection for agent console real-time updates."""
    await transfer_manager.connect(agent_id, websocket)

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types
            if message.get("type") == "status_update":
                await transfer_manager.broadcast_agent_status(
                    agent_id,
                    message.get("status")
                )
            elif message.get("type") == "typing":
                # Forward typing indicator to customer (if needed)
                pass

    except WebSocketDisconnect:
        transfer_manager.disconnect(agent_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        transfer_manager.disconnect(agent_id)
