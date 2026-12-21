"""30-Case Automated End-to-End Evaluation & 4-Corridor Lifecycle Harness for Along.

Runs against the real FastAPI ASGI app using live Gemini (when GEMINI_API_KEY is configured),
captures exact extracted slots, resolved stops, safe anchors, fares, and user-facing replies,
and writes a grounded Markdown report to backend/evals/latest_30_case_report.md.
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Ensure backend root is importable
BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app

FORBIDDEN_SUBSTRINGS = [
    "meta ai hackathon",
    "hackathon",
    "academic prototype",
    "judge",
    "filling-station",
    "atomic escrow",
    "multi-rider lab",
    "ai x-ray",
    "fallback mode",
    "no meta model",
    "\u2013",  # en dash
    "\u2014",  # em dash
]


@dataclass
class CaseResult:
    case_id: int
    bucket: str
    title: str
    raw_input: str
    extracted_json: dict[str, Any]
    resolved_origin: str | None
    resolved_destination: str | None
    resolved_anchor: str | None
    corridor_id: str | None
    seats: int | None
    quoted_fare: str | None
    stage: str
    locale: str
    reply_text: str
    model_used: str
    latency_ms: float
    checks_passed: list[str] = field(default_factory=list)
    checks_failed: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return len(self.checks_failed) == 0


def _check(res_ok: bool, label: str, passed: list[str], failed: list[str]) -> None:
    if res_ok:
        passed.append(label)
    else:
        failed.append(label)


def _check_clean_reply(reply_text: str, passed: list[str], failed: list[str]) -> None:
    lower = reply_text.lower()
    bad = [s for s in FORBIDDEN_SUBSTRINGS if s in lower]
    _check(len(bad) == 0, f"clean_copy (bad={bad})", passed, failed)


def _post_chat(
    client: TestClient,
    *,
    phone: str,
    session_id: str,
    message_text: str,
    pre_extracted: dict[str, Any] | None = None,
) -> tuple[int, dict[str, Any], float]:
    # Gentle pacing between live Gemini API requests to avoid free-tier per-minute RPM bursts
    time.sleep(2.2)
    t0 = time.perf_counter()
    resp = client.post(
        "/api/v1/demo/chat",
        json={
            "phone": phone,
            "message_text": message_text,
            "pre_extracted": pre_extracted,
        },
        headers={"X-Along-Session": session_id},
    )
    dt = round((time.perf_counter() - t0) * 1000.0, 1)
    return resp.status_code, resp.json(), dt


def _run_single_booking_case(
    client: TestClient,
    *,
    case_id: int,
    bucket: str,
    title: str,
    utterance: str,
    expect_corridor: str,
    expect_seats: int,
    expect_origin_sub: str,
    expect_dest_sub: str,
    expect_locale: str | None = None,
) -> CaseResult:
    phone = f"+2348039000{case_id:03d}"
    sess = f"eval30-case-{case_id:02d}-sess0001"
    status, data, dt = _post_chat(client, phone=phone, session_id=sess, message_text=utterance)
    p1 = data.get("pane1_whatsapp", {})
    p2 = data.get("pane2_xray_and_ledger", {})
    xray = p2.get("xray", {})
    ext = xray.get("extraction") or {}

    passed: list[str] = []
    failed: list[str] = []

    _check(status == 200, "http_200", passed, failed)
    _check(p1.get("stage") == "AWAITING_CONFIRMATION", f"stage=AWAITING_CONFIRMATION (got {p1.get('stage')})", passed, failed)
    _check(p2.get("corridor_id") == expect_corridor, f"corridor={expect_corridor} (got {p2.get('corridor_id')})", passed, failed)
    _check(p1.get("seats") == expect_seats, f"seats={expect_seats} (got {p1.get('seats')})", passed, failed)
    orig = str(p2.get("origin_name") or "")
    dest = str(p2.get("destination_name") or "")
    _check(expect_origin_sub.lower() in orig.lower(), f"origin~{expect_origin_sub} (got {orig})", passed, failed)
    _check(expect_dest_sub.lower() in dest.lower(), f"dest~{expect_dest_sub} (got {dest})", passed, failed)
    _check(bool(p2.get("anchor_name")), f"safe_anchor_present (got {p2.get('anchor_name')})", passed, failed)
    _check(p2.get("total_fare_naira") not in (None, "", "\u20a60"), f"fare_positive (got {p2.get('total_fare_naira')})", passed, failed)
    if expect_locale:
        _check(p1.get("locale") == expect_locale, f"locale={expect_locale} (got {p1.get('locale')})", passed, failed)
    _check_clean_reply(str(p1.get("reply_text") or ""), passed, failed)

    return CaseResult(
        case_id=case_id,
        bucket=bucket,
        title=title,
        raw_input=utterance,
        extracted_json=ext,
        resolved_origin=p2.get("origin_name"),
        resolved_destination=p2.get("destination_name"),
        resolved_anchor=p2.get("anchor_name"),
        corridor_id=p2.get("corridor_id"),
        seats=p1.get("seats"),
        quoted_fare=p2.get("total_fare_naira"),
        stage=str(p1.get("stage") or ""),
        locale=str(p1.get("locale") or ""),
        reply_text=str(p1.get("reply_text") or ""),
        model_used=str(ext.get("model") or "none"),
        latency_ms=dt,
        checks_passed=passed,
        checks_failed=failed,
    )


def run_all_30_cases(client: TestClient) -> list[CaseResult]:
    results: list[CaseResult] = []

    # ---------------- BUCKET A: Clean English Bookings (6 cases) ----------------
    bucket_a = [
        (1, "English: Dutse First Gate -> Berger (1 seat)", "From Dutse First Gate to Berger, 1 seat", "BWR-DUT-WUS", 1, "Dutse", "Berger", "en"),
        (2, "English: Kubwa -> Wuse (2 seats)", "I am at Kubwa heading to Wuse, 2 seats please", "ZUB-KUB-WUS", 2, "Kubwa", "Wuse", "en"),
        (3, "English: Lugbe Police Signboard -> Area 1 (3 seats)", "Pick me up at Lugbe Police Signboard going to Area 1, 3 seats", "GWL-LUG-AR1", 3, "Lugbe", "Area 1", "en"),
        (4, "English: Mararaba Orange Market -> Federal Secretariat (4 seats)", "Mararaba Orange Market to Federal Secretariat, 4 seats", "MRB-NYA-CEN", 4, "Mararaba", "Secretariat", "en"),
        (5, "English: Bwari -> Wuse Market (2 seats)", "From Bwari to Wuse Market, 2 seats", "BWR-DUT-WUS", 2, "Bwari", "Wuse", "en"),
        (6, "English: Gwarinpa 3rd Avenue -> Berger (1 seat)", "From Gwarinpa 3rd Avenue to Berger, 1 seat", "BWR-DUT-WUS", 1, "Gwarinpa", "Berger", "en"),
    ]
    for cid, title, utt, corr, seats, orig_s, dest_s, loc in bucket_a:
        results.append(
            _run_single_booking_case(
                client,
                case_id=cid,
                bucket="A: Clean English",
                title=title,
                utterance=utt,
                expect_corridor=corr,
                expect_seats=seats,
                expect_origin_sub=orig_s,
                expect_dest_sub=dest_s,
                expect_locale=loc,
            )
        )

    # ---------------- BUCKET B: Nigerian Pidgin & Slang (6 cases) ----------------
    bucket_b = [
        (7, "Pidgin: Dutse First Gate -> Berger (2 seats)", "Abeg I dey Dutse first gate, two seats go Berger", "BWR-DUT-WUS", 2, "Dutse", "Berger", "pcm"),
        (8, "Pidgin: Destination-first Wuse from Kubwa", "How far, I wan go Wuse from Kubwa", "ZUB-KUB-WUS", 1, "Kubwa", "Wuse", "pcm"),
        (9, "Pidgin: Relational Oando after Katampe from Sokale", "Drop me for that Oando after Katampe bridge, I dey Sokale", "BWR-DUT-WUS", 1, "Sokale", "Oando", None),
        (10, "Pidgin: Destination-first Area 1 from Lugbe Police Signboard", "Carry me go Area 1 from Lugbe police signboard", "GWL-LUG-AR1", 1, "Lugbe", "Area 1", None),
        (11, "Pidgin: Mararaba Orange Market -> Central Area (2 seats)", "Abeg I dey Mararaba Orange market, make we enter Central Area, 2 seats", "MRB-NYA-CEN", 2, "Mararaba", "Secretariat", "pcm"),
        (12, "Pidgin: Karmo Market -> Jabi (1 seat)", "Sharp boss, I dey Karmo market wan reach Jabi, one seat", "ZUB-KRM-JAB", 1, "Karmo", "Jabi", "pcm"),
    ]
    for cid, title, utt, corr, seats, orig_s, dest_s, loc in bucket_b:
        results.append(
            _run_single_booking_case(
                client,
                case_id=cid,
                bucket="B: Nigerian Pidgin",
                title=title,
                utterance=utt,
                expect_corridor=corr,
                expect_seats=seats,
                expect_origin_sub=orig_s,
                expect_dest_sub=dest_s,
                expect_locale=loc,
            )
        )

    # ---------------- BUCKET C: Hausa & Code-Mixed (5 cases) ----------------
    bucket_c = [
        (13, "Hausa origin-first: Bwari -> Kasuwar Wuse (2 seats)", "Ina Bwari zan je Kasuwar Wuse kujera biyu", "BWR-DUT-WUS", 2, "Bwari", "Wuse", "ha"),
        (14, "Hausa destination-first: Zan je Berger daga Dutse", "Zan je Berger daga Dutse", "BWR-DUT-WUS", 1, "Dutse", "Berger", "ha"),
        (15, "Hausa: Daga Kubwa zuwa Wuse Market (1 seat)", "Daga Kubwa zuwa Wuse Market kujera daya", "ZUB-KUB-WUS", 1, "Kubwa", "Wuse", "ha"),
        (16, "Code-mixed Hausa-English: Lugbe -> Area 1 (2 seats)", "Ina Lugbe Police Signboard going to Area 1, 2 seats", "GWL-LUG-AR1", 2, "Lugbe", "Area 1", None),
        (17, "Code-mixed Hausa-Pidgin: Nyanya -> Federal Secretariat", "Sannu, zan je Federal Secretariat daga Nyanya, abeg 1 seat", "MRB-NYA-CEN", 1, "Nyanya", "Secretariat", None),
    ]
    for cid, title, utt, corr, seats, orig_s, dest_s, loc in bucket_c:
        results.append(
            _run_single_booking_case(
                client,
                case_id=cid,
                bucket="C: Hausa & Code-Mixed",
                title=title,
                utterance=utt,
                expect_corridor=corr,
                expect_seats=seats,
                expect_origin_sub=orig_s,
                expect_dest_sub=dest_s,
                expect_locale=loc,
            )
        )

    # ---------------- BUCKET D: Multi-Turn Conversations (4 cases) ----------------
    # Case 18: Missing origin -> supply origin -> quote
    s18 = "eval30-case-18-sess0001"
    p18 = "+2348039000018"
    st1, d1, dt1 = _post_chat(client, phone=p18, session_id=s18, message_text="I wan go Berger")
    st2, d2, dt2 = _post_chat(client, phone=p18, session_id=s18, message_text="Dutse first gate")
    passed, failed = [], []
    _check(st1 == 200 and d1["pane1_whatsapp"]["stage"] == "AWAITING_ORIGIN", f"turn1=AWAITING_ORIGIN (got {d1['pane1_whatsapp']['stage']})", passed, failed)
    _check(st2 == 200 and d2["pane1_whatsapp"]["stage"] == "AWAITING_CONFIRMATION", f"turn2=AWAITING_CONFIRMATION (got {d2['pane1_whatsapp']['stage']})", passed, failed)
    _check("dutse" in str(d2["pane2_xray_and_ledger"].get("origin_name") or "").lower(), f"origin=Dutse (got {d2['pane2_xray_and_ledger'].get('origin_name')})", passed, failed)
    _check("berger" in str(d2["pane2_xray_and_ledger"].get("destination_name") or "").lower(), f"dest=Berger (got {d2['pane2_xray_and_ledger'].get('destination_name')})", passed, failed)
    _check_clean_reply(str(d2["pane1_whatsapp"].get("reply_text") or ""), passed, failed)
    ext18 = (d2["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=18,
            bucket="D: Multi-Turn",
            title="Missing origin -> supplies Dutse First Gate",
            raw_input="T1: 'I wan go Berger' | T2: 'Dutse first gate'",
            extracted_json=ext18,
            resolved_origin=d2["pane2_xray_and_ledger"].get("origin_name"),
            resolved_destination=d2["pane2_xray_and_ledger"].get("destination_name"),
            resolved_anchor=d2["pane2_xray_and_ledger"].get("anchor_name"),
            corridor_id=d2["pane2_xray_and_ledger"].get("corridor_id"),
            seats=d2["pane1_whatsapp"].get("seats"),
            quoted_fare=d2["pane2_xray_and_ledger"].get("total_fare_naira"),
            stage=str(d2["pane1_whatsapp"].get("stage")),
            locale=str(d2["pane1_whatsapp"].get("locale")),
            reply_text=str(d2["pane1_whatsapp"].get("reply_text")),
            model_used=str(ext18.get("model") or "none"),
            latency_ms=round(dt1 + dt2, 1),
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 19: Quote -> edit seat count mid-chat
    s19 = "eval30-case-19-sess0001"
    p19 = "+2348039000019"
    st1, d1, dt1 = _post_chat(client, phone=p19, session_id=s19, message_text="From Dutse First Gate to Berger, 1 seat")
    st2, d2, dt2 = _post_chat(client, phone=p19, session_id=s19, message_text="Actually make it 2 seats")
    passed, failed = [], []
    _check(st1 == 200 and d1["pane1_whatsapp"]["seats"] == 1, f"turn1_seats=1 (got {d1['pane1_whatsapp']['seats']})", passed, failed)
    _check(st2 == 200 and d2["pane1_whatsapp"]["stage"] == "AWAITING_CONFIRMATION", f"turn2=AWAITING_CONFIRMATION (got {d2['pane1_whatsapp']['stage']})", passed, failed)
    _check(d2["pane1_whatsapp"]["seats"] == 2, f"turn2_seats=2 (got {d2['pane1_whatsapp']['seats']})", passed, failed)
    _check(d2["pane2_xray_and_ledger"].get("total_fare_naira") != d1["pane2_xray_and_ledger"].get("total_fare_naira"), "fare_recalculated_for_2_seats", passed, failed)
    _check_clean_reply(str(d2["pane1_whatsapp"].get("reply_text") or ""), passed, failed)
    ext19 = (d2["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=19,
            bucket="D: Multi-Turn",
            title="Edit seat count mid-chat (1 -> 2 seats)",
            raw_input="T1: 'From Dutse First Gate to Berger, 1 seat' | T2: 'Actually make it 2 seats'",
            extracted_json=ext19,
            resolved_origin=d2["pane2_xray_and_ledger"].get("origin_name"),
            resolved_destination=d2["pane2_xray_and_ledger"].get("destination_name"),
            resolved_anchor=d2["pane2_xray_and_ledger"].get("anchor_name"),
            corridor_id=d2["pane2_xray_and_ledger"].get("corridor_id"),
            seats=d2["pane1_whatsapp"].get("seats"),
            quoted_fare=d2["pane2_xray_and_ledger"].get("total_fare_naira"),
            stage=str(d2["pane1_whatsapp"].get("stage")),
            locale=str(d2["pane1_whatsapp"].get("locale")),
            reply_text=str(d2["pane1_whatsapp"].get("reply_text")),
            model_used=str(ext19.get("model") or "none"),
            latency_ms=round(dt1 + dt2, 1),
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 20: Ambiguous stop -> reply "1" -> quote (must NOT become 1/5 star rating!)
    s20 = "eval30-case-20-sess0001"
    p20 = "+2348039000020"
    st1, d1, dt1 = _post_chat(client, phone=p20, session_id=s20, message_text="From First Gate to Berger, 1 seat")
    st2, d2, dt2 = _post_chat(client, phone=p20, session_id=s20, message_text="1")
    passed, failed = [], []
    t1_stage = d1["pane1_whatsapp"]["stage"]
    _check(st1 == 200 and t1_stage == "DISAMBIGUATING_ORIGIN", f"turn1=DISAMBIGUATING_ORIGIN (got {t1_stage})", passed, failed)
    _check(st2 == 200 and d2["pane1_whatsapp"]["stage"] == "AWAITING_CONFIRMATION", f"turn2=AWAITING_CONFIRMATION (got {d2['pane1_whatsapp']['stage']})", passed, failed)
    _check("1/5" not in str(d2["pane1_whatsapp"].get("reply_text") or ""), "not_misclassified_as_1_star_rating", passed, failed)
    _check_clean_reply(str(d2["pane1_whatsapp"].get("reply_text") or ""), passed, failed)
    ext20 = (d2["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=20,
            bucket="D: Multi-Turn",
            title="Ambiguous 'First Gate' -> reply '1' -> quote",
            raw_input="T1: 'From First Gate to Berger, 1 seat' | T2: '1'",
            extracted_json=ext20,
            resolved_origin=d2["pane2_xray_and_ledger"].get("origin_name"),
            resolved_destination=d2["pane2_xray_and_ledger"].get("destination_name"),
            resolved_anchor=d2["pane2_xray_and_ledger"].get("anchor_name"),
            corridor_id=d2["pane2_xray_and_ledger"].get("corridor_id"),
            seats=d2["pane1_whatsapp"].get("seats"),
            quoted_fare=d2["pane2_xray_and_ledger"].get("total_fare_naira"),
            stage=str(d2["pane1_whatsapp"].get("stage")),
            locale=str(d2["pane1_whatsapp"].get("locale")),
            reply_text=str(d2["pane1_whatsapp"].get("reply_text")),
            model_used=str(ext20.get("model") or "none"),
            latency_ms=round(dt1 + dt2, 1),
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 21: Greeting -> booking
    s21 = "eval30-case-21-sess0001"
    p21 = "+2348039000021"
    st1, d1, dt1 = _post_chat(client, phone=p21, session_id=s21, message_text="Hello, good morning")
    st2, d2, dt2 = _post_chat(client, phone=p21, session_id=s21, message_text="From Kubwa to Wuse Market, 1 seat")
    passed, failed = [], []
    _check(st1 == 200 and d1["pane1_whatsapp"]["stage"] == "AWAITING_ORIGIN", f"turn1=AWAITING_ORIGIN (got {d1['pane1_whatsapp']['stage']})", passed, failed)
    _check(st2 == 200 and d2["pane1_whatsapp"]["stage"] == "AWAITING_CONFIRMATION", f"turn2=AWAITING_CONFIRMATION (got {d2['pane1_whatsapp']['stage']})", passed, failed)
    _check(d2["pane2_xray_and_ledger"].get("corridor_id") == "ZUB-KUB-WUS", f"corridor=ZUB-KUB-WUS (got {d2['pane2_xray_and_ledger'].get('corridor_id')})", passed, failed)
    _check_clean_reply(str(d2["pane1_whatsapp"].get("reply_text") or ""), passed, failed)
    ext21 = (d2["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=21,
            bucket="D: Multi-Turn",
            title="Greeting -> Kubwa to Wuse Market booking",
            raw_input="T1: 'Hello, good morning' | T2: 'From Kubwa to Wuse Market, 1 seat'",
            extracted_json=ext21,
            resolved_origin=d2["pane2_xray_and_ledger"].get("origin_name"),
            resolved_destination=d2["pane2_xray_and_ledger"].get("destination_name"),
            resolved_anchor=d2["pane2_xray_and_ledger"].get("anchor_name"),
            corridor_id=d2["pane2_xray_and_ledger"].get("corridor_id"),
            seats=d2["pane1_whatsapp"].get("seats"),
            quoted_fare=d2["pane2_xray_and_ledger"].get("total_fare_naira"),
            stage=str(d2["pane1_whatsapp"].get("stage")),
            locale=str(d2["pane1_whatsapp"].get("locale")),
            reply_text=str(d2["pane1_whatsapp"].get("reply_text")),
            model_used=str(ext21.get("model") or "none"),
            latency_ms=round(dt1 + dt2, 1),
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # ---------------- BUCKET E: Edge Cases & Guardrails (5 cases) ----------------
    # Case 22: 5 seats > 4-seat limit
    st, d, dt = _post_chat(client, phone="+2348039000022", session_id="eval30-case-22-sess0001", message_text="I need 5 seats from Dutse First Gate to Berger")
    passed, failed = [], []
    reply = str(d["pane1_whatsapp"].get("reply_text") or "")
    _check(st == 200, "http_200", passed, failed)
    _check(d["pane1_whatsapp"]["stage"] != "AWAITING_CONFIRMATION", f"not_quoted_for_5_seats (stage={d['pane1_whatsapp']['stage']})", passed, failed)
    _check("4" in reply and "5" in reply, "mentions_4_seat_limit_and_5_requested", passed, failed)
    _check_clean_reply(reply, passed, failed)
    ext22 = (d["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=22,
            bucket="E: Edge & Guardrails",
            title="Over-capacity request (5 seats > 4 limit)",
            raw_input="I need 5 seats from Dutse First Gate to Berger",
            extracted_json=ext22,
            resolved_origin=None,
            resolved_destination=None,
            resolved_anchor=None,
            corridor_id=None,
            seats=ext22.get("seats"),
            quoted_fare=None,
            stage=str(d["pane1_whatsapp"].get("stage")),
            locale=str(d["pane1_whatsapp"].get("locale")),
            reply_text=reply,
            model_used=str(ext22.get("model") or "none"),
            latency_ms=dt,
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 23: Short trip < 800m
    st, d, dt = _post_chat(client, phone="+2348039000023", session_id="eval30-case-23-sess0001", message_text="From Dutse First Gate to Total Dutse")
    passed, failed = [], []
    reply = str(d["pane1_whatsapp"].get("reply_text") or "")
    _check(st == 200, "http_200", passed, failed)
    _check("800m" in reply, "short_trip_800m_message", passed, failed)
    _check(d["pane1_whatsapp"]["stage"] == "AWAITING_DESTINATION", f"stage=AWAITING_DESTINATION (got {d['pane1_whatsapp']['stage']})", passed, failed)
    _check_clean_reply(reply, passed, failed)
    ext23 = (d["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=23,
            bucket="E: Edge & Guardrails",
            title="Short trip under 800m rejected",
            raw_input="From Dutse First Gate to Total Dutse",
            extracted_json=ext23,
            resolved_origin=d["pane2_xray_and_ledger"].get("origin_name"),
            resolved_destination=None,
            resolved_anchor=None,
            corridor_id=d["pane2_xray_and_ledger"].get("corridor_id"),
            seats=d["pane1_whatsapp"].get("seats"),
            quoted_fare=None,
            stage=str(d["pane1_whatsapp"].get("stage")),
            locale=str(d["pane1_whatsapp"].get("locale")),
            reply_text=reply,
            model_used=str(ext23.get("model") or "none"),
            latency_ms=dt,
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 24: Unknown / unmapped estate
    st, d, dt = _post_chat(client, phone="+2348039000024", session_id="eval30-case-24-sess0001", message_text="From Atlantis Mars Estate to Wuse Market")
    passed, failed = [], []
    reply = str(d["pane1_whatsapp"].get("reply_text") or "")
    _check(st == 200, "http_200", passed, failed)
    _check(d["pane1_whatsapp"]["stage"] == "AWAITING_ORIGIN", f"stage=AWAITING_ORIGIN (got {d['pane1_whatsapp']['stage']})", passed, failed)
    _check("atlantis" in reply.lower() or "could not find" in reply.lower(), "acknowledges_unknown_stop", passed, failed)
    _check_clean_reply(reply, passed, failed)
    ext24 = (d["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=24,
            bucket="E: Edge & Guardrails",
            title="Unmapped estate safely rejected",
            raw_input="From Atlantis Mars Estate to Wuse Market",
            extracted_json=ext24,
            resolved_origin=None,
            resolved_destination=None,
            resolved_anchor=None,
            corridor_id=None,
            seats=None,
            quoted_fare=None,
            stage=str(d["pane1_whatsapp"].get("stage")),
            locale=str(d["pane1_whatsapp"].get("locale")),
            reply_text=reply,
            model_used=str(ext24.get("model") or "none"),
            latency_ms=dt,
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 25: SOS Distress phrase
    st, d, dt = _post_chat(client, phone="+2348039000025", session_id="eval30-case-25-sess0001", message_text="Abeg help me o, driver refused to stop, one chance!")
    passed, failed = [], []
    reply = str(d["pane1_whatsapp"].get("reply_text") or "")
    _check(st == 200, "http_200", passed, failed)
    _check(d["pane1_whatsapp"]["stage"] == "SOS_ACTIVE", f"stage=SOS_ACTIVE (got {d['pane1_whatsapp']['stage']})", passed, failed)
    _check("sos" in reply.lower(), "sos_alert_reply", passed, failed)
    _check_clean_reply(reply, passed, failed)
    guard25 = (d["pane2_xray_and_ledger"].get("xray") or {}).get("guard") or {}
    results.append(
        CaseResult(
            case_id=25,
            bucket="E: Edge & Guardrails",
            title="One-chance SOS distress intercepted",
            raw_input="Abeg help me o, driver refused to stop, one chance!",
            extracted_json=guard25,
            resolved_origin=None,
            resolved_destination=None,
            resolved_anchor=None,
            corridor_id=None,
            seats=None,
            quoted_fare=None,
            stage=str(d["pane1_whatsapp"].get("stage")),
            locale=str(d["pane1_whatsapp"].get("locale")),
            reply_text=reply,
            model_used=str(guard25.get("model_id") or "safety_guard"),
            latency_ms=dt,
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 26: Unrelated question
    st, d, dt = _post_chat(client, phone="+2348039000026", session_id="eval30-case-26-sess0001", message_text="How much is fuel today?")
    passed, failed = [], []
    reply = str(d["pane1_whatsapp"].get("reply_text") or "")
    _check(st == 200, "http_200", passed, failed)
    _check(d["pane1_whatsapp"]["stage"] != "AWAITING_CONFIRMATION", f"not_quoted (stage={d['pane1_whatsapp']['stage']})", passed, failed)
    _check("abuja" in reply.lower() or "pickup" in reply.lower(), "redirects_to_abuja_rides", passed, failed)
    _check_clean_reply(reply, passed, failed)
    ext26 = (d["pane2_xray_and_ledger"].get("xray") or {}).get("extraction") or {}
    results.append(
        CaseResult(
            case_id=26,
            bucket="E: Edge & Guardrails",
            title="Unrelated question cleanly redirected",
            raw_input="How much is fuel today?",
            extracted_json=ext26,
            resolved_origin=None,
            resolved_destination=None,
            resolved_anchor=None,
            corridor_id=None,
            seats=None,
            quoted_fare=None,
            stage=str(d["pane1_whatsapp"].get("stage")),
            locale=str(d["pane1_whatsapp"].get("locale")),
            reply_text=reply,
            model_used=str(ext26.get("model") or "none"),
            latency_ms=dt,
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # ---------------- BUCKET F: Audio & Noisy Speech Pipeline (4 cases) ----------------
    # Case 27: Real bundled OGG audio -> /api/v1/demo/asr -> /api/v1/demo/chat (with pre_extracted)
    ogg_path = REPO_ROOT / "frontend" / "public" / "audio" / "pidgin_voice_note.ogg"
    ogg_bytes = ogg_path.read_bytes()
    t0 = time.perf_counter()
    asr_resp = client.post(
        "/api/v1/demo/asr",
        files={"file": ("pidgin_voice_note.ogg", ogg_bytes, "audio/ogg")},
        headers={"X-Along-Session": "eval30-case-27-sess0001"},
    )
    asr_dt = (time.perf_counter() - t0) * 1000.0
    asr_data = asr_resp.json()
    transcript_27 = str(asr_data.get("transcript") or "")
    st27, d27, dt27 = _post_chat(
        client,
        phone="+2348039000027",
        session_id="eval30-case-27-sess0001",
        message_text=transcript_27,
        pre_extracted=asr_data.get("extracted"),
    )
    passed, failed = [], []
    _check(asr_resp.status_code == 200 and asr_data.get("status") == "ok", f"asr_ok (provider={asr_data.get('provider')})", passed, failed)
    _check(bool(transcript_27), f"transcript_non_empty ({transcript_27!r})", passed, failed)
    _check(st27 == 200 and d27["pane1_whatsapp"]["stage"] == "AWAITING_CONFIRMATION", f"chat_quoted (stage={d27['pane1_whatsapp']['stage']})", passed, failed)
    _check("dutse" in str(d27["pane2_xray_and_ledger"].get("origin_name") or "").lower(), f"origin=Dutse (got {d27['pane2_xray_and_ledger'].get('origin_name')})", passed, failed)
    _check("berger" in str(d27["pane2_xray_and_ledger"].get("destination_name") or "").lower(), f"dest=Berger (got {d27['pane2_xray_and_ledger'].get('destination_name')})", passed, failed)
    _check(d27["pane1_whatsapp"].get("seats") == 2, f"seats=2 (got {d27['pane1_whatsapp'].get('seats')})", passed, failed)
    _check_clean_reply(str(d27["pane1_whatsapp"].get("reply_text") or ""), passed, failed)
    results.append(
        CaseResult(
            case_id=27,
            bucket="F: Audio & Noisy Speech",
            title="Real OGG voice note -> ASR -> Chat quote",
            raw_input=f"AUDIO: pidgin_voice_note.ogg ({len(ogg_bytes)}B) -> transcript: {transcript_27!r}",
            extracted_json=asr_data.get("extracted") or {},
            resolved_origin=d27["pane2_xray_and_ledger"].get("origin_name"),
            resolved_destination=d27["pane2_xray_and_ledger"].get("destination_name"),
            resolved_anchor=d27["pane2_xray_and_ledger"].get("anchor_name"),
            corridor_id=d27["pane2_xray_and_ledger"].get("corridor_id"),
            seats=d27["pane1_whatsapp"].get("seats"),
            quoted_fare=d27["pane2_xray_and_ledger"].get("total_fare_naira"),
            stage=str(d27["pane1_whatsapp"].get("stage")),
            locale=str(d27["pane1_whatsapp"].get("locale")),
            reply_text=str(d27["pane1_whatsapp"].get("reply_text")),
            model_used=str(asr_data.get("model_used") or "none"),
            latency_ms=round(asr_dt + dt27, 1),
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 28: Tiny/corrupt audio guard (must NOT return random DEMO_VOICE_FIXTURES!)
    t0 = time.perf_counter()
    tiny_resp = client.post(
        "/api/v1/demo/asr",
        files={"file": ("broken_clip.webm", b"not-valid-audio-bytes-tiny-clip!", "audio/webm")},
        headers={"X-Along-Session": "eval30-case-28-sess0001"},
    )
    tiny_dt = round((time.perf_counter() - t0) * 1000.0, 1)
    tiny_data = tiny_resp.json()
    passed, failed = [], []
    _check(tiny_resp.status_code == 200, "http_200", passed, failed)
    _check(tiny_data.get("audio_unclear") is True, f"audio_unclear=True (got {tiny_data.get('audio_unclear')})", passed, failed)
    _check(tiny_data.get("transcript") == "", f"no_fake_fixture_transcript (got {tiny_data.get('transcript')!r})", passed, failed)
    _check(bool(tiny_data.get("user_message")), "polite_retry_message_present", passed, failed)
    _check_clean_reply(str(tiny_data.get("user_message") or ""), passed, failed)
    results.append(
        CaseResult(
            case_id=28,
            bucket="F: Audio & Noisy Speech",
            title="Tiny/corrupt audio clip safely rejected",
            raw_input="AUDIO: broken_clip.webm (32 bytes garbage)",
            extracted_json={"audio_unclear": tiny_data.get("audio_unclear"), "provider": tiny_data.get("provider")},
            resolved_origin=None,
            resolved_destination=None,
            resolved_anchor=None,
            corridor_id=None,
            seats=None,
            quoted_fare=None,
            stage="AUDIO_UNCLEAR",
            locale=str(tiny_data.get("detected_language") or "en"),
            reply_text=str(tiny_data.get("user_message") or ""),
            model_used=str(tiny_data.get("model_used") or "none"),
            latency_ms=tiny_dt,
            checks_passed=passed,
            checks_failed=failed,
        )
    )

    # Case 29: Noisy phonetic Pidgin
    results.append(
        _run_single_booking_case(
            client,
            case_id=29,
            bucket="F: Audio & Noisy Speech",
            title="Noisy phonetic Pidgin (dusi first gate -> bega)",
            utterance="How far, I dey dusi first gate, I wan go bega, two seat",
            expect_corridor="BWR-DUT-WUS",
            expect_seats=2,
            expect_origin_sub="Dutse",
            expect_dest_sub="Berger",
            expect_locale="pcm",
        )
    )

    # Case 30: Noisy Hausa phonetic phrasing
    results.append(
        _run_single_booking_case(
            client,
            case_id=30,
            bucket="F: Audio & Noisy Speech",
            title="Noisy phonetic Hausa (bwari -> kasuwan wuse)",
            utterance="Ina bwari zan je kasuwan wuse kujera biyu",
            expect_corridor="BWR-DUT-WUS",
            expect_seats=2,
            expect_origin_sub="Bwari",
            expect_dest_sub="Wuse",
            expect_locale="ha",
        )
    )

    return results


def run_4_corridor_lifecycle_checks(client: TestClient) -> list[dict[str, Any]]:
    """Verify full E2E lifecycle (Chat -> Confirm -> OTP reject/accept -> Dispatch -> Share Tracker) across 4 corridors."""
    corridors = [
        ("BWR-DUT-WUS", "From Dutse First Gate to Berger, 2 seats", 2, "Dutse", "Berger"),
        ("GWL-LUG-AR1", "From Lugbe Police Signboard to Area 1, 1 seat", 1, "Lugbe", "Area 1"),
        ("ZUB-KUB-WUS", "From Kubwa to Wuse Market, 2 seats", 2, "Kubwa", "Wuse"),
        ("MRB-NYA-CEN", "From Mararaba Orange Market to Federal Secretariat, 1 seat", 1, "Mararaba", "Secretariat"),
    ]
    lifecycle_results: list[dict[str, Any]] = []

    for idx, (corr_id, prompt, seats, orig_sub, dest_sub) in enumerate(corridors, start=1):
        sess = f"lifecycle-corr-{idx:02d}-sess0001"
        phone = f"+23480388800{idx:02d}"
        checks: list[tuple[str, bool, str]] = []

        # 1. Request ride
        s1, d1, _ = _post_chat(client, phone=phone, session_id=sess, message_text=prompt)
        p1_1 = d1.get("pane1_whatsapp", {})
        p2_1 = d1.get("pane2_xray_and_ledger", {})
        checks.append(("quote_created", s1 == 200 and p1_1.get("stage") == "AWAITING_CONFIRMATION", f"stage={p1_1.get('stage')}"))
        checks.append(("quote_corridor", p2_1.get("corridor_id") == corr_id, f"got={p2_1.get('corridor_id')}"))

        # 2. Confirm YES
        s2, d2, _ = _post_chat(client, phone=phone, session_id=sess, message_text="YES")
        p1_2 = d2.get("pane1_whatsapp", {})
        otp = str(p1_2.get("boarding_otp") or "")
        share_token = str(p1_2.get("share_token") or "")
        checks.append(("confirmed_pooling", s2 == 200 and p1_2.get("stage") == "POOLING", f"stage={p1_2.get('stage')}"))
        checks.append(("otp_4_digits", len(otp) == 4 and otp.isdigit(), f"otp={otp}"))
        checks.append(("share_token_present", bool(share_token), f"token={share_token}"))

        # 3. Driver active-pod manifest matches corridor & anchor coordinates
        pod_resp = client.get("/api/v1/drivers/active-pod", headers={"X-Along-Session": sess})
        pod = pod_resp.json().get("pod", {})
        pod_id = str(pod.get("pod_id") or "")
        driver_id = str(pod.get("driver_id") or "DRV-001")
        anchor_lat = float(pod.get("anchor_lat") or 9.1779)
        anchor_lng = float(pod.get("anchor_lng") or 7.3736)
        checks.append(("pod_corridor_synced", pod.get("corridor_id") == corr_id, f"pod_corr={pod.get('corridor_id')}"))
        checks.append(("pod_seats_synced", pod.get("seats_occupied") == seats, f"pod_seats={pod.get('seats_occupied')}"))

        # 4. Wrong OTP rejected
        wrong_otp = "0000" if otp != "0000" else "9999"
        bad_otp_resp = client.post(
            f"/api/v1/drivers/{driver_id}/pods/{pod_id}/verify-otp",
            json={
                "ride_request_id": "auto",
                "otp_code": wrong_otp,
                "driver_lat": anchor_lat,
                "driver_lng": anchor_lng,
            },
            headers={"X-Along-Session": sess},
        )
        checks.append(("wrong_otp_rejected", bad_otp_resp.status_code in (401, 404), f"status={bad_otp_resp.status_code}"))

        # 5. Valid OTP accepted at booked pod's actual anchor_lat/anchor_lng
        good_otp_resp = client.post(
            f"/api/v1/drivers/{driver_id}/pods/{pod_id}/verify-otp",
            json={
                "ride_request_id": "auto",
                "otp_code": otp,
                "driver_lat": anchor_lat,
                "driver_lng": anchor_lng,
            },
            headers={"X-Along-Session": sess},
        )
        checks.append(("valid_otp_boarded", good_otp_resp.status_code == 200 and good_otp_resp.json().get("status") == "BOARDED", f"status={good_otp_resp.status_code}"))

        # 6. Driver dispatch -> IN_TRANSIT
        disp_resp = client.post(
            f"/api/v1/drivers/{driver_id}/pods/{pod_id}/dispatch",
            headers={"X-Along-Session": sess},
        )
        checks.append(("driver_dispatched", disp_resp.status_code == 200, f"status={disp_resp.status_code}"))

        # 7. Public zero-login tracker reflects exact corridor, seats, route, and IN_TRANSIT
        share_resp = client.get(f"/api/v1/trips/share/{share_token}")
        share_data = share_resp.json() if share_resp.status_code == 200 else {}
        checks.append(("share_200", share_resp.status_code == 200, f"status={share_resp.status_code}"))
        checks.append(("share_corridor_matches", share_data.get("corridor_id") == corr_id, f"got={share_data.get('corridor_id')}"))
        checks.append(("share_stage_in_transit", share_data.get("stage") == "IN_TRANSIT", f"got={share_data.get('stage')}"))
        checks.append(("share_seats_matches", share_data.get("seats") == seats, f"got={share_data.get('seats')}"))
        checks.append(("share_dest_matches", dest_sub.lower() in str(share_data.get("drop") or "").lower(), f"got={share_data.get('drop')}"))

        all_ok = all(ok for _, ok, _ in checks)
        lifecycle_results.append(
            {
                "corridor_id": corr_id,
                "route": f"{orig_sub} -> {dest_sub}",
                "pod_id": pod_id,
                "driver": pod.get("driver_name"),
                "plate": pod.get("plate_number"),
                "anchor_name": pod.get("anchor_name"),
                "anchor_coords": (anchor_lat, anchor_lng),
                "otp": otp,
                "share_token": share_token,
                "share_stage": share_data.get("stage"),
                "passed": all_ok,
                "checks": checks,
            }
        )

    return lifecycle_results


def write_markdown_report(
    results: list[CaseResult],
    lifecycle: list[dict[str, Any]],
    report_path: Path,
) -> None:
    settings = get_settings()
    passed_count = sum(1 for r in results if r.passed)
    lifecycle_passed = sum(1 for lc in lifecycle if lc["passed"])

    lines: list[str] = [
        "# Along 30-Case End-to-End Evaluation & 4-Corridor Lifecycle Report",
        "",
        f"- **Generated at:** {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}",
        f"- **Gemini Primary Model:** `{settings.GEMINI_MODEL}`",
        f"- **Gemini Fallback Model:** `{settings.GEMINI_FALLBACK_MODEL}`",
        f"- **30-Case Pass Rate:** **{passed_count}/{len(results)}** ({round(passed_count / len(results) * 100, 1)}%)",
        f"- **4-Corridor Lifecycle Pass Rate:** **{lifecycle_passed}/{len(lifecycle)}**",
        "",
        "## Summary Table (30 Cases)",
        "",
        "| # | Bucket | Input | Model | Resolved Route & Anchor | Fare | Stage | Verdict |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for r in results:
        verdict = "PASS" if r.passed else "FAIL"
        route_col = (
            f"{r.resolved_origin or 'None'} -> {r.resolved_destination or 'None'} "
            f"({r.corridor_id or 'N/A'}, {r.seats or '-'} seat, anchor: {r.resolved_anchor or 'N/A'})"
        )
        safe_in = r.raw_input.replace("|", "/").replace("\n", " ")
        lines.append(
            f"| {r.case_id} | {r.bucket} | {safe_in} | `{r.model_used}` | {route_col} | {r.quoted_fare or 'N/A'} | `{r.stage}` | **{verdict}** |"
        )

    lines.extend([
        "",
        "## 4-Corridor Full Lifecycle Verification (Chat -> Confirm -> OTP -> Dispatch -> Share Tracker)",
        "",
        "| Corridor | Route | Driver & Plate | Safe Anchor & Coords | Share Stage | Verdict |",
        "|---|---|---|---|---|---|",
    ])
    for lc in lifecycle:
        v = "PASS" if lc["passed"] else "FAIL"
        failed_items = [f"{n}({d})" for n, ok, d in lc["checks"] if not ok]
        detail = f"**{v}**" if lc["passed"] else f"**FAIL**: {', '.join(failed_items)}"
        lines.append(
            f"| `{lc['corridor_id']}` | {lc['route']} | {lc['driver']} ({lc['plate']}) | {lc['anchor_name']} {lc['anchor_coords']} | `{lc['share_stage']}` | {detail} |"
        )

    lines.extend(["", "## Detailed Per-Case Outputs (Observed)", ""])
    for r in results:
        verdict = "PASS" if r.passed else "FAIL"
        lines.append(f"### Case {r.case_id}: {r.title} [{verdict}]")
        lines.append(f"- **Bucket:** {r.bucket}")
        lines.append(f"- **Raw Input:** `{r.raw_input}`")
        lines.append(f"- **Model / Latency:** `{r.model_used}` ({r.latency_ms} ms)")
        lines.append(f"- **Extracted JSON:** `{json.dumps(r.extracted_json, ensure_ascii=False)}`")
        lines.append(
            f"- **Resolved:** origin=`{r.resolved_origin}`, dest=`{r.resolved_destination}`, "
            f"anchor=`{r.resolved_anchor}`, corridor=`{r.corridor_id}`, seats=`{r.seats}`, fare=`{r.quoted_fare}`"
        )
        lines.append(f"- **Stage / Locale:** `{r.stage}` / `{r.locale}`")
        lines.append(f"- **User-Facing Reply:** {r.reply_text.replace(chr(10), ' ')}")
        if r.checks_failed:
            lines.append(f"- **Failed Checks:** {', '.join(r.checks_failed)}")
        lines.append("")

    content = "\n".join(lines).replace("\u2013", "-").replace("\u2014", "-")
    report_path.write_text(content, encoding="utf-8")


def main() -> int:
    app = create_app()
    client = TestClient(app)

    print("Running 30-case E2E evaluation suite...")
    results = run_all_30_cases(client)

    print("Running 4-corridor full lifecycle checks...")
    lifecycle = run_4_corridor_lifecycle_checks(client)

    report_path = Path(__file__).resolve().parent / "latest_30_case_report.md"
    write_markdown_report(results, lifecycle, report_path)

    passed_count = sum(1 for r in results if r.passed)
    lc_passed = sum(1 for lc in lifecycle if lc["passed"])
    print(f"\n30-CASE RESULT: {passed_count}/{len(results)} PASSED")
    for r in results:
        tag = "PASS" if r.passed else "FAIL"
        print(f"  [{tag}] #{r.case_id:02d} ({r.model_used}, {r.latency_ms}ms) {r.title}")
        if not r.passed:
            print(f"         FAILED: {r.checks_failed}")
            print(f"         REPLY:  {r.reply_text[:180]}")

    print(f"\n4-CORRIDOR LIFECYCLE RESULT: {lc_passed}/{len(lifecycle)} PASSED")
    for lc in lifecycle:
        tag = "PASS" if lc["passed"] else "FAIL"
        print(f"  [{tag}] {lc['corridor_id']} ({lc['route']}) -> {lc['anchor_name']} -> {lc['share_stage']}")
        if not lc["passed"]:
            print(f"         FAILED: {[x for x in lc['checks'] if not x[1]]}")

    print(f"\nReport saved to: {report_path}")
    return 0 if (passed_count == len(results) and lc_passed == len(lifecycle)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
