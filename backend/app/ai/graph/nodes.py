"""LangGraph Conversational Nodes (`app/ai/graph/nodes.py` - Section 8.1)."""

from __future__ import annotations

import re
import time
from typing import Any

from app.ai.asr import transcribe_voice_note
from app.ai.extraction import (
    detect_language,
    extract_intent_and_slots,
    has_explicit_language_markers,
    is_neutral_confirmation,
)
from app.ai.graph.state import ConversationSessionState, DisambiguationOption
from app.ai.guard import check_input_safety
from app.ai.landmarks.resolver import resolve_landmark_mention, resolve_route_and_quote
from app.ai.llm import label_model
from app.ai.schemas import ExtractionOutput
from app.ai.templates import render_template
from app.core.ids import generate_boarding_otp, generate_short_code, generate_share_token, new_uuid7_str
from app.core.money import format_naira


def _format_disambiguation_list(options: list[DisambiguationOption]) -> str:
    lines = []
    for opt in options:
        lines.append(f"*{opt.index}.* {opt.canonical_name} ({opt.area})")
    return "\n".join(lines)


def _format_safe_anchor_name(raw_anchor_name: str, fallback_landmark: str) -> str:
    """Format an anchor name from anchors.csv using clean Safe Anchor wording."""
    cleaned = re.sub(
        r"\b(?:Filling\s+Station|Service\s+Forecourt|Forecourt)\b",
        "Safe Anchor",
        raw_anchor_name or "",
        flags=re.I,
    )
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    if not cleaned:
        return f"{fallback_landmark} Safe Anchor"
    if "safe anchor" not in cleaned.lower():
        cleaned = f"{cleaned} Safe Anchor"
    return cleaned


async def execute_conversation_turn(
    state: ConversationSessionState,
    *,
    message_text: str | None = None,
    audio_bytes: bytes | None = None,
    audio_filename: str = "voice_note.ogg",
    audio_fixture_id: str | None = None,
    pre_extracted: dict[str, Any] | None = None,
    is_peak: bool = False,
) -> ConversationSessionState:
    """Execute one full turn of the Along WhatsApp conversational state machine."""
    turn_start = time.perf_counter()
    state.turn_count += 1
    state.last_buttons = []

    traces: list[dict[str, Any]] = []
    any_fallback = False

    xray: dict[str, Any] = {
        "turn": state.turn_count,
        "prev_stage": state.stage,
        "asr": None,
        "guard": None,
        "extraction": None,
        "resolution": None,
        "traces": traces,
        "fallback": False,
        "fallback_banner": None,
    }

    # 1. ASR Node (if voice note payload provided directly)
    effective_text = (message_text or "").strip()
    effective_pre_extracted = pre_extracted
    if audio_bytes is not None:
        asr_res = await transcribe_voice_note(
            audio_bytes,
            filename=audio_filename,
            fixture_id=audio_fixture_id,
        )
        effective_text = asr_res.transcript
        if asr_res.detected_language in ("en", "pcm", "ha"):
            state.locale = asr_res.detected_language  # type: ignore[assignment]
        asr_trace = {
            "stage": "asr",
            "provider_label": asr_res.provider,
            "model_id": asr_res.model_used,
            "model_used": asr_res.model_used,
            "label": asr_res.label if asr_res.label != "none" else label_model(asr_res.model_used),
            "latency_ms": asr_res.latency_ms,
            "input_truncated": audio_filename[:60],
            "output_truncated": asr_res.transcript[:100],
            "status": "fallback" if asr_res.fallback else "ok",
            "fallback": asr_res.fallback,
        }
        traces.append(asr_trace)
        if asr_res.fallback:
            any_fallback = True
        xray["asr"] = asr_trace

        if asr_res.audio_unclear or not effective_text:
            state.last_reply_text = render_template("audio_unclear", state.locale)
            xray["next_stage"] = state.stage
            xray["fallback"] = any_fallback
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        if asr_res.extracted and effective_pre_extracted is None:
            effective_pre_extracted = asr_res.extracted

    # 2. Fast Rule-Based Safety Gate (< 2ms deterministic regex)
    rule_guard = check_input_safety(effective_text)
    if rule_guard.verdict == "SOS_TRIGGER":
        guard_trace = {
            "stage": "safety_guard",
            "provider_label": rule_guard.provider,
            "model_id": rule_guard.model_used,
            "label": "Deterministic safety gate",
            "llm_level": rule_guard.llm_level,
            "latency_ms": rule_guard.latency_ms,
            "input_truncated": effective_text[:100],
            "output_truncated": f"verdict={rule_guard.verdict}, reason={rule_guard.reason}",
            "status": "fallback" if rule_guard.fallback else "ok",
            "fallback": rule_guard.fallback,
        }
        traces.append(guard_trace)
        xray["guard"] = guard_trace
        # Match user language for SOS reply if explicit markers are present
        if has_explicit_language_markers(effective_text):
            state.locale = detect_language(effective_text)
        state.stage = "SOS_ACTIVE"
        state.last_reply_text = render_template("sos_triggered", state.locale)
        xray["next_stage"] = state.stage
        xray["fallback"] = any_fallback or rule_guard.fallback
        xray["fallback_banner"] = None
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    if rule_guard.verdict == "BLOCKED":
        guard_trace = {
            "stage": "safety_guard",
            "provider_label": rule_guard.provider,
            "model_id": rule_guard.model_used,
            "label": "Deterministic safety gate",
            "llm_level": rule_guard.llm_level,
            "latency_ms": rule_guard.latency_ms,
            "input_truncated": effective_text[:100],
            "output_truncated": f"verdict={rule_guard.verdict}, reason={rule_guard.reason}",
            "status": "fallback" if rule_guard.fallback else "ok",
            "fallback": rule_guard.fallback,
        }
        traces.append(guard_trace)
        xray["guard"] = guard_trace
        state.last_reply_text = render_template("blocked_message", state.locale)
        xray["next_stage"] = state.stage
        xray["fallback"] = any_fallback or rule_guard.fallback
        xray["fallback_banner"] = None
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    # 3. Check if user is replying to a numeric disambiguation prompt (1, 2, or 3)
    disambiguation_consumed = False
    extracted: ExtractionOutput | None = None

    if state.stage in ("DISAMBIGUATING_ORIGIN", "DISAMBIGUATING_DEST") and effective_text.strip() in ("1", "2", "3"):
        chosen_idx = int(effective_text.strip())
        chosen_opt = next((o for o in state.disambiguation_options if o.index == chosen_idx), None)
        if chosen_opt is not None:
            disambiguation_consumed = True
            if state.stage == "DISAMBIGUATING_ORIGIN":
                state.origin_mention = chosen_opt.canonical_name
                state.origin_landmark_id = chosen_opt.landmark_id
                state.origin_name = chosen_opt.canonical_name
                state.origin_zone_id = chosen_opt.zone_id
                state.origin_lat = chosen_opt.lat
                state.origin_lng = chosen_opt.lng
                state.origin_km_marker = chosen_opt.km_marker
                state.disambiguation_options = []
                if not state.destination_mention:
                    state.stage = "AWAITING_DESTINATION"
                    state.last_reply_text = render_template(
                        "ask_destination",
                        state.locale,
                        origin_name=state.origin_name,
                    )
                    xray["next_stage"] = state.stage
                    xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
                    state.xray_trace = xray
                    return state
            else:
                state.destination_mention = chosen_opt.canonical_name
                state.destination_landmark_id = chosen_opt.landmark_id
                state.destination_name = chosen_opt.canonical_name
                state.destination_zone_id = chosen_opt.zone_id
                state.destination_lat = chosen_opt.lat
                state.destination_lng = chosen_opt.lng
                state.destination_km_marker = chosen_opt.km_marker
                state.disambiguation_options = []

            extracted = ExtractionOutput(
                detected_locale=state.locale,
                intent="SELECT_OPTION",
                selected_option=chosen_idx,
                seat_count_requested=state.seats,
                confidence=1.0,
                reasoning_brief=f"Selected disambiguation option {chosen_idx}: {chosen_opt.canonical_name}",
                model_used="none",
            )
            xray["extraction"] = {
                "intent": "SELECT_OPTION",
                "selected_option": chosen_idx,
                "chosen_landmark": chosen_opt.canonical_name,
                "detected_locale": state.locale,
                "seats": state.seats,
            }

    if not disambiguation_consumed:
        # 4. Determine missing slot context for single-slot replies
        missing_context = None
        if state.stage in ("AWAITING_ORIGIN", "DISAMBIGUATING_ORIGIN"):
            missing_context = "origin"
        elif state.stage in ("AWAITING_DESTINATION", "DISAMBIGUATING_DEST"):
            missing_context = "destination"

        # 5. Multilingual Slot Extraction Node (Unified Gemini -> LLM -> deterministic fallback)
        extracted, ext_meta = await extract_intent_and_slots(
            effective_text,
            missing_slot_context=missing_context,  # type: ignore[arg-type]
            known_origin=state.origin_name or state.origin_mention,
            known_destination=state.destination_name or state.destination_mention,
            current_stage=state.stage,
            pre_extracted=effective_pre_extracted,
        )

        # Also handle LLM-parsed SELECT_OPTION (e.g. "option 1" / "number 2") during disambiguation
        if (
            state.stage in ("DISAMBIGUATING_ORIGIN", "DISAMBIGUATING_DEST")
            and extracted.intent == "SELECT_OPTION"
            and extracted.selected_option is not None
        ):
            chosen_opt = next(
                (o for o in state.disambiguation_options if o.index == extracted.selected_option),
                None,
            )
            if chosen_opt is not None:
                disambiguation_consumed = True
                if state.stage == "DISAMBIGUATING_ORIGIN":
                    state.origin_mention = chosen_opt.canonical_name
                    state.origin_landmark_id = chosen_opt.landmark_id
                    state.origin_name = chosen_opt.canonical_name
                    state.origin_zone_id = chosen_opt.zone_id
                    state.origin_lat = chosen_opt.lat
                    state.origin_lng = chosen_opt.lng
                    state.origin_km_marker = chosen_opt.km_marker
                    state.disambiguation_options = []
                    if not state.destination_mention:
                        state.stage = "AWAITING_DESTINATION"
                        state.last_reply_text = render_template(
                            "ask_destination",
                            state.locale,
                            origin_name=state.origin_name,
                        )
                        xray["next_stage"] = state.stage
                        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
                        state.xray_trace = xray
                        return state
                else:
                    state.destination_mention = chosen_opt.canonical_name
                    state.destination_landmark_id = chosen_opt.landmark_id
                    state.destination_name = chosen_opt.canonical_name
                    state.destination_zone_id = chosen_opt.zone_id
                    state.destination_lat = chosen_opt.lat
                    state.destination_lng = chosen_opt.lng
                    state.destination_km_marker = chosen_opt.km_marker
                    state.disambiguation_options = []

        is_short_slot = (
            len(effective_text.strip().split()) <= 3
            and not has_explicit_language_markers(effective_text)
        )
        if is_neutral_confirmation(effective_text) or (is_short_slot and state.locale):
            pass
        elif extracted.detected_locale in ("pcm", "ha", "en"):
            state.locale = extracted.detected_locale

        ext_fallback = bool(ext_meta.get("fallback", True))
        ext_model = str(ext_meta.get("model", "none"))
        ext_provider = str(ext_meta.get("provider", "local_fallback"))
        ext_latency = float(ext_meta.get("latency_ms", 0.0))
        ext_level = str(ext_meta.get("llm_level", "rule_based"))
        extraction_trace = {
            "stage": "extraction",
            "provider_label": ext_provider,
            "model_id": ext_model,
            "label": label_model(ext_model),
            "llm_level": ext_level,
            "latency_ms": ext_latency,
            "input_truncated": effective_text[:100],
            "output_truncated": f"intent={extracted.intent}, orig={extracted.origin_mention}, dest={extracted.destination_mention}, seats={extracted.seat_count_requested}",
            "status": "fallback" if ext_fallback else "ok",
            "fallback": ext_fallback,
        }
        traces.append(extraction_trace)
        if ext_fallback:
            any_fallback = True

        guard_trace = {
            "stage": "safety_guard",
            "provider_label": ext_provider,
            "model_id": ext_model,
            "label": label_model(ext_model),
            "llm_level": ext_level,
            "latency_ms": ext_latency,
            "input_truncated": effective_text[:100],
            "output_truncated": f"passed={extracted.safety_passed}, reason={extracted.safety_reason}",
            "status": "fallback" if ext_fallback else "ok",
            "fallback": ext_fallback,
        }
        traces.append(guard_trace)
        xray["guard"] = guard_trace

        if not extracted.safety_passed:
            state.last_reply_text = render_template("blocked_message", state.locale)
            xray["next_stage"] = state.stage
            xray["fallback"] = any_fallback or ext_fallback
            xray["fallback_banner"] = None
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        xray["extraction"] = {
            "intent": extracted.intent,
            "detected_locale": extracted.detected_locale,
            "origin_mention": extracted.origin_mention,
            "destination_mention": extracted.destination_mention,
            "origin_relational": extracted.origin_relational.model_dump() if extracted.origin_relational else None,
            "destination_relational": extracted.destination_relational.model_dump() if extracted.destination_relational else None,
            "seats": extracted.seat_count_requested,
            "seats_explicitly_mentioned": extracted.seats_explicitly_mentioned,
            "confidence": extracted.confidence,
            **ext_meta,
        }

        # 6. Handle global intents: REPORT_SOS, CANCEL_RIDE, CHECK_STATUS, RATE_RIDE, CONFIRM_YES, capacity > 4
        if extracted.intent == "REPORT_SOS":
            state.stage = "SOS_ACTIVE"
            state.last_reply_text = render_template("sos_triggered", state.locale)
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        if extracted.intent in ("CANCEL_RIDE", "CONFIRM_NO"):
            state.stage = "CANCELLED"
            state.origin_mention = None
            state.destination_mention = None
            state.last_reply_text = render_template("booking_cancelled", state.locale)
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        if extracted.intent == "CHECK_STATUS":
            state.last_reply_text = render_template(
                "status_update",
                state.locale,
                stage=state.stage,
                origin_name=state.origin_name or "Unset",
                dest_name=state.destination_name or "Unset",
                anchor_name=state.anchor_name or "Pending",
            )
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        if extracted.intent == "RATE_RIDE" and extracted.rating_stars is not None:
            state.stage = "COMPLETED"
            state.last_reply_text = render_template(
                "rating_recorded",
                state.locale,
                stars=extracted.rating_stars,
            )
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        # Enforce 4-seat maximum vehicle capacity cleanly before creating a quote
        if extracted.seat_count_requested > 4:
            state.last_reply_text = render_template(
                "capacity_exceeded",
                state.locale,
                requested_seats=extracted.seat_count_requested,
            )
            if state.stage == "IDLE":
                state.stage = "AWAITING_ORIGIN"
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        if extracted.intent == "CONFIRM_YES" and state.stage == "AWAITING_CONFIRMATION":
            state.stage = "POOLING"
            state.request_id = state.request_id or new_uuid7_str()
            state.request_code = state.request_code or generate_short_code("REQ")
            state.boarding_otp = state.boarding_otp or generate_boarding_otp()
            state.share_token = state.share_token or generate_share_token()
            corr = state.corridor_id or "BWR-DUT-WUS"
            from app.api.v1.demo_emulator import CORRIDOR_DRIVERS
            drv = CORRIDOR_DRIVERS.get(corr, CORRIDOR_DRIVERS["BWR-DUT-WUS"])
            state.last_reply_text = render_template(
                "pooling_started",
                state.locale,
                request_code=state.request_code,
                boarding_otp=state.boarding_otp,
                anchor_name=state.anchor_name or state.origin_name or "Safe Anchor Pickup",
                dest_name=state.destination_name or "Destination",
                total_fare_naira=format_naira(state.total_fare_kobo),
                seats=state.seats,
                current_seats=min(4, state.seats + 1),
                driver_name=drv["full_name"],
            )
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        # Handle off-topic questions without corrupting slots
        if (
            extracted.intent == "UNRELATED_QUESTION"
            and not extracted.origin_mention
            and not extracted.destination_mention
            and not extracted.origin_relational
            and not extracted.destination_relational
        ):
            if state.stage == "IDLE":
                state.stage = "AWAITING_ORIGIN"
            state.last_reply_text = render_template("unrelated_question", state.locale)
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        # 7. Merge newly extracted slots into session state (preserving mid-chat edits!)
        is_seat_only_edit = (
            state.stage == "AWAITING_CONFIRMATION"
            and (
                extracted.intent == "CHANGE_SEATS"
                or (
                    extracted.seats_explicitly_mentioned
                    and not extracted.origin_mention
                    and not extracted.destination_mention
                    and not extracted.origin_relational
                    and not extracted.destination_relational
                )
            )
        )
        is_dest_edit = (
            state.stage == "AWAITING_CONFIRMATION"
            and extracted.intent == "CHANGE_DESTINATION"
            and bool(extracted.destination_mention or extracted.destination_relational or extracted.origin_mention)
        )
        is_origin_edit = (
            state.stage == "AWAITING_CONFIRMATION"
            and extracted.intent == "CHANGE_ORIGIN"
            and bool(extracted.origin_mention or extracted.origin_relational or extracted.destination_mention)
        )

        if is_seat_only_edit:
            state.seats = max(1, min(4, extracted.seat_count_requested))
        elif is_dest_edit:
            new_dest = extracted.destination_mention or extracted.origin_mention
            if new_dest:
                state.destination_mention = new_dest
            if extracted.seats_explicitly_mentioned:
                state.seats = max(1, min(4, extracted.seat_count_requested))
        elif is_origin_edit:
            new_orig = extracted.origin_mention or extracted.destination_mention
            if new_orig:
                state.origin_mention = new_orig
            if extracted.seats_explicitly_mentioned:
                state.seats = max(1, min(4, extracted.seat_count_requested))
        elif not disambiguation_consumed:
            # If starting a brand new booking after a previous quote/pooling/completed turn, reset stale slots
            if extracted.intent == "BOOK_RIDE" and (
                state.stage in ("POOLING", "COMPLETED", "CANCELLED", "SOS_ACTIVE")
                or (extracted.origin_mention and extracted.destination_mention)
                or (extracted.origin_mention and extracted.destination_relational)
                or (extracted.origin_relational and extracted.destination_mention)
            ):
                state.origin_mention = None
                state.destination_mention = None
                state.origin_name = None
                state.destination_name = None
                state.boarding_otp = None
                state.share_token = None
                state.request_code = None
                state.turn_count = 1
                state.seats = max(1, min(4, extracted.seat_count_requested or 1))
            elif extracted.seats_explicitly_mentioned:
                state.seats = max(1, min(4, extracted.seat_count_requested))

            has_both_new = bool(
                (extracted.origin_mention or extracted.origin_relational)
                and (extracted.destination_mention or extracted.destination_relational)
            )
            if has_both_new:
                if extracted.origin_mention:
                    state.origin_mention = extracted.origin_mention
                if extracted.destination_mention:
                    state.destination_mention = extracted.destination_mention
            elif missing_context == "destination" and state.origin_mention:
                single_dest = extracted.destination_mention or extracted.origin_mention
                if single_dest:
                    state.destination_mention = single_dest
            elif missing_context == "origin" and state.destination_mention:
                single_orig = extracted.origin_mention or extracted.destination_mention
                if single_orig:
                    state.origin_mention = single_orig
            else:
                if extracted.origin_mention:
                    state.origin_mention = extracted.origin_mention
                if extracted.destination_mention:
                    state.destination_mention = extracted.destination_mention

    assert extracted is not None

    # 8. Check if both slots are empty
    if not state.origin_mention and not state.destination_mention and not extracted.origin_relational and not extracted.destination_relational:
        state.stage = "AWAITING_ORIGIN"
        key = "welcome_help" if extracted.intent == "FAQ_OR_HELP" else "ask_both_slots"
        state.last_reply_text = render_template(key, state.locale)
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    # 9. If origin is present but destination is missing, resolve origin first and ask for destination
    if (state.origin_mention or extracted.origin_relational) and not state.destination_mention and not extracted.destination_relational:
        orig_res = resolve_landmark_mention(
            state.origin_mention,
            relational=extracted.origin_relational,
        )
        if orig_res.status == "DISAMBIGUATE" and orig_res.candidates:
            state.stage = "DISAMBIGUATING_ORIGIN"
            state.disambiguation_options = [
                DisambiguationOption(
                    index=idx + 1,
                    landmark_id=c.landmark_id,
                    canonical_name=c.canonical_name,
                    corridor_id=c.corridor_id,
                    zone_id=c.zone_id,
                    area=c.area,
                    lat=c.lat,
                    lng=c.lng,
                    km_marker=c.km_marker,
                )
                for idx, c in enumerate(orig_res.candidates[:3])
            ]
            state.last_reply_text = render_template(
                "disambiguate_origin",
                state.locale,
                options_text=_format_disambiguation_list(state.disambiguation_options),
            )
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        if orig_res.best is not None:
            state.origin_landmark_id = orig_res.best.landmark_id
            state.origin_name = orig_res.best.canonical_name
            state.origin_zone_id = orig_res.best.zone_id
            state.origin_lat = orig_res.best.lat
            state.origin_lng = orig_res.best.lng
            state.origin_km_marker = orig_res.best.km_marker
            state.corridor_id = orig_res.best.corridor_id
            state.stage = "AWAITING_DESTINATION"
            state.last_reply_text = render_template(
                "ask_destination",
                state.locale,
                origin_name=state.origin_name,
            )
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state

        unknown_mention = state.origin_mention or ""
        state.origin_mention = None
        state.stage = "AWAITING_ORIGIN"
        if unknown_mention:
            state.last_reply_text = render_template("unknown_landmark", state.locale, mention=unknown_mention)
        else:
            state.last_reply_text = render_template("ask_origin", state.locale)
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    # 10. If destination is present but origin is missing, validate destination and ask for origin
    if (state.destination_mention or extracted.destination_relational) and not state.origin_mention and not extracted.origin_relational:
        dest_res = resolve_landmark_mention(
            state.destination_mention,
            relational=extracted.destination_relational,
        )
        if dest_res.status == "UNRESOLVED" and state.destination_mention:
            unknown_dest = state.destination_mention
            state.destination_mention = None
            state.stage = "AWAITING_ORIGIN"
            state.last_reply_text = render_template("unknown_landmark", state.locale, mention=unknown_dest)
            xray["next_stage"] = state.stage
            xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
            state.xray_trace = xray
            return state
        state.stage = "AWAITING_ORIGIN"
        state.last_reply_text = render_template("ask_origin", state.locale)
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    # 11. Both origin and destination are present -> Resolve full route, snap to Safe Anchor, and compute Fare Quote
    t_res_start = time.perf_counter()
    quote = resolve_route_and_quote(
        origin_mention=state.origin_mention,
        destination_mention=state.destination_mention,
        origin_relational=extracted.origin_relational,
        destination_relational=extracted.destination_relational,
        is_peak=is_peak,
    )
    res_latency_ms = round((time.perf_counter() - t_res_start) * 1000.0, 2)

    res_trace = {
        "stage": "landmark_resolution",
        "provider_label": "local_vector_index",
        "model_id": "character_ngram_hashing",
        "label": "Character N-gram + FAISS",
        "latency_ms": res_latency_ms,
        "input_truncated": f"orig={state.origin_mention}, dest={state.destination_mention}"[:100],
        "output_truncated": f"corridor={quote.corridor_id}, status={quote.status}"[:100],
        "status": "ok",
        "fallback": False,
    }
    traces.append(res_trace)

    xray["resolution"] = {
        "status": quote.status,
        "corridor_id": quote.corridor_id,
        "direction": quote.direction,
        "origin_best": quote.origin.best.canonical_name if quote.origin.best else None,
        "origin_score": quote.origin.best.final_score if quote.origin.best else 0.0,
        "origin_scores": {
            "cosine_score": round(quote.origin.best.cosine_score, 4),
            "jaro_winkler_score": round(quote.origin.best.jaro_winkler_score, 4),
            "popularity_score": round(quote.origin.best.popularity_score, 4),
            "final_score": round(quote.origin.best.final_score, 4),
        } if quote.origin.best else None,
        "destination_best": quote.destination.best.canonical_name if quote.destination.best else None,
        "destination_score": quote.destination.best.final_score if quote.destination.best else 0.0,
        "destination_scores": {
            "cosine_score": round(quote.destination.best.cosine_score, 4),
            "jaro_winkler_score": round(quote.destination.best.jaro_winkler_score, 4),
            "popularity_score": round(quote.destination.best.popularity_score, 4),
            "final_score": round(quote.destination.best.final_score, 4),
        } if quote.destination.best else None,
        "anchor_id": quote.anchor_snap.anchor.id if (quote.anchor_snap and quote.anchor_snap.anchor) else None,
        "anchor_name": quote.anchor_snap.anchor.name if (quote.anchor_snap and quote.anchor_snap.anchor) else None,
        "active_fare_kobo": quote.active_fare_kobo,
    }

    if quote.status == "SHORT_TRIP":
        state.stage = "AWAITING_DESTINATION"
        state.destination_mention = None
        state.last_reply_text = render_template(
            "short_trip_rejected",
            state.locale,
            origin_name=quote.origin.best.canonical_name if quote.origin.best else "Origin",
            dest_name=quote.destination.best.canonical_name if quote.destination.best else "Destination",
        )
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    if quote.status == "DISAMBIGUATE_ORIGIN" and quote.origin.candidates:
        state.stage = "DISAMBIGUATING_ORIGIN"
        state.disambiguation_options = [
            DisambiguationOption(
                index=idx + 1,
                landmark_id=c.landmark_id,
                canonical_name=c.canonical_name,
                corridor_id=c.corridor_id,
                zone_id=c.zone_id,
                area=c.area,
                lat=c.lat,
                lng=c.lng,
                km_marker=c.km_marker,
            )
            for idx, c in enumerate(quote.origin.candidates[:3])
        ]
        state.last_reply_text = render_template(
            "disambiguate_origin",
            state.locale,
            options_text=_format_disambiguation_list(state.disambiguation_options),
        )
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    if quote.status == "DISAMBIGUATE_DEST" and quote.destination.candidates:
        state.stage = "DISAMBIGUATING_DEST"
        state.disambiguation_options = [
            DisambiguationOption(
                index=idx + 1,
                landmark_id=c.landmark_id,
                canonical_name=c.canonical_name,
                corridor_id=c.corridor_id,
                zone_id=c.zone_id,
                area=c.area,
                lat=c.lat,
                lng=c.lng,
                km_marker=c.km_marker,
            )
            for idx, c in enumerate(quote.destination.candidates[:3])
        ]
        state.last_reply_text = render_template(
            "disambiguate_destination",
            state.locale,
            options_text=_format_disambiguation_list(state.disambiguation_options),
        )
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    if quote.origin.best is None:
        unknown_orig = state.origin_mention or ""
        state.origin_mention = None
        state.stage = "AWAITING_ORIGIN"
        if unknown_orig:
            state.last_reply_text = render_template("unknown_landmark", state.locale, mention=unknown_orig)
        else:
            state.last_reply_text = render_template("ask_origin", state.locale)
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    if quote.destination.best is None:
        unknown_dest = state.destination_mention or ""
        state.destination_mention = None
        state.stage = "AWAITING_DESTINATION"
        state.origin_name = quote.origin.best.canonical_name
        if unknown_dest:
            state.last_reply_text = render_template("unknown_landmark", state.locale, mention=unknown_dest)
        else:
            state.last_reply_text = render_template(
                "ask_destination",
                state.locale,
                origin_name=state.origin_name,
            )
        xray["next_stage"] = state.stage
        xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
        state.xray_trace = xray
        return state

    # 12. Route & Safe Anchor Quote is complete! Populate session state and present quote
    orig_lmk = quote.origin.best
    dest_lmk = quote.destination.best
    state.corridor_id = quote.corridor_id
    state.direction = quote.direction
    state.origin_landmark_id = orig_lmk.landmark_id
    state.origin_name = orig_lmk.canonical_name
    state.origin_zone_id = orig_lmk.zone_id
    state.origin_lat = orig_lmk.lat
    state.origin_lng = orig_lmk.lng
    state.origin_km_marker = orig_lmk.km_marker

    state.destination_landmark_id = dest_lmk.landmark_id
    state.destination_name = dest_lmk.canonical_name
    state.destination_zone_id = dest_lmk.zone_id
    state.destination_lat = dest_lmk.lat
    state.destination_lng = dest_lmk.lng
    state.destination_km_marker = dest_lmk.km_marker

    if (
        quote.anchor_snap
        and quote.anchor_snap.anchor
        and quote.anchor_snap.status == "SNAPPED"
        and quote.anchor_snap.distance_m <= 2500.0
    ):
        state.anchor_id = quote.anchor_snap.anchor.id
        state.anchor_name = _format_safe_anchor_name(
            quote.anchor_snap.anchor.name,
            orig_lmk.canonical_name,
        )
        state.anchor_lat = quote.anchor_snap.anchor.lat
        state.anchor_lng = quote.anchor_snap.anchor.lng
    else:
        state.anchor_id = f"ANC-{orig_lmk.landmark_id}"
        state.anchor_name = f"{orig_lmk.canonical_name} Safe Anchor"
        state.anchor_lat = orig_lmk.lat
        state.anchor_lng = orig_lmk.lng

    state.unit_fare_kobo = quote.active_fare_kobo
    state.total_fare_kobo = quote.active_fare_kobo * state.seats
    state.savings_pct = quote.savings_pct
    state.stage = "AWAITING_CONFIRMATION"
    state.request_id = state.request_id or new_uuid7_str()
    state.request_code = state.request_code or generate_short_code("REQ")
    state.boarding_otp = state.boarding_otp or generate_boarding_otp()
    state.share_token = state.share_token or generate_share_token()

    state.last_reply_text = render_template(
        "quote_ready",
        state.locale,
        corridor_id=state.corridor_id,
        anchor_name=state.anchor_name,
        origin_name=state.origin_name,
        dest_name=state.destination_name,
        seats=state.seats,
        unit_fare_naira=format_naira(state.unit_fare_kobo),
        savings_pct=state.savings_pct,
        total_fare_naira=format_naira(state.total_fare_kobo),
    )
    state.last_buttons = [
        {"id": "CONFIRM_YES", "title": "YES, Lock Seat"},
        {"id": "CANCEL_RIDE", "title": "Cancel"},
    ]

    xray["next_stage"] = state.stage
    xray["fallback"] = any_fallback
    xray["fallback_banner"] = None
    xray["total_turn_ms"] = round((time.perf_counter() - turn_start) * 1000.0, 2)
    state.xray_trace = xray

    return state
