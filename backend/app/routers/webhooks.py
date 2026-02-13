from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import uuid

from app.models.database import async_session
from app.models.call import Call, CallStatus, CallOutcome
from app.models.lead import Lead, LeadStatus
from app.services.voice_ai import voice_ai_service
from app.config import settings

router = APIRouter()


@router.post("/plivo/answer")
async def plivo_answer_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):
    """
    Webhook called when outbound call is answered.
    Returns XML to start audio streaming.
    """
    form_data = await request.form()

    call_uuid = form_data.get("CallUUID")
    from_number = form_data.get("From")
    to_number = form_data.get("To")
    call_status = form_data.get("CallStatus")

    print(f"Call answered: {call_uuid}, from: {from_number}, to: {to_number}")

    # Update call record in database
    async with async_session() as db:
        result = await db.execute(
            select(Call).where(Call.plivo_call_id == call_uuid)
        )
        call = result.scalar_one_or_none()

        if call:
            call.status = CallStatus.ANSWERED
            call.answered_at = datetime.utcnow()
            await db.commit()

    # Return Plivo XML to start audio stream
    stream_url = f"{settings.PLIVO_WEBHOOK_URL}/plivo/stream"

    xml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Stream bidirectional="true" keepCallAlive="true"
            contentType="audio/x-l16;rate=8000"
            streamTimeout="86400">
        {stream_url}?call_uuid={call_uuid}
    </Stream>
</Response>"""

    return xml_response


@router.post("/plivo/hangup")
async def plivo_hangup_webhook(
    request: Request
):
    """Webhook called when call ends."""
    form_data = await request.form()

    call_uuid = form_data.get("CallUUID")
    duration = form_data.get("Duration", 0)
    hangup_cause = form_data.get("HangupCause")

    print(f"Call ended: {call_uuid}, duration: {duration}, cause: {hangup_cause}")

    async with async_session() as db:
        result = await db.execute(
            select(Call).where(Call.plivo_call_id == call_uuid)
        )
        call = result.scalar_one_or_none()

        if call:
            call.status = CallStatus.COMPLETED
            call.ended_at = datetime.utcnow()
            call.duration_seconds = int(duration)

            # Map hangup cause to outcome if not already set
            if not call.outcome:
                if hangup_cause == "NORMAL_CLEARING":
                    call.outcome = CallOutcome.INCOMPLETE
                elif hangup_cause in ["NO_ANSWER", "ORIGINATOR_CANCEL"]:
                    call.outcome = CallOutcome.NO_ANSWER
                elif hangup_cause == "USER_BUSY":
                    call.outcome = CallOutcome.NO_ANSWER

            await db.commit()

            # Update lead status
            if call.lead_id:
                lead_result = await db.execute(
                    select(Lead).where(Lead.id == call.lead_id)
                )
                lead = lead_result.scalar_one_or_none()
                if lead:
                    lead.last_called_at = datetime.utcnow()
                    lead.call_attempts = str(int(lead.call_attempts or 0) + 1)

                    # Update lead status based on call outcome
                    if call.outcome == CallOutcome.INTERESTED:
                        lead.status = LeadStatus.INTERESTED
                    elif call.outcome == CallOutcome.NOT_INTERESTED:
                        lead.status = LeadStatus.NOT_INTERESTED
                    elif call.outcome == CallOutcome.SCHEDULED:
                        lead.status = LeadStatus.SCHEDULED
                    elif call.outcome != CallOutcome.NO_ANSWER:
                        lead.status = LeadStatus.CALLED

                    await db.commit()

    # Cleanup voice AI session
    await voice_ai_service.end_session(call_uuid)

    return {"status": "ok"}


@router.websocket("/plivo/stream")
async def plivo_audio_stream(
    websocket,
    call_uuid: str = None
):
    """
    WebSocket endpoint for bidirectional audio streaming with Plivo.
    Receives audio from customer, processes with AI, sends response back.
    """
    from fastapi import WebSocket

    await websocket.accept()

    print(f"Audio stream connected for call: {call_uuid}")

    # Initialize voice AI session
    session = await voice_ai_service.create_session(call_uuid)

    try:
        while True:
            # Receive audio data from Plivo
            data = await websocket.receive_bytes()

            # Process audio through Voice AI pipeline
            # (STT -> LLM -> TTS)
            response_audio = await voice_ai_service.process_audio(
                session_id=call_uuid,
                audio_data=data
            )

            # Send AI response audio back to Plivo
            if response_audio:
                await websocket.send_bytes(response_audio)

    except Exception as e:
        print(f"Stream error for {call_uuid}: {e}")
    finally:
        await voice_ai_service.end_session(call_uuid)
        print(f"Audio stream closed for call: {call_uuid}")


@router.post("/plivo/recording")
async def plivo_recording_webhook(
    request: Request
):
    """Webhook called when call recording is ready."""
    form_data = await request.form()

    call_uuid = form_data.get("CallUUID")
    recording_url = form_data.get("RecordUrl")
    recording_duration = form_data.get("RecordingDuration")

    print(f"Recording ready for {call_uuid}: {recording_url}")

    async with async_session() as db:
        result = await db.execute(
            select(Call).where(Call.plivo_call_id == call_uuid)
        )
        call = result.scalar_one_or_none()

        if call:
            call.recording_url = recording_url
            await db.commit()

    return {"status": "ok"}


@router.post("/plivo/fallback")
async def plivo_fallback_webhook(
    request: Request
):
    """Fallback webhook if primary fails."""
    form_data = await request.form()
    print(f"Fallback webhook triggered: {dict(form_data)}")

    # Return simple hangup
    return """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Speak>Sorry, we are experiencing technical difficulties. Please try again later.</Speak>
    <Hangup/>
</Response>"""
