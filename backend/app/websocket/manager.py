from fastapi import WebSocket
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
import asyncio


class TransferManager:
    """Manages WebSocket connections and call transfers to human agents."""

    def __init__(self):
        # Agent WebSocket connections
        self.active_connections: Dict[str, WebSocket] = {}

        # Pending transfers awaiting agent acceptance
        # {transfer_id: {call_id, customer_name, ...}}
        self.pending_transfers: Dict[str, dict] = {}

        # Transfer timeout (seconds)
        self.transfer_timeout = 30

    async def connect(self, agent_id: str, websocket: WebSocket):
        """Connect an agent's WebSocket."""
        await websocket.accept()
        self.active_connections[agent_id] = websocket
        print(f"Agent {agent_id} connected")

    def disconnect(self, agent_id: str):
        """Disconnect an agent's WebSocket."""
        if agent_id in self.active_connections:
            del self.active_connections[agent_id]
            print(f"Agent {agent_id} disconnected")

    async def send_to_agent(self, agent_id: str, message: dict):
        """Send message to specific agent."""
        if agent_id in self.active_connections:
            websocket = self.active_connections[agent_id]
            await websocket.send_text(json.dumps(message))

    async def broadcast_to_all_agents(self, message: dict):
        """Broadcast message to all connected agents."""
        for agent_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                print(f"Failed to send to agent {agent_id}: {e}")

    async def broadcast_agent_status(self, agent_id: str, status: str):
        """Broadcast agent status change."""
        await self.broadcast_to_all_agents({
            "type": "agent_status",
            "agent_id": agent_id,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        })

    async def create_transfer(
        self,
        call_id: str,
        customer_name: str,
        customer_phone: str,
        interest_level: str,
        conversation_summary: str,
        collected_info: dict,
        transcript: list
    ) -> str:
        """Create a new transfer request and notify agents."""
        import uuid

        transfer_id = str(uuid.uuid4())

        self.pending_transfers[transfer_id] = {
            "transfer_id": transfer_id,
            "call_id": call_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "interest_level": interest_level,
            "conversation_summary": conversation_summary,
            "collected_info": collected_info,
            "transcript": transcript,
            "status": "pending",
            "created_at": datetime.utcnow().isoformat()
        }

        # Notify all online agents
        await self.broadcast_to_all_agents({
            "type": "transfer_incoming",
            "transfer": self.pending_transfers[transfer_id]
        })

        # Start timeout timer
        asyncio.create_task(self._transfer_timeout(transfer_id))

        return transfer_id

    async def _transfer_timeout(self, transfer_id: str):
        """Handle transfer timeout."""
        await asyncio.sleep(self.transfer_timeout)

        if transfer_id in self.pending_transfers:
            transfer = self.pending_transfers[transfer_id]
            if transfer["status"] == "pending":
                transfer["status"] = "timeout"

                # Notify agents
                await self.broadcast_to_all_agents({
                    "type": "transfer_timeout",
                    "transfer_id": transfer_id
                })

                # Remove from pending
                del self.pending_transfers[transfer_id]

    def get_transfer(self, transfer_id: str) -> Optional[dict]:
        """Get transfer by ID."""
        return self.pending_transfers.get(transfer_id)

    def get_pending_transfers(self) -> List[dict]:
        """Get all pending transfers."""
        return [
            t for t in self.pending_transfers.values()
            if t["status"] == "pending"
        ]

    async def accept_transfer(self, transfer_id: str, agent_id: str = None):
        """Mark transfer as accepted."""
        if transfer_id in self.pending_transfers:
            self.pending_transfers[transfer_id]["status"] = "accepted"
            self.pending_transfers[transfer_id]["accepted_by"] = agent_id
            self.pending_transfers[transfer_id]["accepted_at"] = datetime.utcnow().isoformat()

            # Notify other agents
            await self.broadcast_to_all_agents({
                "type": "transfer_accepted",
                "transfer_id": transfer_id,
                "accepted_by": agent_id
            })

    async def reject_transfer(self, transfer_id: str, reason: str = None):
        """Mark transfer as rejected (goes back to AI or next agent)."""
        if transfer_id in self.pending_transfers:
            self.pending_transfers[transfer_id]["status"] = "rejected"
            self.pending_transfers[transfer_id]["reject_reason"] = reason

            # Notify agents
            await self.broadcast_to_all_agents({
                "type": "transfer_rejected",
                "transfer_id": transfer_id,
                "reason": reason
            })

    def get_online_agent_count(self) -> int:
        """Get count of connected agents."""
        return len(self.active_connections)


# Global transfer manager instance
transfer_manager = TransferManager()
