import asyncio
import re
import uuid
import vertexai
from vertexai.generative_models import GenerativeModel
from config.settings import settings
from agents.prompts import get_system_prompt
from services.embedding_service import EmbeddingService
from services.pinecone_service import PineconeService
from services.speech_to_text import STTService
from services.text_to_speech import TTSService
from config.database import SessionLocal
from models.consultation import Consultation
from models.patient import Patient

class GeminiService:
    def __init__(self, consultation_id: str, on_transcript_update=None):
        self.consultation_id = consultation_id
        self.patient_name = "Patient"
        self.consultation_summary = "General follow-up."
        self.transcript_lines: list[str] = []
        self.end_requested = False
        self.force_escalation = False
        self.on_transcript_update = on_transcript_update
        self.turn_count = 0
        self.is_speaking = False  # Lock to ignore STT while TTS is playing
        
        # Audio handling sub-services (Google Cloud native)
        self.stt = STTService(callback=self._on_patient_speaking)
        self.tts = TTSService()
        self.audio_out_queue = asyncio.Queue()
        self.chat = None

    async def initialize(self):
        """Fetch RAG context from Pinecone, initialize Vertex AI, start Google STT listening loops."""
        print(f"[INIT] Starting agent initialization for consultation {self.consultation_id}")
        
        db = SessionLocal()
        consultation = None
        try:
            try:
                consultation_key = uuid.UUID(str(self.consultation_id))
            except ValueError:
                consultation_key = self.consultation_id

            consultation = db.query(Consultation).filter(Consultation.id == consultation_key).first()
            if consultation and consultation.patient:
                self.patient_name = consultation.patient.name
                self.consultation_summary = consultation.summary_text or self.consultation_summary
                print(f"[INIT] Found patient: {self.patient_name}")
        except Exception as e:
            print(f"[INIT] Error fetching DB patient: {e}")
        finally:
            db.close()

        # RAG context lookup (run in thread with timeout to avoid blocking)
        rag_context = ""
        def _fetch_rag():
            try:
                pinecone_db = PineconeService()
                embedder = EmbeddingService()
                query_vector = embedder.generate_embedding(self.consultation_summary)
                top_matches = pinecone_db.query_similar_chunks(
                    query_vector=query_vector,
                    consultation_id=str(consultation.id) if consultation else None,
                    top_k=3,
                )
                return " ".join([m.get("summary_text", "") for m in top_matches if m.get("summary_text")]).strip()
            except Exception as e:
                print(f"[INIT] RAG context lookup failed: {e}")
                return ""
        
        try:
            rag_context = await asyncio.wait_for(asyncio.to_thread(_fetch_rag), timeout=15)
            print(f"[INIT] RAG context loaded ({len(rag_context)} chars)")
        except asyncio.TimeoutError:
            print("[INIT] RAG lookup timed out after 15s, continuing without RAG context")
        except Exception as e:
            print(f"[INIT] RAG lookup error: {e}")

        # Vertex AI SDK (gemini-2.5-flash)
        print("[INIT] Initializing Vertex AI model...")
        vertexai.init(project=settings.GOOGLE_PROJECT_ID, location=settings.GCP_LOCATION)
        model = GenerativeModel(
            model_name=settings.VERTEX_AI_MODEL,
            system_instruction=get_system_prompt(self.patient_name, self.consultation_summary, rag_context=rag_context)
        )
        self.chat = model.start_chat()
        print("[INIT] Vertex AI chat session ready")
        
        # Start Google Speech-to-Text streaming
        await self.stt.initialize()
        print("[INIT] Agent fully initialized and ready for conversation")

    async def start_conversation(self):
        """Initiate the call with a synthesized greeting from Google TTS."""
        greeting = f"Hi {self.patient_name}, this is Emily calling from Dr. Hargrove's office. I'm just checking in on you after your recent visit. Is now a good time to talk?"
        print("Gemini Agent Speaking:", greeting)
        await self._append_transcript_line(f"AI: {greeting}")
        
        self.is_speaking = True
        async for chunk in self.tts.synthesize(greeting):
            await self.audio_out_queue.put(chunk)
        self.is_speaking = False

    async def process_incoming_audio(self, mulaw_b64: str):
        """Receive Twilio audio via WebSocket and funnel it to Google STT"""
        await self.stt.capture_input(mulaw_b64)

    async def _on_patient_speaking(self, text: str):
        """Callback from Google STT when the patient finishes a sentence."""
        if self.end_requested:
            return
        
        # Ignore STT results while Emily is still speaking (prevents echo)
        if self.is_speaking:
            print(f"[AGENT] Ignoring STT during TTS playback: \"{text}\"")
            return

        self.turn_count += 1
        print(f"[AGENT] Patient Said (turn {self.turn_count}): {text}")
        await self._append_transcript_line(f"Patient: {text}")

        # Send every patient utterance to Gemini for a natural, contextual response.
        try:
            self.is_speaking = True
            response = await asyncio.wait_for(asyncio.to_thread(self.chat.send_message, text), timeout=20)
            ai_text = response.text.strip()
            print(f"[AGENT] Emily Replying: {ai_text}")
            await self._append_transcript_line(f"AI: {ai_text}")
            
            # Check if the LLM itself decided to end the conversation
            if "goodbye" in ai_text.lower() or "good bye" in ai_text.lower():
                self.end_requested = True
                
                # Detect if the AI flagged concern in its final message
                concern_words = ["alert", "doctor", "notify", "escalat", "concern", "worr", "serious", "emergency"]
                if any(w in ai_text.lower() for w in concern_words):
                    self.force_escalation = True
            
            # Send the LLM output to TTS and wait for it to finish
            async for chunk in self.tts.synthesize(ai_text):
                await self.audio_out_queue.put(chunk)
            self.is_speaking = False
            
            # If this was the goodbye message, signal the audio queue to finish
            if self.end_requested:
                # Give Twilio a moment to play the last audio chunks
                await asyncio.sleep(1)
                
        except asyncio.TimeoutError:
            ai_text = "I apologize, I'm having a little trouble on my end right now. I'll make sure your care team follows up with you directly. Thank you for your time and take care. Goodbye."
            self.force_escalation = True
            self.end_requested = True
            await self._append_transcript_line(f"AI: {ai_text}")
            async for chunk in self.tts.synthesize(ai_text):
                await self.audio_out_queue.put(chunk)
            self.is_speaking = False
            await asyncio.sleep(1)
        except Exception as e:
            print(f"Vertex AI (Gemini) Error: {e}")
            ai_text = "I'm sorry, I'm experiencing some technical difficulties. Your care team will follow up with you soon. Thank you for your patience. Goodbye."
            self.force_escalation = True
            self.end_requested = True
            await self._append_transcript_line(f"AI: {ai_text}")
            async for chunk in self.tts.synthesize(ai_text):
                await self.audio_out_queue.put(chunk)
            self.is_speaking = False
            await asyncio.sleep(1)

    async def get_audio_chunks(self):
        """Generator to drain audio out queue to Twilio WebSockets."""
        while True:
            chunk = await self.audio_out_queue.get()
            if chunk is None:
                break
            yield chunk

    async def close(self):
        """Cleanup Streams."""
        await self.stt.close()
        await self.audio_out_queue.put(None)

    def get_transcript(self) -> str:
        """Returns full call transcript collected from patient and AI turns."""
        return "\n".join(self.transcript_lines).strip()

    def should_end_conversation(self) -> bool:
        return self.end_requested

    def should_force_escalation(self) -> bool:
        return self.force_escalation

    async def _append_transcript_line(self, line: str) -> None:
        self.transcript_lines.append(line)
        if self.on_transcript_update:
            try:
                await self.on_transcript_update(self.get_transcript())
            except Exception as e:
                print(f"Transcript checkpoint failed: {e}")
