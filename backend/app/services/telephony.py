import plivo
from typing import Optional
from uuid import UUID
import uuid

from app.config import settings
from app.models.database import async_session
from app.models.call import Call, CallStatus, CallDirection
from app.models.lead import Lead


class TelephonyService:
    """Service for managing outbound calls via Plivo."""

    def __init__(self):
        self.client = plivo.RestClient(
            auth_id=settings.PLIVO_AUTH_ID,
            auth_token=settings.PLIVO_AUTH_TOKEN
        )

    async def make_call(
        self,
        to_number: str,
        lead_id: Optional[UUID] = None,
        campaign_id: Optional[UUID] = None,
        from_number: Optional[str] = None
    ) -> dict:
        """
        Initiate an outbound call.

        Returns:
            dict with call_uuid and status
        """
        if not from_number:
            from_number = settings.PLIVO_PHONE_NUMBER

        # Ensure number has country code
        if not to_number.startswith("+"):
            to_number = f"+91{to_number}"  # Default to India

        try:
            # Make the call via Plivo
            response = self.client.calls.create(
                from_=from_number,
                to_=to_number,
                answer_url=f"{settings.PLIVO_WEBHOOK_URL}/plivo/answer",
                answer_method="POST",
                hangup_url=f"{settings.PLIVO_WEBHOOK_URL}/plivo/hangup",
                hangup_method="POST",
                fallback_url=f"{settings.PLIVO_WEBHOOK_URL}/plivo/fallback",
                fallback_method="POST",
                record=True,
                record_callback_url=f"{settings.PLIVO_WEBHOOK_URL}/plivo/recording",
                record_callback_method="POST",
                time_limit=settings.MAX_CALL_DURATION_SECONDS,
                ring_timeout=30
            )

            call_uuid = response.request_uuid

            # Create call record in database
            async with async_session() as db:
                call = Call(
                    id=uuid.uuid4(),
                    lead_id=lead_id,
                    campaign_id=campaign_id,
                    phone_number=to_number,
                    direction=CallDirection.OUTBOUND,
                    status=CallStatus.INITIATED,
                    plivo_call_id=call_uuid
                )
                db.add(call)
                await db.commit()

            return {
                "success": True,
                "call_uuid": call_uuid,
                "call_id": str(call.id),
                "status": "initiated"
            }

        except plivo.exceptions.PlivoRestError as e:
            print(f"Plivo error: {e}")
            return {
                "success": False,
                "error": str(e),
                "status": "failed"
            }

    async def end_call(self, call_uuid: str) -> bool:
        """End an active call."""
        try:
            self.client.calls.delete(call_uuid)
            return True
        except Exception as e:
            print(f"Error ending call {call_uuid}: {e}")
            return False

    async def transfer_call(
        self,
        call_uuid: str,
        to_number: str
    ) -> bool:
        """Transfer call to another number (human agent)."""
        try:
            # Use Plivo's call transfer
            self.client.calls.update(
                call_uuid,
                legs="aleg",
                aleg_url=f"{settings.PLIVO_WEBHOOK_URL}/plivo/transfer?to={to_number}"
            )
            return True
        except Exception as e:
            print(f"Error transferring call {call_uuid}: {e}")
            return False

    async def get_call_status(self, call_uuid: str) -> dict:
        """Get current status of a call."""
        try:
            call = self.client.calls.get(call_uuid)
            return {
                "call_uuid": call_uuid,
                "status": call.call_status,
                "duration": call.bill_duration,
                "direction": call.call_direction
            }
        except Exception as e:
            print(f"Error getting call status {call_uuid}: {e}")
            return {"error": str(e)}

    def get_available_numbers(self) -> list:
        """Get list of available phone numbers from Plivo account."""
        try:
            numbers = self.client.numbers.list()
            return [
                {
                    "number": n.number,
                    "country": n.country,
                    "type": n.type
                }
                for n in numbers
            ]
        except Exception as e:
            print(f"Error getting numbers: {e}")
            return []


# Singleton instance
telephony_service = TelephonyService()
