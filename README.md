# Aarogya Voice (आरोग्य वॉइस · ఆరోగ్య వాయిస్)

**Theme:** Healthcare access · **Core flow:** speak your symptoms → get triage advice → book a health-centre slot → all by voice, in English, Hindi or Telugu.

## The problem
Rural and first-time smartphone users in India often cannot navigate typed forms or English-only apps to find care. Delays in recognising danger signs and in booking a visit cost lives. Aarogya Voice replaces the form with a short spoken conversation.

## What the prototype does (one flow, end to end)
1. Greets the user in their language and asks what is troubling them.
2. Triage by rules: **emergency** (chest pain, breathing trouble, snake bite, stroke signs…) → tells them to call **108** immediately and stops; **urgent** (pain, vomiting, fever ≥ 3 days…) → see a doctor within a day; **mild** → self-care advice.
3. Offers to book. Reads out tomorrow's free slots; the user says "first", "second", "4 o'clock", "morning"…
4. Asks for the name, saves the appointment, and speaks the booking ID.
5. Slots are unique: a taken slot is never offered twice.

Language switches automatically if the user speaks Hindi or Telugu (script detection).

## Run it (no keys, no secrets)
```bash
docker compose up --build
# open http://localhost:8000 in Chrome or Edge
```
Without Docker: `python3 server.py` (Python 3.9+, standard library only).

Voice uses the browser's built-in Web Speech API (speech recognition and speech synthesis), so **no API keys are needed**. Use Chrome/Edge for the microphone; `localhost` counts as a secure context. Other browsers still work through the text box. Telugu/Hindi speech output depends on the voices installed on the device.

## Environment variables (all optional)
| Name | Default | Purpose |
|------|---------|---------|
| `PORT` | `8000` | HTTP port |
| `DB_PATH` | `/data/aarogya.db` (Docker) | SQLite file for appointments |

## Tests
```bash
python3 -m unittest discover -s tests -p "test_engine.py"
python3 tests/smoke_http.py     # starts the server and runs a full booking over HTTP
```

## Layout
- `engine.py`: dialogue state machine, multilingual triage and slot/name parsing (pure Python)
- `server.py`: stdlib HTTP server + SQLite persistence (`POST /api/turn`, `GET /api/appointments`, `GET /healthz`)
- `static/index.html`: voice-first UI (big mic button, hands-free loop, text fallback)

## Honest limits
- Triage is a rule-based keyword demo, **not a medical diagnosis**; always shows 108 for emergencies.
- Speech accuracy depends on the browser's recogniser and the device's voices.
- Slots and the health centre are demo data. A real launch would integrate state health-booking systems (e.g. ABDM/ABHA) and add clinician-reviewed triage protocols.
- Only three languages today; the engine's message and keyword tables are designed to add more.

## Privacy
Only name, chosen slot, language, symptom text and triage level are stored locally in SQLite. The public `/api/appointments` view exposes only ID, date, slot and level.
