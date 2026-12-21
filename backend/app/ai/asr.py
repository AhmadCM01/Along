"""Voice Note Multimodal Understanding & Speech-to-Text (app/ai/asr.py).

Provider chain for real recorded audio:
1. Google Gemini Multimodal REST API (GEMINI_MODEL -> GEMINI_FALLBACK_MODEL):
   - Single-pass raw audio inline_data -> cleaned transcript + structured JSON slots.
   - Supports audio/webm, audio/ogg, audio/mp4, audio/mpeg, audio/wav.
2. Groq Whisper (when GROQ_API_KEY is configured):
   - Model: whisper-large-v3-turbo with ABUJA_ASR_VOCABULARY_PROMPT.
3. Clean unclear-audio response (never silently substitutes an unrelated random route fixture).

Explicit `fixture_id` calls remain supported for deterministic unit tests and guided scenarios.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import httpx

from app.ai.gemini import gemini_understand_audio, normalize_audio_mime
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

MIN_AUDIO_BYTES = 1024  # 1 KB minimum for valid speech audio
MAX_AUDIO_BYTES = 5 * 1024 * 1024  # 5 MB maximum

ABUJA_ASR_VOCABULARY_PROMPT = (
    "Abuja FCT Nigeria shared transit voice note in English, Nigerian Pidgin, or Hausa. "
    "Key locations: Bwari, Ushafa, Dutse, Dutse Alhaji, Dutse First Gate, Sokale Roundabout, "
    "Kubwa Express, Mopol Junction, Tipper Garage, Katampe Bridge, Oando Mabushi, "
    "Gwarinpa, Galadima, Berger Roundabout, Gadar Berger, Wuse, Wuse Market, Kasuwar Wuse, "
    "Zuba, Dei-Dei, Karimo, Life Camp, Jabi, Utako, Gwagwalada, Giri, Lugbe Police Signboard, "
    "City Gate, Area 1, Mararaba Orange Market, Nyanya, Kugbo, AYA Asokoro, Federal Secretariat. "
    "Hausa examples: Ina Bwari zan je Kasuwar Wuse kujera biyu. Zan je Wuse daga Dutse. "
    "Pidgin examples: Abeg I dey Dutse First Gate, two seats go Berger. Drop me for Oando Katampe."
)

DEMO_VOICE_FIXTURES: dict[str, tuple[str, str]] = {
    "vn_pidgin_dutse_berger": (
        "Abeg I dey Dutse first gate, two seats go Berger",
        "pcm",
    ),
    "vn_english_relational_oando": (
        "From Sokale roundabout, drop me for that Oando after Katampe bridge",
        "en",
    ),
    "vn_hausa_bwari_wuse": (
        "Ina Bwari zan je Kasuwar Wuse kujera biyu",
        "ha",
    ),
    "vn_pidgin_lugbe_area1": (
        "I dey Police signboard Lugbe, one seat go Area 1",
        "pcm",
    ),
    "vn_pidgin_mararaba_sec": (
        "From Orange market Mararaba, carry me reach Federal Secretariat",
        "pcm",
    ),
}


@dataclass(frozen=True)
class ASRResult:
    """Structured speech-to-text and optional single-pass NLU extraction output."""

    transcript: str
    detected_language: str
    model_used: str
    provider: str
    latency_ms: float
    fallback: bool = False
    label: str = "none"
    vocabulary_prompt_applied: bool = True
    extracted: dict[str, Any] | None = None
    audio_unclear: bool = False


def _normalize_locale(raw: Any, fallback_text: str = "") -> str:
    from app.ai.extraction import detect_language

    val = str(raw or "").strip().lower()
    if val in ("en", "pcm", "ha"):
        return val
    if "pidgin" in val or "pcm" in val:
        return "pcm"
    if "hausa" in val or val.startswith("ha"):
        return "ha"
    if "english" in val or val.startswith("en"):
        return "en"
    return detect_language(fallback_text) if fallback_text else "en"


async def transcribe_voice_note(
    audio_bytes: bytes,
    *,
    filename: str = "voice_note.ogg",
    content_type: str | None = None,
    fixture_id: str | None = None,
    client_transcript: str | None = None,
    locale_hint: str | None = None,
) -> ASRResult:
    """Understand a commuter voice note via Gemini multimodal audio -> Groq Whisper -> clean retry."""
    from app.ai.asr_normalizer import normalize_abuja_asr_transcript
    from app.ai.extraction import detect_language

    start = time.perf_counter()
    settings = get_settings()

    # 0. Explicit fixture_id (used by deterministic unit tests and guided scenarios)
    if fixture_id:
        lookup_key = fixture_id.strip().lower()
        if lookup_key in DEMO_VOICE_FIXTURES:
            text, lang = DEMO_VOICE_FIXTURES[lookup_key]
            return ASRResult(
                transcript=text,
                detected_language=lang,
                model_used="none",
                provider="local_fallback",
                label="Sample transcript (fixture)",
                latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
                fallback=True,
            )

    # 0b. Explicit text stub payload for unit tests (b"TRANSCRIPT:...")
    if audio_bytes and audio_bytes.startswith(b"TRANSCRIPT:"):
        text = audio_bytes.decode("utf-8", errors="ignore").split("TRANSCRIPT:", 1)[1].strip()
        lang = detect_language(text) if text else (locale_hint or "en")
        return ASRResult(
            transcript=text,
            detected_language=lang,
            model_used="none",
            provider="local_fallback",
            label="Test transcript stub",
            latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
            fallback=True,
        )

    # 0c. Guard against empty, tiny/corrupt (< 1 KB), or oversized (> 5 MB) audio clips
    if not client_transcript:
        if not audio_bytes or len(audio_bytes) < MIN_AUDIO_BYTES:
            return ASRResult(
                transcript="",
                detected_language=locale_hint if locale_hint in ("en", "pcm", "ha") else "en",
                model_used="none",
                provider="audio_guard",
                label="Audio too short or unclear",
                latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
                fallback=True,
                audio_unclear=True,
            )
        if len(audio_bytes) > MAX_AUDIO_BYTES:
            return ASRResult(
                transcript="",
                detected_language=locale_hint if locale_hint in ("en", "pcm", "ha") else "en",
                model_used="none",
                provider="audio_guard",
                label="Audio exceeds 5 MB limit",
                latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
                fallback=True,
                audio_unclear=True,
            )

    # 1. Primary: Single-pass Google Gemini Multimodal Audio Understanding
    gemini_key = settings.get_effective_gemini_key()
    if gemini_key and audio_bytes and len(audio_bytes) >= MIN_AUDIO_BYTES:
        gem_res = await gemini_understand_audio(
            audio_bytes,
            filename=filename,
            content_type=content_type,
            locale_hint=locale_hint,
        )
        if gem_res.ok and gem_res.parsed_json:
            payload = gem_res.parsed_json
            transcript = str(payload.get("transcript") or "").strip()
            intent = str(payload.get("intent") or "").strip().lower()
            lang = _normalize_locale(payload.get("language"), transcript)
            latency_ms = round((time.perf_counter() - start) * 1000.0, 2)

            if not transcript or (
                intent == "unclear"
                and not payload.get("origin_mention")
                and not payload.get("destination_mention")
            ):
                return ASRResult(
                    transcript="",
                    detected_language=lang,
                    model_used=gem_res.model_used,
                    provider="google_gemini",
                    label=f"Gemini Audio ({gem_res.model_used})",
                    latency_ms=latency_ms,
                    fallback=False,
                    extracted=payload,
                    audio_unclear=True,
                )

            cleaned_transcript = normalize_abuja_asr_transcript(transcript)

            def _clean_audio_slot(val: Any) -> str | None:
                if not val or not str(val).strip():
                    return None
                norm = normalize_abuja_asr_transcript(str(val).strip())
                # Strip leading "go " if phonetic normalization turned "Gobega" into "go Berger"
                if norm.lower().startswith("go "):
                    norm = norm[3:].strip()
                return norm or None

            enriched_payload = {
                **payload,
                "transcript": cleaned_transcript,
                "origin_mention": _clean_audio_slot(payload.get("origin_mention")),
                "destination_mention": _clean_audio_slot(payload.get("destination_mention")),
                "language": lang,
                "model_used": gem_res.model_used,
                "provider": "google_gemini",
            }
            return ASRResult(
                transcript=cleaned_transcript,
                detected_language=lang,
                model_used=gem_res.model_used,
                provider="google_gemini",
                label=f"Gemini Audio ({gem_res.model_used})",
                latency_ms=latency_ms,
                fallback=False,
                extracted=enriched_payload,
                audio_unclear=False,
            )
        logger.warning("gemini_audio_fallback_to_whisper", error=gem_res.error)

    # 2. Secondary Fallback: Groq Whisper with Abuja Pidgin/Hausa vocabulary prompt
    groq_key = settings.get_effective_groq_key()
    if groq_key and audio_bytes and len(audio_bytes) >= MIN_AUDIO_BYTES:
        try:
            url = "https://api.groq.com/openai/v1/audio/transcriptions"
            mime_type = normalize_audio_mime(filename, content_type)
            data_fields: dict[str, str] = {
                "model": settings.WHISPER_MODEL,
                "prompt": ABUJA_ASR_VOCABULARY_PROMPT,
                "response_format": "json",
            }
            if locale_hint == "ha":
                data_fields["language"] = "ha"
            async with httpx.AsyncClient(timeout=float(settings.GEMINI_TIMEOUT_SECONDS)) as client:
                resp = await client.post(
                    url,
                    headers={"Authorization": f"Bearer {groq_key}"},
                    data=data_fields,
                    files={"file": (filename, audio_bytes, mime_type)},
                )
                resp.raise_for_status()
                payload = resp.json()
                returned_model = str(payload.get("model") or settings.WHISPER_MODEL)
                text_out = str(payload.get("text") or "").strip()
                if text_out:
                    clean_text = normalize_abuja_asr_transcript(text_out)
                    latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
                    return ASRResult(
                        transcript=clean_text,
                        detected_language=detect_language(clean_text),
                        model_used=returned_model,
                        provider="groq_whisper",
                        label=f"Groq Whisper ({returned_model})",
                        latency_ms=latency_ms,
                        fallback=False,
                        audio_unclear=False,
                    )
        except Exception as exc:
            logger.warning("groq_whisper_error", error=str(exc))

    # 3. Optional Browser Speech Transcript Fallback (only if caller supplied real client_transcript)
    if client_transcript and client_transcript.strip():
        clean_live = normalize_abuja_asr_transcript(client_transcript.strip())
        detected_lang = detect_language(clean_live)
        return ASRResult(
            transcript=clean_live,
            detected_language=detected_lang,
            model_used="web-speech-en-NG",
            provider="browser_live_asr",
            label="Browser voice transcript",
            latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
            fallback=False,
            audio_unclear=False,
        )

    # 4. Clean Unclear Audio Fallback (NEVER substitute a random unrelated route fixture)
    return ASRResult(
        transcript="",
        detected_language=locale_hint if locale_hint in ("en", "pcm", "ha") else "en",
        model_used="none",
        provider="local_fallback",
        label="Could not hear clearly",
        latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
        fallback=True,
        audio_unclear=True,
    )
