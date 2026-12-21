"""Multilingual Intent & Slot Extraction Engine (`app/ai/extraction.py`).

Model chain (see app/ai/llm.py), one merged extraction + safety + clarification prompt:
Level 1: primary model (LLM_* env vars), configured timeout and one retry.
Level 2: fallback model (LLM_FALLBACK_* env vars), configured timeout and one retry.
Level 3: High-precision deterministic Abuja Multilingual Grammar & Gazetteer Extractor
        (rule-based, fallback=True; guarantees schema validity across English,
        Nigerian Pidgin, and Hausa even in offline/CI test environments).
The level that answered is recorded as `llm_level` in the returned trace metadata.
"""

from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Literal

from app.ai.landmarks.builder import get_active_landmark_index
from app.ai.llm import MetaLLMClient, label_model
from app.ai.schemas import ExtractionOutput, LandmarkKindLiteral, RelationalRef
from app.core.logging import get_logger

logger = get_logger(__name__)

_PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "extract_v1.md"

_HAUSA_MARKERS = {
    "ina", "zan", "zanje", "kujera", "kujeru", "biyu", "uku", "hudu", "daya",
    "kasuwa", "kasuwar", "sauke", "saukemin", "sannu", "barka", "nawa",
    "yanzu", "gobe", "yau", "daga", "inaa", "kudi", "tsaro", "shiga", "fita",
    "madalla", "alhamdulillah", "nagode", "yaya", "yane", "motar", "mota",
    "hanya", "zaka", "zaki", "don allah", "ga", "nan", "can", "wuri",
}

_HAUSA_PHRASES = [
    "zan je", "ina kwana", "kujera biyu", "kujera daya", "kujera uku", "kujera hudu",
    "gidan mai", "don allah", "a sauke", "ina son", "don motar", "ina bwari", "ina dutse",
]

_PIDGIN_MARKERS = {
    "abeg", "dey", "wetin", "waka", "comot", "wey", "wahala", "sharp", "sabi",
    "pikin", "sef", "kuku", "chook", "yarn", "awafa", "aidee", "aide", "aongo",
    "mbenga", "twale", "oga", "oya", "nao", "fit", "dem", "una", "kini",
}

_PIDGIN_PHRASES = [
    "how far", "i dey", "wan go", "no wahala", "sharp boss", "make i", "make we",
    "fit carry", "i fit", "you fit", "two seats go", "one seat go", "don full",
    "don reach", "waka enter", "don lock", "two seat go", "three seat go",
    "one person go", "good morning i dey",
]


def is_neutral_confirmation(text: str) -> bool:
    """Return True if the utterance is a language-neutral confirmation or selection."""
    cleaned = text.strip(" .,!?:;-").lower()
    return cleaned in {
        "yes", "yeah", "yep", "ok", "okay", "confirm", "lock",
        "lock it", "confirm and lock", "1", "2", "3", "to", "toh", "eh", "ehen",
    }


def has_explicit_language_markers(text: str) -> bool:
    """Return True if text contains explicit markers of Hausa, Pidgin, or English grammar."""
    lower = text.lower()
    tokens = set(re.findall(r"[a-z0-9']+", lower))
    if len(tokens & _HAUSA_MARKERS) > 0 or any(p in lower for p in _HAUSA_PHRASES):
        return True
    if len(tokens & _PIDGIN_MARKERS) > 0 or any(p in lower for p in _PIDGIN_PHRASES):
        return True
    en_markers = {
        "please", "reserve", "heading", "destination", "pickup", "dropoff",
        "seats", "book", "leaving", "arriving", "want", "take", "need",
    }
    if (
        len(tokens & en_markers) > 0
        or "drop me" in lower
        or "i want" in lower
        or "pick me" in lower
        or "going to" in lower
    ):
        return True
    return False


def detect_language(text: str) -> Literal["en", "pcm", "ha"]:
    """Detect English (`en`), Nigerian Pidgin (`pcm`), or Hausa (`ha`) with high precision."""
    lower = text.lower()
    tokens = set(re.findall(r"[a-z0-9']+", lower))

    ha_score = len(tokens & _HAUSA_MARKERS) * 2
    for phrase in _HAUSA_PHRASES:
        if phrase in lower:
            ha_score += 4

    pcm_score = len(tokens & _PIDGIN_MARKERS) * 2
    for phrase in _PIDGIN_PHRASES:
        if phrase in lower:
            pcm_score += 4
    if "don" in tokens and "allah" not in tokens:
        pcm_score += 2

    en_markers = {
        "please", "reserve", "heading", "destination", "pickup", "dropoff",
        "seats", "book", "leaving", "arriving", "want", "take", "need",
    }
    en_score = len(tokens & en_markers) * 2
    if (
        "i want to" in lower
        or "i am at" in lower
        or "pick me up" in lower
        or "drop me off" in lower
        or "going to" in lower
    ):
        en_score += 4

    if ha_score > 0 and ha_score >= pcm_score and ha_score >= en_score:
        return "ha"
    if pcm_score > 0 and pcm_score >= en_score:
        return "pcm"
    return "en"

_SEAT_PATTERNS: list[tuple[re.Pattern[str], int]] = [
    (re.compile(r"\b(?:10|ten)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 10),
    (re.compile(r"\b(?:9|nine)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 9),
    (re.compile(r"\b(?:8|eight)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 8),
    (re.compile(r"\b(?:7|seven)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 7),
    (re.compile(r"\b(?:6|six|shida)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 6),
    (re.compile(r"\bkujera\s*(?:6|shida)\b", re.I), 6),
    (re.compile(r"\b(?:5|five|biyar)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 5),
    (re.compile(r"\bkujera\s*(?:5|biyar)\b", re.I), 5),
    (re.compile(r"\b(?:4|four|hudu)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 4),
    (re.compile(r"\bkujera\s*(?:4|hudu)\b", re.I), 4),
    (re.compile(r"\b(?:full\s*car|charter)\b", re.I), 4),
    (re.compile(r"\b(?:3|three|uku)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 3),
    (re.compile(r"\bkujera\s*(?:3|uku)\b", re.I), 3),
    (re.compile(r"\b(?:2|two|biyu)\s*(?:seats?|persons?|people|passengers?|kujera)\b", re.I), 2),
    (re.compile(r"\bkujera\s*(?:2|biyu)\b", re.I), 2),
    (re.compile(r"\bme\s+and\s+my\s+(?:friend|sister|brother|wife|husband|madam|oga|pikin)\b", re.I), 2),
    (re.compile(r"\b(?:1|one|daya|single)\s*(?:seat|person|passenger|kujera)\b", re.I), 1),
    (re.compile(r"\bkujera\s*(?:1|daya)\b", re.I), 1),
    (re.compile(r"\bjust\s+me\b", re.I), 1),
]

_ORDINAL_MAP = {
    "first": 1, "1st": 1,
    "second": 2, "2nd": 2,
    "third": 3, "3rd": 3,
}

_RELATIONAL_RE = re.compile(
    r"\b(?:that\s+|the\s+)?(?:(?P<ordinal>first|1st|second|2nd|third|3rd)\s+)?"
    r"(?P<object>oando(?:\s+filling\s+station)?|conoil|nnpc|total|mobil|bovas|nipco|matrix|"
    r"shafa|rainoil|ap\s+station|filling\s+station|transformer|pedestrian\s+bridge|bridge|junction|gate|roundabout|market|bus\s+stop)\s+"
    r"(?P<relation>after|before|opposite|beside|past|near|by|under)\s+"
    r"(?P<anchor>[a-z0-9\s\-]{3,35}?)(?=$|[,.]|\s+(?:going|go|to|for|abeg|two|three|four|1|2|3|4|seat|kujera))",
    re.I,
)


def _load_system_prompt() -> str:
    if _PROMPT_PATH.exists():
        return _PROMPT_PATH.read_text(encoding="utf-8")
    return "Extract Along Abuja transit intent and slots into JSON."


def _extract_seats_with_flag(text: str) -> tuple[int, bool]:
    for pattern, count in _SEAT_PATTERNS:
        if pattern.search(text):
            return count, True
    return 1, False


def _extract_seats(text: str) -> int:
    seats, _ = _extract_seats_with_flag(text)
    return seats


def _clean_location_phrase(raw: str) -> str:
    cleaned = raw.strip(" ,.!?:;-")
    cleaned = re.sub(
        r"\s*(?:,?\s*(?:1|2|3|4|one|two|three|four)\s*(?:seats?|persons?|people)|"
        r"kujera\s*(?:daya|biyu|uku|hudu|1|2|3|4)|"
        r"with\s+(?:load|luggage|bag|box)|"
        r"women\s*only|female\s*only|"
        r"please|abeg|now(?:\s*now)?|sharp(?:\s*sharp)?|yanzu|ne|abeg\s*o)\b.*$",
        "",
        cleaned,
        flags=re.I,
    )
    cleaned = re.sub(
        r"^(?:at|in|for|inside|around|by|near|from|daga|ni\s+ina|ina\s+a|ina|a)\s+",
        "",
        cleaned,
        flags=re.I,
    )
    return cleaned.strip(" ,.!?:;-")


def _infer_target_kind(obj_str: str) -> LandmarkKindLiteral:
    lower = obj_str.lower()
    if any(k in lower for k in ("oando", "conoil", "nnpc", "total", "mobil", "bovas", "nipco", "matrix", "shafa", "rainoil", "ap", "station")):
        return "FILLING_STATION"
    if "transformer" in lower:
        return "TRANSFORMER"
    if "bridge" in lower:
        return "BRIDGE"
    if "market" in lower:
        return "MARKET"
    if "gate" in lower:
        return "ESTATE_GATE"
    if "stop" in lower:
        return "BUS_STOP"
    return "JUNCTION"


def _extract_relational_ref(
    text: str,
    origin_mention: str | None,
    destination_mention: str | None,
) -> tuple[RelationalRef | None, Literal["origin", "destination"]]:
    match = _RELATIONAL_RE.search(text)
    if not match:
        return None, "destination"

    ord_word = (match.group("ordinal") or "first").lower()
    ordinal = _ORDINAL_MAP.get(ord_word, 1)
    obj_type = match.group("object").strip()
    relation_raw = match.group("relation").lower()
    relation_map: dict[str, Literal["AFTER", "BEFORE", "OPPOSITE", "NEAR", "UNDER"]] = {
        "after": "AFTER",
        "past": "AFTER",
        "before": "BEFORE",
        "opposite": "OPPOSITE",
        "beside": "NEAR",
        "near": "NEAR",
        "by": "NEAR",
        "under": "UNDER",
    }
    relation = relation_map.get(relation_raw, "AFTER")
    anchor_raw = _clean_location_phrase(match.group("anchor"))

    target_slot: Literal["origin", "destination"] = "destination"
    span_text = match.group(0).lower()
    if origin_mention and (span_text in origin_mention.lower() or origin_mention.lower() in span_text):
        target_slot = "origin"
    elif destination_mention and (span_text in destination_mention.lower() or destination_mention.lower() in span_text):
        target_slot = "destination"
    elif re.search(
        r"\b(?:drop\s+me\s+(?:for|at)|going\s+to|heading\s+to|carry\s+me\s+(?:go|reach)|to)\s+(?:that\s+|the\s+)?"
        + re.escape(span_text[:12]),
        text.lower(),
    ):
        target_slot = "destination"
    elif re.search(
        r"\b(?:i\s+dey|i\s+am\s+at|waiting\s+at|pick\s+me\s+(?:at|for)|from)\s+(?:that\s+|the\s+)?"
        + re.escape(span_text[:12]),
        text.lower(),
    ):
        target_slot = "origin"

    return (
        RelationalRef(
            target_kind=_infer_target_kind(obj_type),
            ordinal=ordinal,
            relation=relation,
            base_landmark_mention=anchor_raw,
        ),
        target_slot,
    )


def _match_known_landmarks_in_order(text: str) -> list[str]:
    """Scan utterance against known Abuja landmark aliases to extract ordered location spans."""
    index = get_active_landmark_index()
    lower = text.lower()
    matches: list[tuple[int, int, str]] = []

    sorted_entries = sorted(index.entries, key=lambda e: len(e.alias), reverse=True)
    occupied: list[tuple[int, int]] = []

    for entry in sorted_entries:
        alias = entry.alias.lower()
        if len(alias) < 4:
            continue
        pattern = re.compile(r"\b" + re.escape(alias) + r"\b", re.I)
        m = pattern.search(lower)
        if m:
            start, end = m.span()
            if any(not (end <= s or start >= e) for s, e in occupied):
                continue
            occupied.append((start, end))
            matches.append((start, end, text[start:end]))

    matches.sort(key=lambda item: item[0])
    return [m[2] for m in matches]


def extract_deterministic(
    utterance: str,
    missing_slot_context: Literal["origin", "destination"] | None = None,
) -> ExtractionOutput:
    """Deterministic Abuja Multilingual NLU engine (Tier 3 / zero-latency local extraction)."""
    from app.ai.asr_normalizer import normalize_abuja_asr_transcript

    text = normalize_abuja_asr_transcript(utterance.strip())
    lower = text.lower()
    lang = detect_language(text)
    seats, seats_mentioned = _extract_seats_with_flag(text)

    # 1. Check SOS / Emergency intent
    if re.search(
        r"\b(?:sos|help\s+me|emergency|kidnap|one\s*chance|robbery|gun|danger|save\s+me|"
        r"driver\s+refused\s+to\s+stop|taimakoo|bari\s+ni)\b",
        lower,
    ):
        return ExtractionOutput(
            detected_locale=lang,
            intent="REPORT_SOS",
            seat_count_requested=seats,
            confidence=0.99,
            reasoning_brief="SOS / distress keyword detected.",
            model_used="none",
        )

    # 2. Check Cancel intent
    if re.search(
        r"\b(?:cancel|stop\s+booking|no\s+go\s+again|i\s+no\s+go\s+again|fasa|soke|abort|refund)\b",
        lower,
    ):
        return ExtractionOutput(
            detected_locale=lang,
            intent="CANCEL_RIDE",
            seat_count_requested=seats,
            confidence=0.96,
            reasoning_brief="Cancel booking intent detected.",
            model_used="none",
        )

    # 3. Check Confirm intent
    if re.fullmatch(
        r"(?:yes|yep|yeah|confirm|confirmed|pay|book\s+it|i\s+don\s+pay|oya\s+book|toh|eh|ok\s+book|proceed)",
        lower.strip(" .!"),
    ):
        return ExtractionOutput(
            detected_locale=lang,
            intent="CONFIRM_YES",
            seat_count_requested=seats,
            confidence=0.97,
            reasoning_brief="Explicit confirmation detected.",
            model_used="none",
        )

    # 4. Check Status intent
    if re.search(
        r"\b(?:where\s+is\s+my\s+(?:driver|pod|ride)|check\s+status|booking\s+status|"
        r"how\s+far\s+my\s+(?:ride|moto)|ina\s+mota\s+ta)\b",
        lower,
    ):
        return ExtractionOutput(
            detected_locale=lang,
            intent="CHECK_STATUS",
            seat_count_requested=seats,
            confidence=0.95,
            reasoning_brief="Status check intent detected.",
            model_used="none",
        )

    # 5. Check Rating intent
    rating_match = re.search(r"\b([1-5])\s*(?:stars?|/5|out\s+of\s+5)\b", lower)
    if rating_match or re.fullmatch(r"[1-5]", lower.strip()):
        stars = int(rating_match.group(1) if rating_match else lower.strip())
        return ExtractionOutput(
            detected_locale=lang,
            intent="RATE_RIDE",
            rating_stars=stars,
            seat_count_requested=1,
            confidence=0.98,
            reasoning_brief=f"Extracted {stars}-star trip rating.",
            model_used="none",
        )

    # 5b. Check seat-only update or destination/origin edit phrasing
    if seats_mentioned and re.search(
        r"\b(?:make\s+it|change\s+(?:it\s+)?to|update\s+(?:to|seats?)|actually|i\s+need|book|give\s+me)\b",
        lower,
    ) and not re.search(r"\b(?:from|daga|to|go|zuwa|drop|pick)\b", lower):
        return ExtractionOutput(
            detected_locale=lang,
            intent="CHANGE_SEATS",
            seat_count_requested=seats,
            seats_explicitly_mentioned=True,
            confidence=0.92,
            reasoning_brief="Seat count update detected.",
            model_used="none",
        )

    change_dest_match = re.search(
        r"\b(?:change\s+(?:my\s+)?(?:drop[\s-]?off|destination)\s+to|actually\s+drop\s+me\s+(?:at|for)|instead\s+(?:go|drop\s+me)\s+(?:to|at|for))\s+(?P<dest>.+)$",
        text,
        re.I,
    )
    if change_dest_match:
        return ExtractionOutput(
            detected_locale=lang,
            intent="CHANGE_DESTINATION",
            destination_mention=_clean_location_phrase(change_dest_match.group("dest")),
            seat_count_requested=seats,
            seats_explicitly_mentioned=seats_mentioned,
            confidence=0.93,
            reasoning_brief="Destination change intent detected.",
            model_used="none",
        )

    # 6. Extract Origin & Destination via bilingual/trilingual transit grammar patterns
    origin_raw: str | None = None
    destination_raw: str | None = None

    grammar_patterns = [
        # Destination-first Hausa: "zan [je] Wuse daga Dutse" / "zan je Wuse ni ina Bwari" / "zuwa Wuse daga Dutse"
        re.compile(
            r"\b(?:zan\s+je|zan|zuwa|sauke\s+ni\s+a)\s+(?P<dest>[^,.?!]+?)\s+(?:ni\s+)?(?:daga|ina(?!\s+(?:kwana|wuni|yini)\b))\s+(?P<orig>.+)$",
            re.I,
        ),
        # Destination-first English/Pidgin: "going to Wuse from Dutse" / "drop me for Berger from Dutse"
        re.compile(
            r"\b(?:going\s+to|heading\s+to|drop\s+me\s+(?:for|at)|carry\s+me\s+(?:go|reach)|take\s+me\s+to|to)\s+(?P<dest>[^,.?!]+?)\s+from\s+(?P<orig>.+)$",
            re.I,
        ),
        # Origin-first English/Pidgin: "from Sokale, drop me for Oando..."
        re.compile(
            r"\bfrom\s+(?P<orig>[^,.?!]+?)(?:,?\s*(?:drop\s+me\s+(?:for|at)|going\s+to|heading\s+to|make\s+i\s+reach|carry\s+me\s+(?:go|reach)|go\s+|to\s+))(?P<dest>.+)$",
            re.I,
        ),
        re.compile(
            r"\b(?:i\s+dey|i\s+am\s+at|i'm\s+at|we\s+dey|waiting\s+(?:at|for))\s+(?P<orig>[^,.?!]+?)"
            r"(?:[.,]?\s*(?:(?:1|2|3|4|5|6|one|two|three|four|five)\s*seats?\s*)?"
            r"(?:going\s+to|heading\s+to|drop\s+me\s+(?:for|at)|carry\s+me\s+(?:go|reach)|"
            r"make\s+(?:i|we)\s+(?:reach|enter(?:\s+go)?|go)|(?:i\s+)?wan\s+(?:go|reach|enter)\s+|go\s+|to\s+))(?P<dest>.+)$",
            re.I,
        ),
        # Origin-first Hausa: "Ina Bwari zan je Kasuwar Wuse" / "Ina Dutse First Gate. Zan je Berger." / "Daga Dutse zuwa Wuse"
        re.compile(
            r"\b(?:ina(?!\s+(?:kwana|wuni|yini)\b)(?:\s+a)?|daga)\s+(?P<orig>[^,.?!]+?)(?:\s+ne)?[.,\s]+(?:zan\s+je|zan|zuwa|sauke\s+ni\s+a)\s+(?P<dest>.+)$",
            re.I,
        ),
        re.compile(
            r"^(?:along\s+|abeg\s+|please\s+)?(?P<orig>[a-z0-9\s\-']{3,35}?)\s+(?:to|->|zuwa)\s+(?P<dest>[a-z0-9\s\-']{3,45})$",
            re.I,
        ),
    ]

    for pat in grammar_patterns:
        m = pat.search(text)
        if m:
            origin_raw = _clean_location_phrase(m.group("orig"))
            destination_raw = _clean_location_phrase(m.group("dest"))
            break

    if not origin_raw and not destination_raw:
        dest_only = re.search(
            r"\b(?:going\s+to|heading\s+to|drop\s+me\s+(?:for|at)|take\s+me\s+to|carry\s+me\s+(?:go|reach)|"
            r"(?:i\s+)?wan\s+go|make\s+i\s+(?:go|reach)|zan\s+je|zuwa)\s+(?P<dest>.+)$",
            text,
            re.I,
        )
        orig_only = re.search(
            r"\b(?:i\s+dey|i\s+am\s+at|i'm\s+at|pick\s+me\s+(?:at|from|for)|waiting\s+(?:at|for)|from|daga|ina(?!\s+(?:kwana|wuni|yini)\b))\s+(?P<orig>.+)$",
            text,
            re.I,
        )
        if dest_only and not orig_only:
            destination_raw = _clean_location_phrase(dest_only.group("dest"))
        elif orig_only and not dest_only:
            origin_raw = _clean_location_phrase(orig_only.group("orig"))

    if not origin_raw and not destination_raw:
        gazetteer_hits = _match_known_landmarks_in_order(text)
        if len(gazetteer_hits) >= 2:
            # Check if destination-first preposition ("daga", "from", or "ni ina") appears between hit[0] and hit[1]
            dest_first_between = re.search(
                re.escape(gazetteer_hits[0]) + r".*?\b(?:daga|from|ni\s+ina)\b.*?" + re.escape(gazetteer_hits[1]),
                text,
                re.I,
            )
            if dest_first_between:
                destination_raw = gazetteer_hits[0]
                origin_raw = gazetteer_hits[1]
            else:
                origin_raw = gazetteer_hits[0]
                destination_raw = gazetteer_hits[1]
        elif len(gazetteer_hits) == 1:
            if missing_slot_context == "destination":
                destination_raw = gazetteer_hits[0]
            else:
                origin_raw = gazetteer_hits[0]

    rel_ref, rel_slot = _extract_relational_ref(text, origin_raw, destination_raw)
    origin_rel = rel_ref if rel_slot == "origin" else None
    dest_rel = rel_ref if rel_slot == "destination" else None

    if origin_raw or destination_raw or rel_ref is not None:
        intent_val = "PROVIDE_SLOT" if missing_slot_context else "BOOK_RIDE"
        return ExtractionOutput(
            detected_locale=lang,
            intent=intent_val,
            origin_mention=origin_raw,
            origin_relational=origin_rel,
            destination_mention=destination_raw,
            destination_relational=dest_rel,
            seat_count_requested=seats,
            seats_explicitly_mentioned=seats_mentioned,
            has_relational_modifier=rel_ref is not None,
            confidence=0.95,
            reasoning_brief="Extracted Abuja corridor route slots via rule-based patterns.",
            model_used="none",
        )

    if re.search(r"\b(?:hello|hi|hey|good\s+morning|good\s+afternoon|good\s+evening|how\s+far|sannu|ina\s+kwana|help|how\s+it\s+works)\b", lower):
        return ExtractionOutput(
            detected_locale=lang,
            intent="FAQ_OR_HELP",
            seat_count_requested=1,
            confidence=0.90,
            reasoning_brief="Greeting or general help inquiry.",
            model_used="none",
        )

    if "?" in text or re.search(r"\b(?:how\s+much\s+is|what\s+is|who\s+is|weather|fuel|petrol)\b", lower):
        return ExtractionOutput(
            detected_locale=lang,
            intent="UNRELATED_QUESTION",
            seat_count_requested=1,
            confidence=0.80,
            reasoning_brief="General or unrelated question outside ride booking.",
            model_used="none",
        )

    return ExtractionOutput(
        detected_locale=lang,
        intent="UNKNOWN",
        seat_count_requested=1,
        confidence=0.55,
        reasoning_brief="No recognizable transit intent or landmark found.",
        model_used="none",
    )


_GEMINI_INTENT_MAP: dict[str, str] = {
    "book_ride": "BOOK_RIDE",
    "provide_slot": "PROVIDE_SLOT",
    "confirm": "CONFIRM_YES",
    "confirm_yes": "CONFIRM_YES",
    "cancel": "CANCEL_RIDE",
    "cancel_ride": "CANCEL_RIDE",
    "confirm_no": "CONFIRM_NO",
    "change_origin": "CHANGE_ORIGIN",
    "change_destination": "CHANGE_DESTINATION",
    "change_seats": "CHANGE_SEATS",
    "select_option": "SELECT_OPTION",
    "check_status": "CHECK_STATUS",
    "sos": "REPORT_SOS",
    "report_sos": "REPORT_SOS",
    "rate_ride": "RATE_RIDE",
    "greeting": "FAQ_OR_HELP",
    "faq_or_help": "FAQ_OR_HELP",
    "question": "UNRELATED_QUESTION",
    "unrelated_question": "UNRELATED_QUESTION",
    "unclear": "UNKNOWN",
    "unknown": "UNKNOWN",
}


def _coerce_relational_ref(raw: object) -> RelationalRef | None:
    if not isinstance(raw, dict):
        return None
    base = str(raw.get("base_landmark_mention") or "").strip()
    if not base:
        return None
    rel = str(raw.get("relation") or "AFTER").upper().strip()
    if rel not in ("AFTER", "BEFORE", "OPPOSITE", "NEAR", "UNDER"):
        rel = "AFTER"
    kind = raw.get("target_kind")
    valid_kinds = {
        "JUNCTION", "FILLING_STATION", "BUS_STOP", "BRIDGE", "MARKET",
        "TRANSFORMER", "CHURCH", "MOSQUE", "SCHOOL", "ESTATE_GATE", "PLAZA", "BANK", "OTHER",
    }
    kind_val = str(kind).upper().strip() if kind else None
    if kind_val not in valid_kinds:
        kind_val = None
    try:
        ordinal = max(1, min(5, int(raw.get("ordinal") or 1)))
    except (TypeError, ValueError):
        ordinal = 1
    return RelationalRef(
        target_kind=kind_val,  # type: ignore[arg-type]
        ordinal=ordinal,
        relation=rel,  # type: ignore[arg-type]
        base_landmark_mention=base,
    )


def _normalize_gemini_payload(
    payload: dict[str, object],
    *,
    utterance: str,
    model_used: str,
) -> ExtractionOutput:
    """Convert raw Gemini structured JSON into a validated ExtractionOutput."""
    raw_lang = str(payload.get("language") or payload.get("detected_locale") or "").strip().lower()
    if raw_lang in ("en", "pcm", "ha"):
        lang: Literal["en", "pcm", "ha"] = raw_lang  # type: ignore[assignment]
    elif "pidgin" in raw_lang:
        lang = "pcm"
    elif "hausa" in raw_lang:
        lang = "ha"
    else:
        lang = detect_language(utterance)

    raw_intent = str(payload.get("intent") or "book_ride").strip().lower()
    mapped_intent = _GEMINI_INTENT_MAP.get(raw_intent, "BOOK_RIDE")

    def _clean_slot(val: object) -> str | None:
        if val is None:
            return None
        s = str(val).strip()
        if not s or s.lower() in ("null", "none", "n/a", "unknown"):
            return None
        return s

    orig = _clean_slot(payload.get("origin_mention"))
    dest = _clean_slot(payload.get("destination_mention"))
    orig_rel = _coerce_relational_ref(payload.get("origin_relational"))
    dest_rel = _coerce_relational_ref(payload.get("destination_relational"))

    raw_seats = payload.get("seats")
    if raw_seats is None:
        raw_seats = payload.get("seat_count_requested")
    seats_mentioned = False
    seats = 1
    if raw_seats is not None:
        try:
            parsed_seats = int(raw_seats)
            if parsed_seats >= 1:
                seats = min(20, parsed_seats)
                seats_mentioned = True
        except (TypeError, ValueError):
            pass

    selected_option: int | None = None
    raw_opt = payload.get("selected_option")
    if raw_opt is not None:
        try:
            opt_int = int(raw_opt)
            if 1 <= opt_int <= 3:
                selected_option = opt_int
        except (TypeError, ValueError):
            pass

    rating_stars: int | None = None
    raw_rating = payload.get("rating_stars")
    if raw_rating is not None:
        try:
            r_int = int(raw_rating)
            if 1 <= r_int <= 5:
                rating_stars = r_int
        except (TypeError, ValueError):
            pass

    safety_passed = bool(payload.get("safety_passed", True))
    safety_reason = str(payload.get("safety_reason") or "Safe transit message")[:200]

    return ExtractionOutput(
        detected_locale=lang,
        intent=mapped_intent,  # type: ignore[arg-type]
        origin_mention=orig,
        origin_relational=orig_rel,
        destination_mention=dest,
        destination_relational=dest_rel,
        seat_count_requested=seats,
        seats_explicitly_mentioned=seats_mentioned,
        selected_option=selected_option,
        rating_stars=rating_stars,
        has_relational_modifier=bool(orig_rel or dest_rel),
        safety_passed=safety_passed,
        safety_reason=safety_reason,
        confidence=0.95,
        reasoning_brief="Extracted structured Abuja transit slots via Gemini.",
        model_used=model_used,
    )


def _slots_overlap(a: str | None, b: str | None) -> bool:
    if not a or not b:
        return False
    ta = set(re.findall(r"[a-z0-9]+", a.lower()))
    tb = set(re.findall(r"[a-z0-9]+", b.lower()))
    if not ta or not tb:
        return False
    return bool(ta & tb) and (len(ta & tb) / min(len(ta), len(tb))) >= 0.6


def _has_relational_cue(text: str | None) -> bool:
    if not text:
        return False
    return bool(re.search(r"\b(?:after|before|opposite|beside|past|near|by|under)\b", text, re.I))


def _merge_non_destructive_fallback(
    parsed: ExtractionOutput,
    det: ExtractionOutput,
) -> ExtractionOutput:
    """Fill ONLY genuinely missing slots from deterministic grammar; NEVER overwrite or duplicate LLM slots."""
    # Always honor deterministic SOS safety trigger
    if det.intent == "REPORT_SOS":
        parsed.intent = "REPORT_SOS"
        return parsed

    if (
        not parsed.origin_mention
        and det.origin_mention
        and parsed.intent in ("BOOK_RIDE", "PROVIDE_SLOT", "CHANGE_ORIGIN", "UNKNOWN")
        and not _slots_overlap(det.origin_mention, parsed.destination_mention)
    ):
        parsed.origin_mention = det.origin_mention
    if (
        not parsed.destination_mention
        and det.destination_mention
        and parsed.intent in ("BOOK_RIDE", "PROVIDE_SLOT", "CHANGE_DESTINATION", "UNKNOWN")
        and not _slots_overlap(det.destination_mention, parsed.origin_mention)
    ):
        parsed.destination_mention = det.destination_mention

    if (
        not parsed.origin_relational
        and det.origin_relational
        and not (
            parsed.destination_relational
            and _slots_overlap(
                det.origin_relational.base_landmark_mention,
                parsed.destination_relational.base_landmark_mention,
            )
        )
        and (not parsed.origin_mention or _has_relational_cue(parsed.origin_mention))
    ):
        parsed.origin_relational = det.origin_relational
        parsed.has_relational_modifier = True

    if (
        not parsed.destination_relational
        and det.destination_relational
        and not (
            parsed.origin_relational
            and _slots_overlap(
                det.destination_relational.base_landmark_mention,
                parsed.origin_relational.base_landmark_mention,
            )
        )
        and (not parsed.destination_mention or _has_relational_cue(parsed.destination_mention))
    ):
        parsed.destination_relational = det.destination_relational
        parsed.has_relational_modifier = True

    if not parsed.seats_explicitly_mentioned and det.seats_explicitly_mentioned:
        parsed.seat_count_requested = det.seat_count_requested
        parsed.seats_explicitly_mentioned = True
    return parsed


async def extract_intent_and_slots(
    utterance: str,
    *,
    missing_slot_context: Literal["origin", "destination"] | None = None,
    known_origin: str | None = None,
    known_destination: str | None = None,
    current_stage: str | None = None,
    pre_extracted: dict[str, object] | None = None,
    llm_client: MetaLLMClient | None = None,
) -> tuple[ExtractionOutput, dict[str, object]]:
    """Run entity extraction: pre_extracted -> Gemini -> OpenAI-compat LLM -> deterministic rules."""
    from app.ai.asr_normalizer import normalize_abuja_asr_transcript
    from app.ai.gemini import gemini_extract_text
    from app.core.config import get_settings

    start = time.perf_counter()
    normalized_utterance = normalize_abuja_asr_transcript(utterance)
    settings = get_settings()
    chain_error: str | None = None
    attempts: list[dict[str, object]] = []

    # 0. Reuse single-pass Gemini multimodal audio extraction directly (no redundant second LLM call)
    if pre_extracted and isinstance(pre_extracted, dict):
        model_used = str(pre_extracted.get("model_used") or settings.GEMINI_MODEL)
        parsed = _normalize_gemini_payload(
            pre_extracted,
            utterance=normalized_utterance,
            model_used=model_used,
        )
        det = extract_deterministic(normalized_utterance, missing_slot_context=missing_slot_context)
        parsed = _merge_non_destructive_fallback(parsed, det)
        return parsed, {
            "tier": "live_llm",
            "llm_level": "primary",
            "model": model_used,
            "label": label_model(model_used),
            "provider": str(pre_extracted.get("provider") or "google_gemini"),
            "latency_ms": round((time.perf_counter() - start) * 1000.0, 2),
            "fallback": False,
            "reused_audio_extraction": True,
            "attempts": attempts,
        }

    # 1. Primary: Google Gemini structured text extraction (when GEMINI_API_KEY is set and no custom mock client injected)
    if llm_client is None and settings.get_effective_gemini_key():
        gem_res = await gemini_extract_text(
            normalized_utterance,
            missing_slot_context=missing_slot_context,
            known_origin=known_origin,
            known_destination=known_destination,
            current_stage=current_stage,
        )
        attempts.extend(gem_res.attempts)
        if gem_res.ok and gem_res.parsed_json:
            parsed = _normalize_gemini_payload(
                gem_res.parsed_json,
                utterance=normalized_utterance,
                model_used=gem_res.model_used,
            )
            det = extract_deterministic(normalized_utterance, missing_slot_context=missing_slot_context)
            parsed = _merge_non_destructive_fallback(parsed, det)
            return parsed, {
                "tier": "live_llm",
                "llm_level": "primary",
                "model": gem_res.model_used,
                "label": label_model(gem_res.model_used),
                "provider": "google_gemini",
                "latency_ms": gem_res.latency_ms,
                "fallback": False,
                "attempts": attempts,
            }
        chain_error = gem_res.error

    # 2. Secondary: OpenAI-compatible LLM chain (if configured or explicitly injected for tests)
    client = llm_client or MetaLLMClient()
    system_prompt = _load_system_prompt()

    if client.is_live_api_configured():
        try:
            extraction_max_tokens = int(getattr(client.settings, "LLM_MAX_TOKENS", 1500))
            llm_user_msg = normalized_utterance
            if missing_slot_context or known_origin or known_destination:
                llm_user_msg = (
                    f"[Session Context: awaiting_slot={missing_slot_context or 'both'}, "
                    f"known_origin={known_origin or 'none'}, known_destination={known_destination or 'none'}]\n"
                    f"User message: {normalized_utterance}"
                )
            res = await client.complete_json(
                system_prompt=system_prompt,
                user_message=llm_user_msg,
                temperature=0.0,
                max_tokens=extraction_max_tokens,
                validate=ExtractionOutput.model_validate,
            )
            attempts.extend(res.attempts)
            if res.parsed_json is not None and res.level != "rule_based":
                parsed = ExtractionOutput.model_validate({**res.parsed_json, "model_used": res.model_used})
                det = extract_deterministic(normalized_utterance, missing_slot_context=missing_slot_context)
                parsed = _merge_non_destructive_fallback(parsed, det)
                return parsed, {
                    "tier": "live_llm",
                    "llm_level": res.level,
                    "model": res.model_used,
                    "label": label_model(res.model_used),
                    "provider": res.provider,
                    "latency_ms": res.latency_ms,
                    "fallback": False,
                    "attempts": attempts,
                }
            chain_error = res.error
        except Exception as exc:
            chain_error = f"{type(exc).__name__}: {str(exc)[:200]}"
            logger.warning("llm_extraction_fallback_to_deterministic", error=chain_error)

    # 3. Deterministic Abuja Multilingual Grammar & Gazetteer Fallback
    output = extract_deterministic(utterance, missing_slot_context=missing_slot_context)
    latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
    return output, {
        "tier": "rule_based_fallback",
        "llm_level": "rule_based",
        "model": "none",
        "label": "none",
        "provider": "local_fallback",
        "latency_ms": latency_ms,
        "fallback": True,
        "chain_error": chain_error,
        "attempts": attempts,
    }


async def generate_disambiguation_clarification(
    landmark_query: str,
    candidates: list[str],
    locale: str,
    llm_client: MetaLLMClient | None = None,
) -> tuple[str, bool]:
    """Generate a natural clarifying question using Glimmer or honest rule fallback."""
    client = llm_client or MetaLLMClient()
    if client.is_live_api_configured():
        sys_prompt = (
            f"You are Along AI, an Abuja corridor transit bot. The user said '{landmark_query}', "
            f"which matches multiple locations: {candidates}. "
            f"Ask a friendly, 1-sentence clarifying question in {locale} (English, Nigerian Pidgin, or Hausa). "
            "Return JSON: {\"clarification\": \"<question>\"}"
        )
        try:
            res = await client.complete_json(
                system_prompt=sys_prompt,
                user_message=landmark_query,
                max_tokens=128,
                validate=lambda d: d["clarification"],
            )
            if res.parsed_json and "clarification" in res.parsed_json:
                return str(res.parsed_json["clarification"]), False
        except Exception as exc:
            logger.warning("clarification_generation_fallback", error=str(exc))

    opts_str = " or ".join(candidates[:3])
    if locale == "ha":
        return f"Wane wurin kake nufi: {opts_str}?", True
    if locale == "pcm":
        return f"Which one you mean: {opts_str}?", True
    return f"Which location did you mean: {opts_str}?", True

