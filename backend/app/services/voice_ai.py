import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
import numpy as np
import io

from app.config import settings
from app.websocket.manager import transfer_manager


class VoiceAISession:
    """Represents an active voice AI session for a call."""

    def __init__(self, call_uuid: str, campaign_prompt: str = None):
        self.call_uuid = call_uuid
        self.campaign_prompt = campaign_prompt or self._default_prompt()

        # Audio buffers
        self.input_buffer = bytearray()
        self.output_buffer = bytearray()

        # Conversation state
        self.transcript = []
        self.collected_info = {}
        self.turn_count = 0
        self.is_customer_speaking = False
        self.silence_duration = 0

        # Session state
        self.is_active = True
        self.started_at = datetime.utcnow()

    def _default_prompt(self) -> str:
        return """You are Ridhima, a friendly and professional AI assistant calling on behalf of a real estate company.

Your goal is to:
1. Confirm you're speaking with the right person
2. Briefly introduce yourself and the purpose of the call
3. Gauge their interest in premium properties
4. If interested, collect: budget range, property type preference (apartment/villa/plot), preferred location, and timeline
5. If highly interested, offer to transfer to a human agent for detailed discussion

Guidelines:
- Speak naturally in Hindi or English based on customer preference
- Be warm and conversational, not robotic or pushy
- Keep responses brief (1-2 sentences)
- If customer is not interested, thank them politely and end the call
- If customer asks complex questions, offer to transfer to a human expert

Current conversation:"""

    def add_to_transcript(self, speaker: str, text: str):
        """Add message to transcript."""
        self.transcript.append({
            "speaker": speaker,
            "text": text,
            "timestamp": (datetime.utcnow() - self.started_at).total_seconds()
        })


class VoiceAIService:
    """
    Main Voice AI service that orchestrates STT, LLM, and TTS.

    In production, this would integrate with:
    - Faster-Whisper for STT (Hindi + English)
    - Llama/GPT for conversation
    - AI4Bharat TTS for speech synthesis
    """

    def __init__(self):
        self.sessions: Dict[str, VoiceAISession] = {}

        # These would be initialized with actual models in production
        self.stt_model = None  # Faster-Whisper
        self.llm_model = None  # Llama/GPT
        self.tts_model = None  # AI4Bharat

        # VAD (Voice Activity Detection) settings
        self.silence_threshold = 0.01
        self.silence_duration_threshold = 0.8  # seconds

    async def create_session(
        self,
        call_uuid: str,
        campaign_prompt: str = None
    ) -> VoiceAISession:
        """Create a new voice AI session for a call."""
        session = VoiceAISession(call_uuid, campaign_prompt)
        self.sessions[call_uuid] = session

        # Generate initial greeting
        greeting = await self._generate_greeting(session)
        session.add_to_transcript("ai", greeting)

        return session

    async def _generate_greeting(self, session: VoiceAISession) -> str:
        """Generate initial greeting."""
        # In production, this would use the LLM
        return "Hello, am I speaking with the property owner? This is Ridhima calling from Green BackMedia regarding premium property opportunities."

    async def process_audio(
        self,
        session_id: str,
        audio_data: bytes
    ) -> Optional[bytes]:
        """
        Process incoming audio and generate response.

        This is the main audio processing pipeline:
        1. Receive audio chunk
        2. Detect voice activity
        3. When speech ends, transcribe with STT
        4. Generate response with LLM
        5. Synthesize speech with TTS
        6. Return audio response
        """
        session = self.sessions.get(session_id)
        if not session or not session.is_active:
            return None

        # Add audio to buffer
        session.input_buffer.extend(audio_data)

        # Voice Activity Detection
        is_speech = self._detect_voice_activity(audio_data)

        if is_speech:
            session.is_customer_speaking = True
            session.silence_duration = 0
        else:
            if session.is_customer_speaking:
                session.silence_duration += len(audio_data) / 8000  # 8kHz audio

                # If silence exceeds threshold, process the speech
                if session.silence_duration >= self.silence_duration_threshold:
                    session.is_customer_speaking = False

                    # Process the buffered audio
                    response_audio = await self._process_speech_turn(session)
                    session.input_buffer.clear()

                    return response_audio

        return None

    def _detect_voice_activity(self, audio_data: bytes) -> bool:
        """Simple VAD using energy threshold."""
        # Convert bytes to numpy array
        audio_array = np.frombuffer(audio_data, dtype=np.int16)

        # Calculate RMS energy
        rms = np.sqrt(np.mean(audio_array.astype(np.float32) ** 2))
        normalized_rms = rms / 32768.0  # Normalize for 16-bit audio

        return normalized_rms > self.silence_threshold

    async def _process_speech_turn(
        self,
        session: VoiceAISession
    ) -> Optional[bytes]:
        """
        Process a complete speech turn.

        1. Transcribe customer speech
        2. Generate AI response
        3. Check for transfer conditions
        4. Synthesize and return audio
        """
        # 1. Speech-to-Text
        customer_text = await self._transcribe(bytes(session.input_buffer))

        if not customer_text or len(customer_text.strip()) < 2:
            return None

        session.add_to_transcript("customer", customer_text)
        session.turn_count += 1

        # 2. Check for transfer triggers
        transfer_triggered = self._check_transfer_triggers(session, customer_text)

        if transfer_triggered:
            # Initiate warm transfer
            await self._initiate_transfer(session)
            transfer_message = "I understand you'd like more details. Let me connect you with one of our property experts who can assist you better. Please hold for a moment."
            return await self._synthesize(transfer_message)

        # 3. Generate response
        ai_response = await self._generate_response(session, customer_text)
        session.add_to_transcript("ai", ai_response)

        # 4. Extract information from conversation
        self._extract_info(session, customer_text)

        # 5. Synthesize speech
        return await self._synthesize(ai_response)

    async def _transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe audio to text using Faster-Whisper.

        In production:
        - Use faster-whisper with large-v3 model
        - Enable Hindi + English transcription
        """
        # Placeholder - in production use Faster-Whisper
        # from faster_whisper import WhisperModel
        # model = WhisperModel("large-v3", device="cuda")
        # segments, info = model.transcribe(audio_data, language=["hi", "en"])
        # return " ".join([s.text for s in segments])

        return "Sample transcribed text"  # Placeholder

    async def _generate_response(
        self,
        session: VoiceAISession,
        customer_text: str
    ) -> str:
        """
        Generate AI response using LLM.

        In production:
        - Use Llama 3.3 70B or similar
        - Include conversation history for context
        """
        # Build conversation context
        context = session.campaign_prompt + "\n\n"
        for msg in session.transcript[-6:]:  # Last 6 messages for context
            speaker = "Customer" if msg["speaker"] == "customer" else "Ridhima"
            context += f"{speaker}: {msg['text']}\n"

        context += f"Customer: {customer_text}\nRidhima:"

        # Placeholder - in production use actual LLM
        # response = await llm.generate(context, max_tokens=100)

        # Simple rule-based responses for demo
        lower_text = customer_text.lower()

        if any(word in lower_text for word in ["busy", "not interested", "no", "don't call"]):
            return "I understand. Thank you for your time. Have a great day!"

        if any(word in lower_text for word in ["interested", "tell me more", "yes", "haan"]):
            if not session.collected_info.get("budget"):
                return "That's wonderful! May I know what budget range you're considering for your property investment?"
            elif not session.collected_info.get("property_type"):
                return "And are you looking for an apartment, villa, or a plot?"
            else:
                return "Great! Would you like me to connect you with our property expert who can share specific options matching your requirements?"

        if any(word in lower_text for word in ["budget", "price", "cost", "kitna"]):
            return "We have options starting from 50 lakhs going up to several crores. What range works best for you?"

        return "I see. Could you tell me more about what kind of property you're looking for?"

    async def _synthesize(self, text: str) -> bytes:
        """
        Synthesize text to speech using AI4Bharat TTS.

        In production:
        - Use AI4Bharat Indic-Parler-TTS
        - Female Hindi voice
        """
        # Placeholder - in production use actual TTS
        # from indic_tts import synthesize
        # audio = synthesize(text, voice="female_hindi", speed=1.0)

        # Return empty audio for now
        return b""

    def _check_transfer_triggers(
        self,
        session: VoiceAISession,
        customer_text: str
    ) -> bool:
        """Check if call should be transferred to human."""
        lower_text = customer_text.lower()

        # Transfer triggers
        transfer_keywords = [
            "speak to someone",
            "talk to human",
            "real person",
            "agent",
            "expert",
            "connect me",
            "kisi se baat",
            "ready to buy",
            "site visit",
            "schedule meeting"
        ]

        for keyword in transfer_keywords:
            if keyword in lower_text:
                return True

        # Transfer if customer seems highly interested after qualification
        if (session.collected_info.get("budget") and
            session.collected_info.get("property_type") and
            session.turn_count >= 4):
            # Customer has provided info and conversation is progressing
            if any(word in lower_text for word in ["yes", "sure", "okay", "haan", "theek"]):
                return True

        return False

    async def _initiate_transfer(self, session: VoiceAISession):
        """Initiate warm transfer to human agent."""
        # Create transfer request
        await transfer_manager.create_transfer(
            call_id=session.call_uuid,
            customer_name=session.collected_info.get("name", "Unknown"),
            customer_phone=session.collected_info.get("phone", "Unknown"),
            interest_level="high",
            conversation_summary=self._summarize_conversation(session),
            collected_info=session.collected_info,
            transcript=session.transcript
        )

    def _summarize_conversation(self, session: VoiceAISession) -> str:
        """Generate brief summary of conversation."""
        info = session.collected_info
        summary_parts = []

        if info.get("budget"):
            summary_parts.append(f"Budget: {info['budget']}")
        if info.get("property_type"):
            summary_parts.append(f"Looking for: {info['property_type']}")
        if info.get("location"):
            summary_parts.append(f"Preferred area: {info['location']}")

        return ". ".join(summary_parts) if summary_parts else "Customer interested in property"

    def _extract_info(self, session: VoiceAISession, text: str):
        """Extract relevant information from customer speech."""
        lower_text = text.lower()

        # Budget extraction (simple pattern matching)
        import re
        budget_patterns = [
            r"(\d+)\s*(lakh|lac|crore|cr)",
            r"₹?\s*(\d+)\s*(l|cr|k)"
        ]
        for pattern in budget_patterns:
            match = re.search(pattern, lower_text)
            if match:
                session.collected_info["budget"] = match.group(0)
                break

        # Property type
        if any(word in lower_text for word in ["apartment", "flat", "फ्लैट"]):
            session.collected_info["property_type"] = "apartment"
        elif any(word in lower_text for word in ["villa", "bungalow", "independent"]):
            session.collected_info["property_type"] = "villa"
        elif any(word in lower_text for word in ["plot", "land", "जमीन"]):
            session.collected_info["property_type"] = "plot"

    async def end_session(self, session_id: str):
        """End a voice AI session."""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            session.is_active = False

            # Save transcript and collected info to database
            # (This would be done in production)

            del self.sessions[session_id]

    def get_session(self, session_id: str) -> Optional[VoiceAISession]:
        """Get session by ID."""
        return self.sessions.get(session_id)


# Singleton instance
voice_ai_service = VoiceAIService()
