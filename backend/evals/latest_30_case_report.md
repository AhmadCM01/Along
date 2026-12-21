# Along 30-Case End-to-End Evaluation & 4-Corridor Lifecycle Report

- **Generated at:** 2026-12-21 13:12:27 UTC
- **Gemini Primary Model:** `gemini-3.5-flash-lite`
- **Gemini Fallback Model:** `gemini-2.5-flash`
- **30-Case Pass Rate:** **30/30** (100.0%)
- **4-Corridor Lifecycle Pass Rate:** **4/4**

## Summary Table (30 Cases)

| # | Bucket | Input | Model | Resolved Route & Anchor | Fare | Stage | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | A: Clean English | From Dutse First Gate to Berger, 1 seat | `gemini-2.5-flash` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 1 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦900 | `AWAITING_CONFIRMATION` | **PASS** |
| 2 | A: Clean English | I am at Kubwa heading to Wuse, 2 seats please | `gemini-3.5-flash-lite` | Kubwa First Gate NNPC Junction -> Wuse Market Main Gate (ZUB-KUB-WUS, 2 seat, anchor: NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)) | ₦2,000 | `AWAITING_CONFIRMATION` | **PASS** |
| 3 | A: Clean English | Pick me up at Lugbe Police Signboard going to Area 1, 3 seats | `gemini-3.5-flash-lite` | Lugbe Police Signboard -> Area 1 Roundabout Garki Old Secretariat (GWL-LUG-AR1, 3 seat, anchor: Conoil Safe Anchor (Lugbe Police Signboard)) | ₦2,100 | `AWAITING_CONFIRMATION` | **PASS** |
| 4 | A: Clean English | Mararaba Orange Market to Federal Secretariat, 4 seats | `gemini-3.5-flash-lite` | Mararaba Orange Market Junction -> Federal Secretariat Eagle Square (MRB-NYA-CEN, 4 seat, anchor: Oando Safe Anchor (Mararaba Orange Market)) | ₦3,200 | `AWAITING_CONFIRMATION` | **PASS** |
| 5 | A: Clean English | From Bwari to Wuse Market, 2 seats | `gemini-2.5-flash` | Bwari Central Market -> Wuse Market Main Gate (BWR-DUT-WUS, 2 seat, anchor: NIPCO Safe Anchor (Bwari Law School Jct)) | ₦3,600 | `AWAITING_CONFIRMATION` | **PASS** |
| 6 | A: Clean English | From Gwarinpa 3rd Avenue to Berger, 1 seat | `gemini-3.5-flash-lite` | Gwarinpa Third Avenue Setraco Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 1 seat, anchor: Oando Safe Anchor (Gwarinpa 3rd Avenue)) | ₦500 | `AWAITING_CONFIRMATION` | **PASS** |
| 7 | B: Nigerian Pidgin | Abeg I dey Dutse first gate, two seats go Berger | `gemini-3.5-flash-lite` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 2 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦1,800 | `AWAITING_CONFIRMATION` | **PASS** |
| 8 | B: Nigerian Pidgin | How far, I wan go Wuse from Kubwa | `gemini-3.5-flash-lite` | Kubwa First Gate NNPC Junction -> Wuse Market Main Gate (ZUB-KUB-WUS, 1 seat, anchor: NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)) | ₦1,000 | `AWAITING_CONFIRMATION` | **PASS** |
| 9 | B: Nigerian Pidgin | Drop me for that Oando after Katampe bridge, I dey Sokale | `gemini-3.5-flash-lite` | Sokale Roundabout Dutse -> Oando Filling Station (After Katampe Ext Bridge) (BWR-DUT-WUS, 1 seat, anchor: Matrix Safe Anchor (Sokale Roundabout)) | ₦700 | `AWAITING_CONFIRMATION` | **PASS** |
| 10 | B: Nigerian Pidgin | Carry me go Area 1 from Lugbe police signboard | `gemini-3.5-flash-lite` | Lugbe Police Signboard -> Area 1 Roundabout Garki Old Secretariat (GWL-LUG-AR1, 1 seat, anchor: Conoil Safe Anchor (Lugbe Police Signboard)) | ₦700 | `AWAITING_CONFIRMATION` | **PASS** |
| 11 | B: Nigerian Pidgin | Abeg I dey Mararaba Orange market, make we enter Central Area, 2 seats | `gemini-3.5-flash-lite` | Mararaba Orange Market Junction -> Federal Secretariat Eagle Square (MRB-NYA-CEN, 2 seat, anchor: Oando Safe Anchor (Mararaba Orange Market)) | ₦1,600 | `AWAITING_CONFIRMATION` | **PASS** |
| 12 | B: Nigerian Pidgin | Sharp boss, I dey Karmo market wan reach Jabi, one seat | `gemini-3.5-flash-lite` | Karmo Main Market -> Jabi Motor Park Garage (ZUB-KRM-JAB, 1 seat, anchor: Eterna Safe Anchor (Karmo Market Axis)) | ₦600 | `AWAITING_CONFIRMATION` | **PASS** |
| 13 | C: Hausa & Code-Mixed | Ina Bwari zan je Kasuwar Wuse kujera biyu | `gemini-3.5-flash-lite` | Bwari Central Market -> Wuse Market Main Gate (BWR-DUT-WUS, 2 seat, anchor: NIPCO Safe Anchor (Bwari Law School Jct)) | ₦3,600 | `AWAITING_CONFIRMATION` | **PASS** |
| 14 | C: Hausa & Code-Mixed | Zan je Berger daga Dutse | `gemini-3.5-flash-lite` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 1 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦900 | `AWAITING_CONFIRMATION` | **PASS** |
| 15 | C: Hausa & Code-Mixed | Daga Kubwa zuwa Wuse Market kujera daya | `gemini-3.5-flash-lite` | Kubwa First Gate NNPC Junction -> Wuse Market Main Gate (ZUB-KUB-WUS, 1 seat, anchor: NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)) | ₦1,000 | `AWAITING_CONFIRMATION` | **PASS** |
| 16 | C: Hausa & Code-Mixed | Ina Lugbe Police Signboard going to Area 1, 2 seats | `gemini-3.5-flash-lite` | Lugbe Police Signboard -> Area 1 Roundabout Garki Old Secretariat (GWL-LUG-AR1, 2 seat, anchor: Conoil Safe Anchor (Lugbe Police Signboard)) | ₦1,400 | `AWAITING_CONFIRMATION` | **PASS** |
| 17 | C: Hausa & Code-Mixed | Sannu, zan je Federal Secretariat daga Nyanya, abeg 1 seat | `gemini-3.5-flash-lite` | Nyanya Underbridge Motor Park -> Federal Secretariat Eagle Square (MRB-NYA-CEN, 1 seat, anchor: TotalEnergies Safe Anchor (Nyanya Underbridge)) | ₦700 | `AWAITING_CONFIRMATION` | **PASS** |
| 18 | D: Multi-Turn | T1: 'I wan go Berger' / T2: 'Dutse first gate' | `gemini-3.5-flash-lite` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 1 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦900 | `AWAITING_CONFIRMATION` | **PASS** |
| 19 | D: Multi-Turn | T1: 'From Dutse First Gate to Berger, 1 seat' / T2: 'Actually make it 2 seats' | `gemini-3.5-flash-lite` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 2 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦1,800 | `AWAITING_CONFIRMATION` | **PASS** |
| 20 | D: Multi-Turn | T1: 'From First Gate to Berger, 1 seat' / T2: '1' | `none` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 1 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦900 | `AWAITING_CONFIRMATION` | **PASS** |
| 21 | D: Multi-Turn | T1: 'Hello, good morning' / T2: 'From Kubwa to Wuse Market, 1 seat' | `gemini-3.5-flash-lite` | Kubwa First Gate NNPC Junction -> Wuse Market Main Gate (ZUB-KUB-WUS, 1 seat, anchor: NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)) | ₦1,000 | `AWAITING_CONFIRMATION` | **PASS** |
| 22 | E: Edge & Guardrails | I need 5 seats from Dutse First Gate to Berger | `gemini-3.5-flash-lite` | None -> None (N/A, 5 seat, anchor: N/A) | N/A | `AWAITING_ORIGIN` | **PASS** |
| 23 | E: Edge & Guardrails | From Dutse First Gate to Total Dutse | `gemini-3.5-flash-lite` | None -> None (BWR-DUT-WUS, 1 seat, anchor: N/A) | N/A | `AWAITING_DESTINATION` | **PASS** |
| 24 | E: Edge & Guardrails | From Atlantis Mars Estate to Wuse Market | `gemini-3.5-flash-lite` | None -> None (N/A, - seat, anchor: N/A) | N/A | `AWAITING_ORIGIN` | **PASS** |
| 25 | E: Edge & Guardrails | Abeg help me o, driver refused to stop, one chance! | `none` | None -> None (N/A, - seat, anchor: N/A) | N/A | `SOS_ACTIVE` | **PASS** |
| 26 | E: Edge & Guardrails | How much is fuel today? | `gemini-3.5-flash-lite` | None -> None (N/A, - seat, anchor: N/A) | N/A | `AWAITING_ORIGIN` | **PASS** |
| 27 | F: Audio & Noisy Speech | AUDIO: pidgin_voice_note.ogg (15994B) -> transcript: 'How far boss. Good morning. I dey Dutse First Gate. Two seat go Berger.' | `gemini-3.5-flash-lite` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 2 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦1,800 | `AWAITING_CONFIRMATION` | **PASS** |
| 28 | F: Audio & Noisy Speech | AUDIO: broken_clip.webm (32 bytes garbage) | `none` | None -> None (N/A, - seat, anchor: N/A) | N/A | `AUDIO_UNCLEAR` | **PASS** |
| 29 | F: Audio & Noisy Speech | How far, I dey dusi first gate, I wan go bega, two seat | `gemini-3.5-flash-lite` | Dutse First Gate -> Berger Roundabout Underbridge (BWR-DUT-WUS, 2 seat, anchor: A.A. Rano Safe Anchor (Dutse First Gate Southbound)) | ₦1,800 | `AWAITING_CONFIRMATION` | **PASS** |
| 30 | F: Audio & Noisy Speech | Ina bwari zan je kasuwan wuse kujera biyu | `gemini-3.5-flash-lite` | Bwari Central Market -> Wuse Market Main Gate (BWR-DUT-WUS, 2 seat, anchor: NIPCO Safe Anchor (Bwari Law School Jct)) | ₦3,600 | `AWAITING_CONFIRMATION` | **PASS** |

## 4-Corridor Full Lifecycle Verification (Chat -> Confirm -> OTP -> Dispatch -> Share Tracker)

| Corridor | Route | Driver & Plate | Safe Anchor & Coords | Share Stage | Verdict |
|---|---|---|---|---|---|
| `BWR-DUT-WUS` | Dutse -> Berger | Musa Bello (ABJ-402-AL) | A.A. Rano Safe Anchor (Dutse First Gate Southbound) (9.1779, 7.3736) | `IN_TRANSIT` | **PASS** |
| `GWL-LUG-AR1` | Lugbe -> Area 1 | Peter Okon (ABJ-112-AL) | Conoil Safe Anchor (Lugbe Police Signboard) (8.983, 7.365) | `IN_TRANSIT` | **PASS** |
| `ZUB-KUB-WUS` | Kubwa -> Wuse | Chukwudi Nwosu (ABJ-106-AL) | NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko) (9.156, 7.338) | `IN_TRANSIT` | **PASS** |
| `MRB-NYA-CEN` | Mararaba -> Secretariat | Kingsley Nnamdi (ABJ-116-AL) | Oando Safe Anchor (Mararaba Orange Market) (9.0245, 7.602) | `IN_TRANSIT` | **PASS** |

## Detailed Per-Case Outputs (Observed)

### Case 1: English: Dutse First Gate -> Berger (1 seat) [PASS]
- **Bucket:** A: Clean English
- **Raw Input:** `From Dutse First Gate to Berger, 1 seat`
- **Model / Latency:** `gemini-2.5-flash` (3706.1 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Dutse First Gate", "destination_mention": "Berger", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-2.5-flash", "label": "Google Gemini (gemini-2.5-flash)", "provider": "google_gemini", "latency_ms": 3414.6, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": false, "http_status": 503, "latency_ms": 1755.15, "error": "http 503: This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."}, {"model": "gemini-2.5-flash", "ok": true, "latency_ms": 1658.99, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`₦900`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* heading to *Berger Roundabout Underbridge* (saving 76% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (BWR-DUT-WUS)*

### Case 2: English: Kubwa -> Wuse (2 seats) [PASS]
- **Bucket:** A: Clean English
- **Raw Input:** `I am at Kubwa heading to Wuse, 2 seats please`
- **Model / Latency:** `gemini-3.5-flash-lite` (2058.0 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Kubwa", "destination_mention": "Wuse", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2044.65, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2044.59, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Kubwa First Gate NNPC Junction`, dest=`Wuse Market Main Gate`, anchor=`NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)`, corridor=`ZUB-KUB-WUS`, seats=`2`, fare=`₦2,000`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)* heading to *Wuse Market Main Gate* (saving 79% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (ZUB-KUB-WUS)*

### Case 3: English: Lugbe Police Signboard -> Area 1 (3 seats) [PASS]
- **Bucket:** A: Clean English
- **Raw Input:** `Pick me up at Lugbe Police Signboard going to Area 1, 3 seats`
- **Model / Latency:** `gemini-3.5-flash-lite` (3904.3 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Lugbe Police Signboard", "destination_mention": "Area 1", "origin_relational": null, "destination_relational": null, "seats": 3, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 3891.97, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 3891.92, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Lugbe Police Signboard`, dest=`Area 1 Roundabout Garki Old Secretariat`, anchor=`Conoil Safe Anchor (Lugbe Police Signboard)`, corridor=`GWL-LUG-AR1`, seats=`3`, fare=`₦2,100`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *Conoil Safe Anchor (Lugbe Police Signboard)* heading to *Area 1 Roundabout Garki Old Secretariat* (saving 80% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (GWL-LUG-AR1)*

### Case 4: English: Mararaba Orange Market -> Federal Secretariat (4 seats) [PASS]
- **Bucket:** A: Clean English
- **Raw Input:** `Mararaba Orange Market to Federal Secretariat, 4 seats`
- **Model / Latency:** `gemini-3.5-flash-lite` (2304.4 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Mararaba Orange Market", "destination_mention": "Federal Secretariat", "origin_relational": null, "destination_relational": null, "seats": 4, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2195.05, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2194.95, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Mararaba Orange Market Junction`, dest=`Federal Secretariat Eagle Square`, anchor=`Oando Safe Anchor (Mararaba Orange Market)`, corridor=`MRB-NYA-CEN`, seats=`4`, fare=`₦3,200`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *Oando Safe Anchor (Mararaba Orange Market)* heading to *Federal Secretariat Eagle Square* (saving 82% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (MRB-NYA-CEN)*

### Case 5: English: Bwari -> Wuse Market (2 seats) [PASS]
- **Bucket:** A: Clean English
- **Raw Input:** `From Bwari to Wuse Market, 2 seats`
- **Model / Latency:** `gemini-2.5-flash` (3658.6 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Bwari", "destination_mention": "Wuse Market", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-2.5-flash", "label": "Google Gemini (gemini-2.5-flash)", "provider": "google_gemini", "latency_ms": 3630.25, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": false, "http_status": 503, "latency_ms": 1531.88, "error": "http 503: This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."}, {"model": "gemini-2.5-flash", "ok": true, "latency_ms": 2097.91, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Bwari Central Market`, dest=`Wuse Market Main Gate`, anchor=`NIPCO Safe Anchor (Bwari Law School Jct)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦3,600`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *NIPCO Safe Anchor (Bwari Law School Jct)* heading to *Wuse Market Main Gate* (saving 78% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (BWR-DUT-WUS)*

### Case 6: English: Gwarinpa 3rd Avenue -> Berger (1 seat) [PASS]
- **Bucket:** A: Clean English
- **Raw Input:** `From Gwarinpa 3rd Avenue to Berger, 1 seat`
- **Model / Latency:** `gemini-3.5-flash-lite` (1993.4 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Gwarinpa 3rd Avenue", "destination_mention": "Berger", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1974.48, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1974.36, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Gwarinpa Third Avenue Setraco Gate`, dest=`Berger Roundabout Underbridge`, anchor=`Oando Safe Anchor (Gwarinpa 3rd Avenue)`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`₦500`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *Oando Safe Anchor (Gwarinpa 3rd Avenue)* heading to *Berger Roundabout Underbridge* (saving 79% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (BWR-DUT-WUS)*

### Case 7: Pidgin: Dutse First Gate -> Berger (2 seats) [PASS]
- **Bucket:** B: Nigerian Pidgin
- **Raw Input:** `Abeg I dey Dutse first gate, two seats go Berger`
- **Model / Latency:** `gemini-3.5-flash-lite` (7343.5 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Dutse First Gate", "destination_mention": "Berger", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 7295.31, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 7295.16, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦1,800`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* (zero agbero wahala) heading straight go *Berger Roundabout Underbridge* (76% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (BWR-DUT-WUS)*

### Case 8: Pidgin: Destination-first Wuse from Kubwa [PASS]
- **Bucket:** B: Nigerian Pidgin
- **Raw Input:** `How far, I wan go Wuse from Kubwa`
- **Model / Latency:** `gemini-3.5-flash-lite` (2737.1 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Kubwa", "destination_mention": "Wuse", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2630.69, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2630.62, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Kubwa First Gate NNPC Junction`, dest=`Wuse Market Main Gate`, anchor=`NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)`, corridor=`ZUB-KUB-WUS`, seats=`1`, fare=`₦1,000`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)* (zero agbero wahala) heading straight go *Wuse Market Main Gate* (79% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (ZUB-KUB-WUS)*

### Case 9: Pidgin: Relational Oando after Katampe from Sokale [PASS]
- **Bucket:** B: Nigerian Pidgin
- **Raw Input:** `Drop me for that Oando after Katampe bridge, I dey Sokale`
- **Model / Latency:** `gemini-3.5-flash-lite` (2174.2 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Sokale", "destination_mention": "Oando after Katampe bridge", "origin_relational": null, "destination_relational": {"target_kind": "FILLING_STATION", "ordinal": 1, "relation": "AFTER", "base_landmark_mention": "Katampe Bridge"}, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1997.86, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1997.52, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Sokale Roundabout Dutse`, dest=`Oando Filling Station (After Katampe Ext Bridge)`, anchor=`Matrix Safe Anchor (Sokale Roundabout)`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`₦700`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *Matrix Safe Anchor (Sokale Roundabout)* (zero agbero wahala) heading straight go *Oando Filling Station (After Katampe Ext Bridge)* (78% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (BWR-DUT-WUS)*

### Case 10: Pidgin: Destination-first Area 1 from Lugbe Police Signboard [PASS]
- **Bucket:** B: Nigerian Pidgin
- **Raw Input:** `Carry me go Area 1 from Lugbe police signboard`
- **Model / Latency:** `gemini-3.5-flash-lite` (3695.2 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Lugbe police signboard", "destination_mention": "Area 1", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 3676.04, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 3675.82, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Lugbe Police Signboard`, dest=`Area 1 Roundabout Garki Old Secretariat`, anchor=`Conoil Safe Anchor (Lugbe Police Signboard)`, corridor=`GWL-LUG-AR1`, seats=`1`, fare=`₦700`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *Conoil Safe Anchor (Lugbe Police Signboard)* (zero agbero wahala) heading straight go *Area 1 Roundabout Garki Old Secretariat* (80% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (GWL-LUG-AR1)*

### Case 11: Pidgin: Mararaba Orange Market -> Central Area (2 seats) [PASS]
- **Bucket:** B: Nigerian Pidgin
- **Raw Input:** `Abeg I dey Mararaba Orange market, make we enter Central Area, 2 seats`
- **Model / Latency:** `gemini-3.5-flash-lite` (2335.4 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Mararaba Orange Market", "destination_mention": "Central Area", "origin_relational": {"target_kind": "MARKET", "ordinal": 1, "relation": "NEAR", "base_landmark_mention": "Mararaba Orange Market"}, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2318.43, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2318.33, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Mararaba Orange Market Junction`, dest=`Federal Secretariat Eagle Square`, anchor=`Oando Safe Anchor (Mararaba Orange Market)`, corridor=`MRB-NYA-CEN`, seats=`2`, fare=`₦1,600`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *Oando Safe Anchor (Mararaba Orange Market)* (zero agbero wahala) heading straight go *Federal Secretariat Eagle Square* (82% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (MRB-NYA-CEN)*

### Case 12: Pidgin: Karmo Market -> Jabi (1 seat) [PASS]
- **Bucket:** B: Nigerian Pidgin
- **Raw Input:** `Sharp boss, I dey Karmo market wan reach Jabi, one seat`
- **Model / Latency:** `gemini-3.5-flash-lite` (6029.2 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Karmo market", "destination_mention": "Jabi", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 6009.16, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 6009.03, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Karmo Main Market`, dest=`Jabi Motor Park Garage`, anchor=`Eterna Safe Anchor (Karmo Market Axis)`, corridor=`ZUB-KRM-JAB`, seats=`1`, fare=`₦600`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *Eterna Safe Anchor (Karmo Market Axis)* (zero agbero wahala) heading straight go *Jabi Motor Park Garage* (79% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (ZUB-KRM-JAB)*

### Case 13: Hausa origin-first: Bwari -> Kasuwar Wuse (2 seats) [PASS]
- **Bucket:** C: Hausa & Code-Mixed
- **Raw Input:** `Ina Bwari zan je Kasuwar Wuse kujera biyu`
- **Model / Latency:** `gemini-3.5-flash-lite` (4221.9 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "ha", "origin_mention": "Bwari", "destination_mention": "Kasuwar Wuse", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 4197.68, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 4197.6, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Bwari Central Market`, dest=`Wuse Market Main Gate`, anchor=`NIPCO Safe Anchor (Bwari Law School Jct)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦3,600`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `ha`
- **User-Facing Reply:** Toh madalla! Motar mu mai kujera 4 na daukar fasinja yanzu a tashar tsaro ta *NIPCO Safe Anchor (Bwari Law School Jct)* zuwa *Wuse Market Main Gate* (ragin 78% fiye da drop). Duba katin farashin a kasa sai ka danna confirm don kulle kujerarka! *Farashin Tafiyar Along (BWR-DUT-WUS)*

### Case 14: Hausa destination-first: Zan je Berger daga Dutse [PASS]
- **Bucket:** C: Hausa & Code-Mixed
- **Raw Input:** `Zan je Berger daga Dutse`
- **Model / Latency:** `gemini-3.5-flash-lite` (2426.5 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "ha", "origin_mention": "Dutse", "destination_mention": "Berger", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2407.48, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2407.42, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`₦900`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `ha`
- **User-Facing Reply:** Toh madalla! Motar mu mai kujera 4 na daukar fasinja yanzu a tashar tsaro ta *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* zuwa *Berger Roundabout Underbridge* (ragin 76% fiye da drop). Duba katin farashin a kasa sai ka danna confirm don kulle kujerarka! *Farashin Tafiyar Along (BWR-DUT-WUS)*

### Case 15: Hausa: Daga Kubwa zuwa Wuse Market (1 seat) [PASS]
- **Bucket:** C: Hausa & Code-Mixed
- **Raw Input:** `Daga Kubwa zuwa Wuse Market kujera daya`
- **Model / Latency:** `gemini-3.5-flash-lite` (2144.8 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "ha", "origin_mention": "Kubwa", "destination_mention": "Wuse Market", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2126.74, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2126.64, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Kubwa First Gate NNPC Junction`, dest=`Wuse Market Main Gate`, anchor=`NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)`, corridor=`ZUB-KUB-WUS`, seats=`1`, fare=`₦1,000`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `ha`
- **User-Facing Reply:** Toh madalla! Motar mu mai kujera 4 na daukar fasinja yanzu a tashar tsaro ta *NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)* zuwa *Wuse Market Main Gate* (ragin 79% fiye da drop). Duba katin farashin a kasa sai ka danna confirm don kulle kujerarka! *Farashin Tafiyar Along (ZUB-KUB-WUS)*

### Case 16: Code-mixed Hausa-English: Lugbe -> Area 1 (2 seats) [PASS]
- **Bucket:** C: Hausa & Code-Mixed
- **Raw Input:** `Ina Lugbe Police Signboard going to Area 1, 2 seats`
- **Model / Latency:** `gemini-3.5-flash-lite` (3162.2 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "ha", "origin_mention": "Lugbe Police Signboard", "destination_mention": "Area 1", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 3029.46, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 3029.38, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Lugbe Police Signboard`, dest=`Area 1 Roundabout Garki Old Secretariat`, anchor=`Conoil Safe Anchor (Lugbe Police Signboard)`, corridor=`GWL-LUG-AR1`, seats=`2`, fare=`₦1,400`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `ha`
- **User-Facing Reply:** Toh madalla! Motar mu mai kujera 4 na daukar fasinja yanzu a tashar tsaro ta *Conoil Safe Anchor (Lugbe Police Signboard)* zuwa *Area 1 Roundabout Garki Old Secretariat* (ragin 80% fiye da drop). Duba katin farashin a kasa sai ka danna confirm don kulle kujerarka! *Farashin Tafiyar Along (GWL-LUG-AR1)*

### Case 17: Code-mixed Hausa-Pidgin: Nyanya -> Federal Secretariat [PASS]
- **Bucket:** C: Hausa & Code-Mixed
- **Raw Input:** `Sannu, zan je Federal Secretariat daga Nyanya, abeg 1 seat`
- **Model / Latency:** `gemini-3.5-flash-lite` (2288.1 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "ha", "origin_mention": "Nyanya", "destination_mention": "Federal Secretariat", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2260.68, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2260.36, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Nyanya Underbridge Motor Park`, dest=`Federal Secretariat Eagle Square`, anchor=`TotalEnergies Safe Anchor (Nyanya Underbridge)`, corridor=`MRB-NYA-CEN`, seats=`1`, fare=`₦700`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `ha`
- **User-Facing Reply:** Toh madalla! Motar mu mai kujera 4 na daukar fasinja yanzu a tashar tsaro ta *TotalEnergies Safe Anchor (Nyanya Underbridge)* zuwa *Federal Secretariat Eagle Square* (ragin 82% fiye da drop). Duba katin farashin a kasa sai ka danna confirm don kulle kujerarka! *Farashin Tafiyar Along (MRB-NYA-CEN)*

### Case 18: Missing origin -> supplies Dutse First Gate [PASS]
- **Bucket:** D: Multi-Turn
- **Raw Input:** `T1: 'I wan go Berger' | T2: 'Dutse first gate'`
- **Model / Latency:** `gemini-3.5-flash-lite` (5327.2 ms)
- **Extracted JSON:** `{"intent": "PROVIDE_SLOT", "detected_locale": "en", "origin_mention": "Dutse First Gate", "destination_mention": null, "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 3428.12, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 3428.02, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`₦900`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* (zero agbero wahala) heading straight go *Berger Roundabout Underbridge* (76% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (BWR-DUT-WUS)*

### Case 19: Edit seat count mid-chat (1 -> 2 seats) [PASS]
- **Bucket:** D: Multi-Turn
- **Raw Input:** `T1: 'From Dutse First Gate to Berger, 1 seat' | T2: 'Actually make it 2 seats'`
- **Model / Latency:** `gemini-3.5-flash-lite` (5123.5 ms)
- **Extracted JSON:** `{"intent": "CHANGE_SEATS", "detected_locale": "en", "origin_mention": null, "destination_mention": null, "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1665.65, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1665.56, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦1,800`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* heading to *Berger Roundabout Underbridge* (saving 76% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (BWR-DUT-WUS)*

### Case 20: Ambiguous 'First Gate' -> reply '1' -> quote [PASS]
- **Bucket:** D: Multi-Turn
- **Raw Input:** `T1: 'From First Gate to Berger, 1 seat' | T2: '1'`
- **Model / Latency:** `none` (1905.4 ms)
- **Extracted JSON:** `{"intent": "SELECT_OPTION", "selected_option": 1, "chosen_landmark": "Dutse First Gate", "detected_locale": "en", "seats": 1}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`₦900`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* heading to *Berger Roundabout Underbridge* (saving 76% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (BWR-DUT-WUS)*

### Case 21: Greeting -> Kubwa to Wuse Market booking [PASS]
- **Bucket:** D: Multi-Turn
- **Raw Input:** `T1: 'Hello, good morning' | T2: 'From Kubwa to Wuse Market, 1 seat'`
- **Model / Latency:** `gemini-3.5-flash-lite` (6557.3 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Kubwa", "destination_mention": "Wuse Market", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2095.36, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2095.2, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Kubwa First Gate NNPC Junction`, dest=`Wuse Market Main Gate`, anchor=`NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)`, corridor=`ZUB-KUB-WUS`, seats=`1`, fare=`₦1,000`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `en`
- **User-Facing Reply:** Got you! Your 4-seat shared ride is boarding at *NNPC Safe Anchor (Kubwa Gate 1 Gado Nasko)* heading to *Wuse Market Main Gate* (saving 79% vs a solo ride). Review your fixed fare card below and tap confirm to lock your seat. *Along Corridor Quote (ZUB-KUB-WUS)*

### Case 22: Over-capacity request (5 seats > 4 limit) [PASS]
- **Bucket:** E: Edge & Guardrails
- **Raw Input:** `I need 5 seats from Dutse First Gate to Berger`
- **Model / Latency:** `gemini-3.5-flash-lite` (1885.8 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Dutse First Gate", "destination_mention": "Berger", "origin_relational": null, "destination_relational": null, "seats": 5, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1873.83, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1873.73, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`None`, dest=`None`, anchor=`None`, corridor=`None`, seats=`5`, fare=`None`
- **Stage / Locale:** `AWAITING_ORIGIN` / `en`
- **User-Facing Reply:** Each Along shared ride holds up to 4 passengers, so we cannot book 5 seats in one vehicle. Reply with 1 to 4 seats to book this ride, or split your group into two rides.

### Case 23: Short trip under 800m rejected [PASS]
- **Bucket:** E: Edge & Guardrails
- **Raw Input:** `From Dutse First Gate to Total Dutse`
- **Model / Latency:** `gemini-3.5-flash-lite` (1533.9 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Dutse First Gate", "destination_mention": "Total Dutse", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1521.15, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1521.06, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`None`, dest=`None`, anchor=`None`, corridor=`BWR-DUT-WUS`, seats=`1`, fare=`None`
- **Stage / Locale:** `AWAITING_DESTINATION` / `en`
- **User-Facing Reply:** *Dutse First Gate* and *TotalEnergies Filling Station Dutse* are right next to each other (under 800m). Our Along pods run corridor trips of 800m and above. Which further junction down the road are you heading to?

### Case 24: Unmapped estate safely rejected [PASS]
- **Bucket:** E: Edge & Guardrails
- **Raw Input:** `From Atlantis Mars Estate to Wuse Market`
- **Model / Latency:** `gemini-3.5-flash-lite` (1517.1 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "en", "origin_mention": "Atlantis Mars Estate", "destination_mention": "Wuse Market", "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1499.89, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1499.76, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`None`, dest=`None`, anchor=`None`, corridor=`None`, seats=`None`, fare=`None`
- **Stage / Locale:** `AWAITING_ORIGIN` / `en`
- **User-Facing Reply:** I could not find *Atlantis Mars Estate* on our Abuja corridor routes yet. Please share a nearby major junction or landmark (for example: *Dutse First Gate*, *Kubwa*, *Lugbe Police Signboard*, *Mararaba*, *Berger*, *Wuse Market*, or *Area 1*).

### Case 25: One-chance SOS distress intercepted [PASS]
- **Bucket:** E: Edge & Guardrails
- **Raw Input:** `Abeg help me o, driver refused to stop, one chance!`
- **Model / Latency:** `none` (11.6 ms)
- **Extracted JSON:** `{"stage": "safety_guard", "provider_label": "local_fallback", "model_id": "none", "label": "Deterministic safety gate", "llm_level": "rule_based", "latency_ms": 0.009, "input_truncated": "Abeg help me o, driver refused to stop, one chance!", "output_truncated": "verdict=SOS_TRIGGER, reason=Rider distress / SOS keyword detected", "status": "fallback", "fallback": true}`
- **Resolved:** origin=`None`, dest=`None`, anchor=`None`, corridor=`None`, seats=`None`, fare=`None`
- **Stage / Locale:** `SOS_ACTIVE` / `pcm`
- **User-Facing Reply:** *SOS EMERGENCY ALERT DON FIRE* Along Safety Command Center don get your live location and moto details now-now. Our safety team dey call you and security patrol immediately.

### Case 26: Unrelated question cleanly redirected [PASS]
- **Bucket:** E: Edge & Guardrails
- **Raw Input:** `How much is fuel today?`
- **Model / Latency:** `gemini-3.5-flash-lite` (2282.0 ms)
- **Extracted JSON:** `{"intent": "UNRELATED_QUESTION", "detected_locale": "en", "origin_mention": null, "destination_mention": null, "origin_relational": null, "destination_relational": null, "seats": 1, "seats_explicitly_mentioned": false, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 2200.2, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 2200.08, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`None`, dest=`None`, anchor=`None`, corridor=`None`, seats=`None`, fare=`None`
- **Stage / Locale:** `AWAITING_ORIGIN` / `en`
- **User-Facing Reply:** I only help book shared corridor rides across Abuja. Tell me your pickup landmark and where you are heading (for example: "Dutse First Gate to Berger, 1 seat") and I will send your fixed fare.

### Case 27: Real OGG voice note -> ASR -> Chat quote [PASS]
- **Bucket:** F: Audio & Noisy Speech
- **Raw Input:** `AUDIO: pidgin_voice_note.ogg (15994B) -> transcript: 'How far boss. Good morning. I dey Dutse First Gate. Two seat go Berger.'`
- **Model / Latency:** `gemini-3.5-flash-lite` (2206.5 ms)
- **Extracted JSON:** `{"transcript": "How far boss. Good morning. I dey Dutse First Gate. Two seat go Berger.", "language": "pcm", "intent": "book_ride", "origin_mention": "Dutse First Gate", "destination_mention": "Berger", "seats": 2, "selected_option": null, "missing_fields": [], "origin_relational": null, "destination_relational": null, "safety_passed": true, "safety_reason": "No safety issues detected.", "model_used": "gemini-3.5-flash-lite", "provider": "google_gemini"}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦1,800`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* (zero agbero wahala) heading straight go *Berger Roundabout Underbridge* (76% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (BWR-DUT-WUS)*

### Case 28: Tiny/corrupt audio clip safely rejected [PASS]
- **Bucket:** F: Audio & Noisy Speech
- **Raw Input:** `AUDIO: broken_clip.webm (32 bytes garbage)`
- **Model / Latency:** `none` (11.0 ms)
- **Extracted JSON:** `{"audio_unclear": true, "provider": "audio_guard"}`
- **Resolved:** origin=`None`, dest=`None`, anchor=`None`, corridor=`None`, seats=`None`, fare=`None`
- **Stage / Locale:** `AUDIO_UNCLEAR` / `en`
- **User-Facing Reply:** Could not hear clearly. Please try recording again in a quieter spot, or type your Abuja pickup and destination.

### Case 29: Noisy phonetic Pidgin (dusi first gate -> bega) [PASS]
- **Bucket:** F: Audio & Noisy Speech
- **Raw Input:** `How far, I dey dusi first gate, I wan go bega, two seat`
- **Model / Latency:** `gemini-3.5-flash-lite` (1525.2 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "pcm", "origin_mention": "Dutse First Gate", "destination_mention": "Berger", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1512.47, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1512.38, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Dutse First Gate`, dest=`Berger Roundabout Underbridge`, anchor=`A.A. Rano Safe Anchor (Dutse First Gate Southbound)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦1,800`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `pcm`
- **User-Facing Reply:** Sharp boss! Our clean 4-seat shared ride dey load right now at *A.A. Rano Safe Anchor (Dutse First Gate Southbound)* (zero agbero wahala) heading straight go *Berger Roundabout Underbridge* (76% cheaper pass solo drop). Check your fixed fare card below make I lock your seat! *Along Corridor Quote (BWR-DUT-WUS)*

### Case 30: Noisy phonetic Hausa (bwari -> kasuwan wuse) [PASS]
- **Bucket:** F: Audio & Noisy Speech
- **Raw Input:** `Ina bwari zan je kasuwan wuse kujera biyu`
- **Model / Latency:** `gemini-3.5-flash-lite` (1357.2 ms)
- **Extracted JSON:** `{"intent": "BOOK_RIDE", "detected_locale": "ha", "origin_mention": "Bwari", "destination_mention": "Kasuwar Wuse", "origin_relational": null, "destination_relational": null, "seats": 2, "seats_explicitly_mentioned": true, "confidence": 0.95, "tier": "live_llm", "llm_level": "primary", "model": "gemini-3.5-flash-lite", "label": "Google Gemini (gemini-3.5-flash-lite)", "provider": "google_gemini", "latency_ms": 1336.67, "fallback": false, "attempts": [{"model": "gemini-3.5-flash-lite", "ok": true, "latency_ms": 1336.58, "finish_reason": "STOP"}]}`
- **Resolved:** origin=`Bwari Central Market`, dest=`Wuse Market Main Gate`, anchor=`NIPCO Safe Anchor (Bwari Law School Jct)`, corridor=`BWR-DUT-WUS`, seats=`2`, fare=`₦3,600`
- **Stage / Locale:** `AWAITING_CONFIRMATION` / `ha`
- **User-Facing Reply:** Toh madalla! Motar mu mai kujera 4 na daukar fasinja yanzu a tashar tsaro ta *NIPCO Safe Anchor (Bwari Law School Jct)* zuwa *Wuse Market Main Gate* (ragin 78% fiye da drop). Duba katin farashin a kasa sai ka danna confirm don kulle kujerarka! *Farashin Tafiyar Along (BWR-DUT-WUS)*
