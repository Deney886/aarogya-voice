import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import engine

SLOTS = ["10:00 AM", "11:30 AM", "4:00 PM"]


class TriageTests(unittest.TestCase):
    def test_emergency(self):
        for t in ["I have chest pain", "he can't breathe", "मुझे सांस नहीं आ रही", "ఛాతీ నొప్పి ఉంది", "snake bite"]:
            self.assertEqual(engine.triage(t), "emergency", t)

    def test_mild(self):
        for t in ["I have a cold and cough", "सिरदर्द है", "తలనొప్పి ఉంది", "fever since 1 day"]:
            self.assertEqual(engine.triage(t), "mild", t)

    def test_urgent(self):
        for t in ["stomach pain", "fever for 3 days", "बुखार तीन दिन से", "జ్వరం 4 రోజులు", "vomiting"]:
            self.assertEqual(engine.triage(t), "urgent", t)

    def test_unknown(self):
        self.assertEqual(engine.triage("hello there"), "unknown")


class FlowTests(unittest.TestCase):
    def run_flow(self, lang, turns):
        s = engine.new_session(lang)
        action = None
        reply = ""
        for t in turns:
            reply, action = engine.step(s, t, SLOTS)
        return s, reply, action

    def test_full_booking_english(self):
        s, reply, action = self.run_flow("en", ["I have fever for 3 days", "yes", "second", "my name is Ravi Kumar"])
        self.assertEqual(s["stage"], "done")
        self.assertEqual(action["book"]["slot"], "11:30 AM")
        self.assertEqual(action["book"]["name"], "Ravi Kumar")
        self.assertIn(action["book"]["id"], reply)

    def test_full_booking_hindi(self):
        s, reply, action = self.run_flow("hi", ["मुझे पेट में दर्द है", "हाँ", "पहला", "मेरा नाम सीता"])
        self.assertEqual(s["stage"], "done")
        self.assertEqual(action["book"]["slot"], "10:00 AM")
        self.assertEqual(s["lang"], "hi")

    def test_full_booking_telugu(self):
        s, reply, action = self.run_flow("te", ["కడుపు నొప్పి", "అవును", "మూడో", "నా పేరు లక్ష్మి"])
        self.assertEqual(s["stage"], "done")
        self.assertEqual(action["book"]["slot"], "4:00 PM")
        self.assertEqual(s["lang"], "te")

    def test_emergency_stops_flow(self):
        s, reply, action = self.run_flow("en", ["chest pain"])
        self.assertEqual(s["stage"], "ended")
        self.assertIn("108", reply)
        self.assertIsNone(action)

    def test_decline(self):
        s, reply, _ = self.run_flow("en", ["cold", "no"])
        self.assertEqual(s["stage"], "ended")

    def test_time_by_hour(self):
        s, _, _ = self.run_flow("en", ["cough", "yes", "4"])
        self.assertEqual(s["slot"], "4:00 PM")

    def test_retries(self):
        s = engine.new_session("en")
        r, _ = engine.step(s, "blah", SLOTS)
        self.assertEqual(s["stage"], "symptom")
        engine.step(s, "blah", SLOTS)
        engine.step(s, "blah", SLOTS)
        self.assertEqual(s["stage"], "offer")


if __name__ == "__main__":
    unittest.main()
