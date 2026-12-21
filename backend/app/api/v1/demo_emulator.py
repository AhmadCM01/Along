"""3-Pane Demo Cockpit Emulator & Guided Scenario Engine (app/api/v1/demo_emulator.py).

Provides:
- Guided demo scenarios with transparent labeling and fallback flags
- Replay mode with sample traces: labeled 'Sample trace (illustrative, not a live run)'
- Synchronized 3-pane telemetry with API-derived model labeling
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.ai.asr import transcribe_voice_note
from app.ai.graph.workflow import AlongConversationWorkflow
from app.api.v1.drivers import ACTIVE_PODS_STORE, get_pod_for_corridor
from app.api.v1.trips_public import PUBLIC_TRIPS_BY_TOKEN
from app.api.v1.webhooks_whatsapp import get_webhook_redis_store
from app.core.config import get_settings
from app.core.ids import generate_boarding_otp, generate_share_token
from app.core.money import format_naira
from app.core.security import hash_otp_code
from app.core.trip_state import (
    SHARE_TOKENS,
    get_or_create_session_pod,
    get_pod_by_id_or_session,
    get_server_time,
    sync_pod_corridor_and_anchor,
)
from app.redis.keys import RedisKeys

router = APIRouter(prefix="/api/v1/demo", tags=["demo-cockpit"])

REPLAY_FILE_PATH = Path(__file__).resolve().parents[4] / "data" / "replays" / "real_replay.json"

CORRIDOR_DRIVERS: dict[str, dict[str, str]] = {
    "BWR-DUT-WUS": {
        "full_name": "Musa Bello",
        "plate_number": "ABJ-402-AL",
        "vehicle_desc": "Volkswagen Golf 4 (Emerald Green)",
        "pod_code": "POD-842A",
    },
    "ZUB-KUB-WUS": {
        "full_name": "Chukwudi Nwosu",
        "plate_number": "ABJ-106-AL",
        "vehicle_desc": "Toyota Camry (Black)",
        "pod_code": "POD-519K",
    },
    "ZUB-DEI-DUT": {
        "full_name": "Tunde Adeyemi",
        "plate_number": "ABJ-108-AL",
        "vehicle_desc": "Toyota Corolla (Wine Red)",
        "pod_code": "POD-208D",
    },
    "ZUB-KRM-JAB": {
        "full_name": "Bala Mohammed",
        "plate_number": "ABJ-110-AL",
        "vehicle_desc": "Volkswagen Golf 4 (Silver)",
        "pod_code": "POD-612J",
    },
    "GWL-LUG-AR1": {
        "full_name": "Peter Okon",
        "plate_number": "ABJ-112-AL",
        "vehicle_desc": "Toyota Corolla (Gold)",
        "pod_code": "POD-304L",
    },
    "MRB-NYA-CEN": {
        "full_name": "Kingsley Nnamdi",
        "plate_number": "ABJ-116-AL",
        "vehicle_desc": "Toyota Corolla (Blue)",
        "pod_code": "POD-721M",
    },
}


class DemoChatInput(BaseModel):
    phone: str = "+2348031234567"
    message_text: str | None = None
    audio_fixture_id: str | None = None
    pre_extracted: dict[str, Any] | None = None
    is_peak: bool = False
    reset_session: bool = False


GUIDED_SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "scn_1_pidgin_full_pod",
        "number": 1,
        "title": "Pidgin Full Pod (Dutse First Gate -> Berger)",
        "subtitle": "Multilingual NLU slot extraction + A.A. Rano Anchor Snap + 4/4 Pod Match (Demo data)",
        "corridor_id": "BWR-DUT-WUS",
        "locale": "pcm",
        "sample_utterance": "Abeg I dey Dutse first gate, two seats go Berger",
        "highlights": [
            "Extracts origin, destination, and 2 seats from Nigerian Pidgin",
            "Snaps pickup to A.A. Rano Filling Station (Zero tout extortion, safe commercial forecourt)",
            "Locks NGN 2,000 in Simulated Escrow and forms 4/4 Pod POD-842A (Demo data)",
        ],
    },
    {
        "id": "scn_2_mid_corridor_reload",
        "number": 2,
        "title": "Relational Landmark + Mid-Corridor Seat Reload",
        "subtitle": "Relational reasoning ('that Oando after Katampe bridge') + 5th fare reload (Demo data)",
        "corridor_id": "BWR-DUT-WUS",
        "locale": "en",
        "sample_utterance": "From Sokale roundabout, drop me for that Oando after Katampe bridge",
        "highlights": [
            "Resolves 'that Oando after Katampe bridge' -> Oando Filling Station (km 26.1)",
            "Charges fair mid-corridor zone fare of NGN 700 instead of full NGN 1,000 terminal fare",
            "When Rider 1 alights at Oando (km 26.1), Rider 5 waiting at Oando reloads into the freed seat to Wuse Market (+NGN 500)",
        ],
    },
    {
        "id": "scn_3_hausa_voice_note",
        "number": 3,
        "title": "Hausa WhatsApp Voice Note",
        "subtitle": "Abuja gazetteer-conditioned speech-to-text + Hausa template response (Demo data)",
        "corridor_id": "BWR-DUT-WUS",
        "locale": "ha",
        "sample_utterance": "Ina Bwari zan je Kasuwar Wuse kujera biyu",
        "audio_fixture_id": "vn_hausa_bwari_wuse",
        "highlights": [
            "Speech recognition conditioned on 140 Abuja landmarks",
            "Resolves 'Kasuwar Wuse' -> Wuse Market Main Gate via character n-gram hashing and Jaro-Winkler",
            "Responds in natural Hausa with transparent zone pricing (NGN 1,800/seat)",
        ],
    },
    {
        "id": "scn_4_feature_phone_ussd",
        "number": 4,
        "title": "2G Feature-Phone Driver Dispatch (*384*247# + Voice IVR)",
        "subtitle": "Offline Nokia 105 driver accepts pod via DTMF '1' + SMS manifest + USSD OTP (Demo data)",
        "corridor_id": "GWL-LUG-AR1",
        "locale": "pcm",
        "sample_utterance": "I dey Police signboard Lugbe, 1 seat go Area 1",
        "highlights": [
            "Matches commuter at Conoil Filling Station (Lugbe Police Signboard) on GWL-LUG-AR1",
            "Dispatches Pod to Mallam Sani (2G Nokia 105 driver, Demo profile) via Voice IVR",
            "Driver verifies 4-digit boarding OTP via *384*247*2*<OTP># USSD with zero mobile data required",
        ],
    },
    {
        "id": "scn_5_one_chance_sos",
        "number": 5,
        "title": "Anti-'One-Chance' Safety Guard & Live SOS",
        "subtitle": "< 2ms rule-based safety gate distress interception + Operations escalation (Demo data)",
        "corridor_id": "MRB-NYA-CEN",
        "locale": "pcm",
        "sample_utterance": "Abeg help me o, driver refused to stop, one chance!",
        "highlights": [
            "Rule-based safety gate intercepts distress keywords in < 2ms (bypasses queue)",
            "Immediately transitions trip to SOS_ACTIVE and broadcasts driver plate and live GPS",
            "Triggers high-priority visual/audio alert on Operations Command Center (/ops)",
        ],
    },
]

# Sample trace fixtures (illustrative historical replays)
RECORDED_REPLAYS: dict[str, dict[str, Any]] = {
    "replay_dutse_berger_pidgin": {
        "id": "replay_dutse_berger_pidgin",
        "label": "Sample trace (illustrative, not a live run)",
        "is_live": False,
        "scenario_title": "Pidgin Full Pod (Dutse First Gate -> Berger)",
        "recorded_at": "2026-10-28T09:15:00Z",
        "utterance": "Abeg I dey Dutse first gate, two seats go Berger",
        "trace": {
            "stage": "extraction",
            "provider_label": "local_fallback",
            "model_id": "none",
            "latency_ms": 11.4,
            "status": "fallback",
            "fallback": True,
        },
        "quote": {
            "corridor_id": "BWR-DUT-WUS",
            "anchor_name": "A.A. Rano Filling Station (Dutse First Gate)",
            "dest_name": "Berger Roundabout Underbridge",
            "unit_fare_naira": "₦900",
            "total_fare_naira": "₦1,800",
            "escrow_status": "Simulated escrow",
            "driver_profile": "Demo driver profile",
        },
    },
    "replay_relational_oando": {
        "id": "replay_relational_oando",
        "label": "Sample trace (illustrative, not a live run)",
        "is_live": False,
        "scenario_title": "Relational Landmark + Mid-Corridor Seat Reload",
        "recorded_at": "2026-10-28T09:25:00Z",
        "utterance": "From Sokale roundabout, drop me for that Oando after Katampe bridge",
        "trace": {
            "stage": "landmark_resolution",
            "provider_label": "local_vector_index",
            "model_id": "character_ngram_hashing",
            "latency_ms": 3.2,
            "status": "ok",
            "fallback": False,
        },
        "quote": {
            "corridor_id": "BWR-DUT-WUS",
            "anchor_name": "Bovas Filling Station (Sokale Roundabout)",
            "dest_name": "Oando Filling Station (After Katampe Bridge)",
            "unit_fare_naira": "₦700",
            "total_fare_naira": "₦700",
            "escrow_status": "Simulated escrow",
            "driver_profile": "Demo driver profile",
        },
    },
}


@router.get("/scenarios")
async def list_demo_scenarios() -> dict[str, Any]:
    """Return the 5 Guided Demo Scenarios with transparent Demo data badges."""
    return {"count": len(GUIDED_SCENARIOS), "scenarios": GUIDED_SCENARIOS}


@router.get("/replays")
async def list_demo_replays() -> dict[str, Any]:
    """Return available sample traces for replay mode."""
    return {"count": len(RECORDED_REPLAYS), "replays": list(RECORDED_REPLAYS.values())}


@router.get("/replay/live")
async def get_live_replay() -> dict[str, Any]:
    """Return real traces recorded from live runs, or indicate unavailable if file does not exist."""
    if not REPLAY_FILE_PATH.exists():
        return {
            "available": False,
            "recorded_at": None,
            "error": "No live replay file found on disk",
        }
    try:
        data = json.loads(REPLAY_FILE_PATH.read_text(encoding="utf-8"))
        return {
            "available": True,
            "recorded_at": data.get("recorded_at"),
            "replay": data,
        }
    except Exception as exc:
        return {
            "available": False,
            "error": str(exc),
        }


@router.get("/replay/{replay_id}")
async def get_demo_replay(replay_id: str) -> dict[str, Any]:
    """Return a single sample trace labeled 'Sample trace (illustrative, not a live run)'."""
    replay = RECORDED_REPLAYS.get(replay_id)
    if replay:
        return replay
    return {
        "id": replay_id,
        "label": "Sample trace (illustrative, not a live run)",
        "is_live": False,
        "error": "Replay fixture not found, returning standard sample",
        "trace": list(RECORDED_REPLAYS.values())[0],
    }


@router.post("/asr")
async def demo_asr_transcribe(request: Request) -> dict[str, Any]:
    """Transcribe inbound audio via real ASR pipeline with honest labeling."""
    content_type = request.headers.get("content-type", "")
    client_transcript = request.headers.get("x-client-transcript") or None
    locale_hint = request.headers.get("x-locale-hint") or None
    duration_hdr = request.headers.get("x-audio-duration-s") or request.headers.get("x-duration-seconds")
    if duration_hdr:
        try:
            if float(duration_hdr) > 30.0:
                raise HTTPException(
                    status_code=422,
                    detail="Audio duration exceeds 30 seconds limit",
                )
        except HTTPException:
            raise
        except ValueError:
            pass

    raw_body = await request.body()
    if len(raw_body) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Audio file exceeds 5 MB limit",
        )

    audio_bytes = raw_body
    filename = "voice_note.ogg"
    part_content_type: str | None = None if "multipart/form-data" in content_type else (content_type or None)

    if "multipart/form-data" in content_type:
        import email
        import email.policy
        msg = email.message_from_bytes(
            b"Content-Type: " + content_type.encode("utf-8") + b"\r\n\r\n" + raw_body,
            policy=email.policy.default,
        )
        for part in msg.iter_parts():
            cd = part.get("Content-Disposition", "")
            if 'name="client_transcript"' in cd:
                payload = part.get_payload(decode=True)
                if payload:
                    client_transcript = payload.decode("utf-8", errors="ignore").strip()
                continue
            if 'name="locale_hint"' in cd:
                payload = part.get_payload(decode=True)
                if payload:
                    locale_hint = payload.decode("utf-8", errors="ignore").strip()
                continue
            payload = part.get_payload(decode=True)
            if payload:
                audio_bytes = payload
                fname = part.get_filename()
                if fname:
                    filename = fname
                pct = part.get_content_type()
                if pct:
                    part_content_type = pct

    if len(audio_bytes) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Audio file exceeds 5 MB limit",
        )

    if audio_bytes.startswith(b"RIFF") and len(audio_bytes) >= 44:
        import struct
        try:
            channels = struct.unpack_from("<H", audio_bytes, 22)[0]
            samplerate = struct.unpack_from("<I", audio_bytes, 24)[0]
            bitspersample = struct.unpack_from("<H", audio_bytes, 34)[0]
            bytes_per_sec = samplerate * channels * (bitspersample // 8)
            if bytes_per_sec > 0:
                duration_sec = (len(audio_bytes) - 44) / bytes_per_sec
                if duration_sec > 30.0:
                    raise HTTPException(
                        status_code=422,
                        detail="Audio duration exceeds 30 seconds limit",
                    )
        except HTTPException:
            raise
        except Exception:
            pass

    res = await transcribe_voice_note(
        audio_bytes,
        filename=filename,
        content_type=part_content_type,
        client_transcript=client_transcript,
        locale_hint=locale_hint,
    )
    unclear_msg = (
        "Could not hear clearly. Please try recording again in a quieter spot, or type your Abuja pickup and destination."
        if res.audio_unclear
        else None
    )
    return {
        "status": "unclear" if res.audio_unclear else "ok",
        "audio_unclear": res.audio_unclear,
        "user_message": unclear_msg,
        "transcript": res.transcript,
        "detected_language": res.detected_language,
        "extracted": res.extracted,
        "model_used": res.model_used,
        "provider": res.provider,
        "label": res.label if res.label != "none" else "Voice NLU",
        "latency_ms": res.latency_ms,
        "fallback": res.fallback,
    }


@router.post("/chat")
async def execute_demo_chat_turn(body: DemoChatInput, request: Request) -> dict[str, Any]:
    """Execute a live conversational turn in the Demo Cockpit with transparent fallback flags."""
    redis_store = get_webhook_redis_store(request)

    # 0. Session reset requested from WhatsApp Simulator
    if body.reset_session:
        wa_hash = hashlib.sha256(body.phone.encode("utf-8")).hexdigest()
        key = RedisKeys.wa_session(wa_hash)
        if redis_store:
            try:
                await redis_store.delete(key)
            except Exception:
                pass
        return {
            "status": "ok",
            "message": "Session reset successfully",
            "pane1_whatsapp": {"stage": "IDLE", "reply_text": ""},
        }

    workflow = AlongConversationWorkflow(redis_store)

    audio_bytes = b"OggS-demo-voice" if body.audio_fixture_id else None
    state = await workflow.process_inbound_message(
        phone=body.phone,
        message_text=body.message_text,
        audio_bytes=audio_bytes,
        audio_fixture_id=body.audio_fixture_id,
        pre_extracted=body.pre_extracted,
        is_peak=body.is_peak,
    )

    if not state.boarding_otp:
        state.boarding_otp = generate_boarding_otp()
    if not state.share_token:
        state.share_token = generate_share_token()

    corr_key = state.corridor_id or "BWR-DUT-WUS"
    driver_info = dict(CORRIDOR_DRIVERS.get(corr_key, CORRIDOR_DRIVERS["BWR-DUT-WUS"]))

    # Resolve per-session isolated pod or default corridor pod
    session_id = request.headers.get("x-along-session") if request else None
    if session_id:
        pod_entry = get_or_create_session_pod(session_id, corridor_id=corr_key)
    else:
        pod_key = driver_info["pod_code"]
        pod_entry = get_pod_for_corridor(corr_key, pod_key)

    if state.stage in ("AWAITING_CONFIRMATION", "POOLING") and state.destination_name:
        sync_pod_corridor_and_anchor(
            pod_entry,
            corridor_id=corr_key,
            anchor_name=state.anchor_name,
            anchor_lat=state.anchor_lat if state.anchor_lat is not None else state.origin_lat,
            anchor_lng=state.anchor_lng if state.anchor_lng is not None else state.origin_lng,
        )

    state.pod_code = pod_entry.get("pod_id", driver_info["pod_code"])
    driver_info["pod_code"] = state.pod_code
    driver_info["full_name"] = pod_entry.get("driver_name", driver_info["full_name"])
    driver_info["plate_number"] = pod_entry.get("plate_number", driver_info["plate_number"])
    driver_info["vehicle_desc"] = pod_entry.get("vehicle_desc", driver_info["vehicle_desc"])
    passengers = pod_entry.setdefault("passengers", [])
    req_id = state.request_id or (f"req-{state.phone_e164[-4:]}" if state.phone_e164 else "req-demo-01")

    if state.stage in ("AWAITING_CONFIRMATION", "POOLING") and state.destination_name:
        active_passengers = [p for p in passengers if not p.get("is_alighted") and not p.get("alighted")]
        existing_idx = next(
            (i for i, p in enumerate(passengers) if p.get("phone") == state.phone_e164),
            -1,
        )
        existing_p = passengers[existing_idx] if existing_idx >= 0 else None

        # Calculate currently occupied seat numbers by other active passengers
        occupied_seats: set[int] = set()
        for p in active_passengers:
            if existing_p and p.get("request_id") == existing_p.get("request_id"):
                continue
            for s in p.get("seat_numbers", []):
                occupied_seats.add(int(s))

        free_seats = [s for s in [1, 2, 3, 4] if s not in occupied_seats]
        req_seats = max(1, int(state.seats or 1))

        # Enforce strict 4-seat pod capacity
        if req_seats > len(free_seats):
            loc = (state.locale or "pcm").lower()
            if loc == "ha":
                detail_msg = f"Yawan kujerun mota ya cika. Kujeru 4 ne kacal a mota (kujeru {len(free_seats)} suka rage). Ka nemi kujeru {req_seats}."
            elif loc == "en":
                detail_msg = f"Pod capacity exceeded. A pod has exactly 4 seats ({len(free_seats)} free remaining). You requested {req_seats} seats."
            else:
                detail_msg = f"Pod capacity don pass limit. Pod get exactly 4 seats ({len(free_seats)} empty). You request {req_seats} seats."
            raise HTTPException(status_code=409, detail=detail_msg)

        assigned_seats = free_seats[:req_seats]
        if not assigned_seats:
            assigned_seats = [4]

        display_label = "Rider A (you)"
        now = get_server_time()
        p_entry = {
            "request_id": req_id,
            "first_name": display_label,
            "phone": state.phone_e164,
            "display_name": display_label,
            "simulated": False,
            "origin": state.anchor_name or state.origin_name or "Safe Pickup Anchor",
            "destination": state.destination_name,
            "seats": req_seats,
            "seat_numbers": assigned_seats,
            "fare_naira": state.total_fare_kobo // 100,
            "otp_code": state.boarding_otp,
            "is_boarded": req_id in pod_entry.get("boarded_requests", set()),
            "is_alighted": False,
            "is_confirmed": state.stage == "POOLING",
            "booked_at": now,
            "sos_active": False,
            "share_token": state.share_token,
        }

        if existing_idx >= 0:
            passengers[existing_idx] = p_entry
        else:
            passengers.append(p_entry)

        pod_entry["seats_occupied"] = min(4, sum(p["seats"] for p in passengers if not p.get("is_alighted") and not p.get("alighted")))
        pod_entry.setdefault("boarding_otp_hashes", {})[req_id] = hash_otp_code(
            state.boarding_otp, context_id=req_id
        )
        if state.request_code:
            pod_entry.setdefault("boarding_otp_hashes", {})[state.request_code] = hash_otp_code(
                state.boarding_otp, context_id=state.request_code
            )
            pod_entry.setdefault("otp_created_at", {})[state.request_code] = now
            pod_entry.setdefault("otp_attempts", {})[state.request_code] = 0
        pod_entry.setdefault("boarding_otp_hashes", {})[state.boarding_otp] = hash_otp_code(
            state.boarding_otp, context_id=""
        )
        pod_entry.setdefault("boarding_otps", {})[state.boarding_otp] = req_id
        pod_entry.setdefault("otp_created_at", {})[req_id] = now
        pod_entry.setdefault("otp_attempts", {})[req_id] = 0

        if state.stage == "POOLING":
            pod_entry["confirmed_at"] = pod_entry.get("confirmed_at") or now
            p_entry["is_confirmed"] = True

        if state.share_token:
            SHARE_TOKENS[state.share_token] = (pod_entry["pod_id"], req_id)

    settings = get_settings()
    share_url = f"{settings.PUBLIC_BASE_URL.rstrip('/')}/t/{state.share_token}" if state.share_token else ""
    gross_pod_kobo = max(state.total_fare_kobo, state.unit_fare_kobo * 4)
    driver_net_kobo = int(round(gross_pod_kobo * 0.90))
    platform_fee_kobo = gross_pod_kobo - driver_net_kobo

    fallback_active = bool(state.xray_trace.get("fallback", True))
    fallback_banner = state.xray_trace.get("fallback_banner")
    traces_list = state.xray_trace.get("traces", [])

    return {
        "status": "ok",
        "fallback": fallback_active,
        "fallback_banner": fallback_banner,
        "traces": traces_list,
        "share_token": state.share_token,
        "share_url": share_url,
        "pane1_whatsapp": {
            "phone": "",
            "locale": state.locale,
            "stage": state.stage,
            "reply_text": state.last_reply_text,
            "buttons": state.last_buttons,
            "seats": state.seats,
            "request_code": state.request_code,
            "request_id": req_id,
            "boarding_otp": state.boarding_otp,
            "share_token": state.share_token,
            "share_url": share_url,
        },
        "pane2_xray_and_ledger": {
            "xray": state.xray_trace,
            "fallback": fallback_active,
            "fallback_banner": fallback_banner,
            "corridor_id": state.corridor_id or "BWR-DUT-WUS",
            "origin_name": state.origin_name,
            "destination_name": state.destination_name,
            "anchor_id": state.anchor_id,
            "anchor_name": state.anchor_name,
            "seats": state.seats,
            "unit_fare_naira": format_naira(state.unit_fare_kobo),
            "total_fare_naira": format_naira(state.total_fare_kobo),
            "pod_gross_naira": format_naira(gross_pod_kobo),
            "driver_net_90pct_naira": format_naira(driver_net_kobo),
            "platform_10pct_naira": format_naira(platform_fee_kobo),
            "agbero_fee_saved_naira": "₦1,250 (illustrative estimate)",
            "escrow_type": "Simulated escrow",
            "trial_balance_kobo": 0,
        },
        "pane3_driver": {
            "profile_type": "Demo driver profile",
            "pod_code": f"{driver_info['pod_code']} (Demo data)",
            "driver_name": f"{driver_info['full_name']} (Demo data)",
            "plate_number": f"{driver_info['plate_number']} (Demo data)",
            "vehicle_desc": driver_info["vehicle_desc"],
            "phone_mode": "SMARTPHONE_AND_2G_USSD",
            "ussd_shortcode": "*384*247#",
            "boarding_otp_expected": state.boarding_otp or "",
        },
    }
