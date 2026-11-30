# 3-minute demo video script

Record the screen in Chrome with the microphone on. Keep it under 3:00.

| Time | Show | Say |
|------|------|-----|
| 0:00-0:20 | Title slide / app open | "In India, many people can't use typed, English-only health apps. Aarogya Voice lets you get triage advice and book a health-centre visit just by speaking." |
| 0:20-1:10 | English run: say "I have fever for three days" → "yes" → "second" → "My name is Ravi" | Point out: urgent advice, spoken slots, booking ID read aloud. |
| 1:10-1:50 | Reset, tap తెలుగు, speak Telugu: "కడుపు నొప్పి" → "అవును" → "మూడో" → "నా పేరు లక్ష్మి" | "Same flow in Telugu. Language is also auto-detected from speech." |
| 1:50-2:15 | Reset, Hindi: "सीने में दर्द है" | "For danger signs it stops and tells the user to call 108 immediately." |
| 2:15-2:40 | Open `/api/appointments` in a tab | "Bookings are saved and slots can't be double-booked; only non-personal data is exposed." |
| 2:40-3:00 | Terminal: `docker compose up` | "No API keys needed, runs with one command. Next: ABDM integration and clinician-reviewed protocols." |
