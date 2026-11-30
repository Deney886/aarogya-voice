"""Aarogya Voice - dialogue engine.

Pure-Python, dependency-free, rule-based. Handles English, Hindi and Telugu
(native script + common romanised words). No API keys, no network.

Flow: symptom -> triage -> (offer booking) -> slot -> name -> booked
"""
import random
import re

LANGS = ("en", "hi", "te")

MSG = {
    "greet": {
        "en": "Namaste. Tell me what is troubling you.",
        "hi": "नमस्ते। बताइए, आपको क्या तकलीफ़ है?",
        "te": "నమస్కారం. మీకు ఏం ఇబ్బందిగా ఉందో చెప్పండి.",
    },
    "emergency": {
        "en": "This may be an emergency. Please call 108 right now or go to the nearest hospital. Do not wait.",
        "hi": "यह आपातकाल हो सकता है। अभी 108 पर कॉल करें या नज़दीकी अस्पताल जाएँ। इंतज़ार न करें।",
        "te": "ఇది అత్యవసర పరిస్థితి కావచ్చు. వెంటనే 108 కి కాల్ చేయండి లేదా దగ్గరలోని ఆసుపత్రికి వెళ్లండి. ఆలస్యం చేయకండి.",
    },
    "urgent": {
        "en": "Please see a doctor within a day.",
        "hi": "कृपया एक दिन के अंदर डॉक्टर को दिखाएँ।",
        "te": "దయచేసి ఒక రోజులో డాక్టర్‌ని కలవండి.",
    },
    "mild": {
        "en": "This sounds mild. Rest and drink plenty of fluids. See a doctor if it gets worse.",
        "hi": "यह हल्का लगता है। आराम करें और खूब पानी पिएँ। बढ़े तो डॉक्टर को दिखाएँ।",
        "te": "ఇది తేలికపాటిగా అనిపిస్తోంది. విశ్రాంతి తీసుకోండి, ఎక్కువ నీళ్లు తాగండి. పెరిగితే డాక్టర్‌ని కలవండి.",
    },
    "ask_book": {
        "en": "Shall I book an appointment at the health centre?",
        "hi": "क्या मैं स्वास्थ्य केंद्र में अपॉइंटमेंट बुक कर दूँ?",
        "te": "ఆరోగ్య కేంద్రంలో అపాయింట్‌మెంట్ బుక్ చేయమంటారా?",
    },
    "retry_symptom": {
        "en": "Sorry, I did not catch that. Please tell me your symptoms, for example fever, cough or stomach pain.",
        "hi": "माफ़ कीजिए, समझ नहीं आया। कृपया अपने लक्षण बताइए, जैसे बुखार, खांसी या पेट दर्द।",
        "te": "క్షమించండి, అర్థం కాలేదు. మీ లక్షణాలు చెప్పండి, ఉదాహరణకు జ్వరం, దగ్గు లేదా కడుపు నొప్పి.",
    },
    "retry_yesno": {
        "en": "Please say yes or no.",
        "hi": "कृपया हाँ या नहीं बोलिए।",
        "te": "దయచేసి అవును లేదా వద్దు అని చెప్పండి.",
    },
    "slots": {
        "en": "Tomorrow I have {slots}. Which one would you like? Say first, second or third.",
        "hi": "कल मेरे पास {slots} उपलब्ध हैं। कौन सा चाहिए? पहला, दूसरा या तीसरा बोलिए।",
        "te": "రేపు {slots} ఖాళీగా ఉన్నాయి. ఏది కావాలి? మొదటిది, రెండోది లేదా మూడోది అని చెప్పండి.",
    },
    "retry_slot": {
        "en": "Sorry, which slot? Say first, second or third.",
        "hi": "माफ़ कीजिए, कौन सा समय? पहला, दूसरा या तीसरा बोलिए।",
        "te": "క్షమించండి, ఏ సమయం? మొదటిది, రెండోది లేదా మూడోది అని చెప్పండి.",
    },
    "ask_name": {
        "en": "Okay, {slot}. May I have your name?",
        "hi": "ठीक है, {slot}। आपका नाम क्या है?",
        "te": "సరే, {slot}. మీ పేరు చెప్పండి.",
    },
    "retry_name": {
        "en": "Sorry, please say your name again.",
        "hi": "माफ़ कीजिए, कृपया अपना नाम फिर से बताइए।",
        "te": "క్షమించండి, మీ పేరు మళ్లీ చెప్పండి.",
    },
    "booked": {
        "en": "Done, {name}. Your appointment is booked for tomorrow at {slot}. Your booking I D is {bid}. Please carry your Aadhaar or ABHA card.",
        "hi": "हो गया, {name}। आपकी अपॉइंटमेंट कल {slot} पर बुक हो गई है। आपका बुकिंग आई डी {bid} है। कृपया आधार या आभा कार्ड साथ लाएँ।",
        "te": "అయింది {name}. మీ అపాయింట్‌మెంట్ రేపు {slot} కి బుక్ అయింది. మీ బుకింగ్ ఐడి {bid}. దయచేసి ఆధార్ లేదా ఆభా కార్డు తీసుకురండి.",
    },
    "declined": {
        "en": "No problem. Take care, and call 104 for free health advice anytime.",
        "hi": "कोई बात नहीं। ध्यान रखिए, कभी भी मुफ़्त स्वास्थ्य सलाह के लिए 104 पर कॉल करें।",
        "te": "పర్వాలేదు. జాగ్రత్తగా ఉండండి, ఎప్పుడైనా ఉచిత ఆరోగ్య సలహా కోసం 104 కి కాల్ చేయండి.",
    },
    "taken": {
        "en": "Sorry, that slot was just taken. Please choose another one.",
        "hi": "माफ़ कीजिए, वह समय अभी भर गया। कृपया दूसरा चुनिए।",
        "te": "క్షమించండి, ఆ సమయం ఇప్పుడే బుక్ అయింది. వేరేది ఎంచుకోండి.",
    },
    "noslots": {
        "en": "Sorry, no slots are free tomorrow. Please call 104 for help.",
        "hi": "माफ़ कीजिए, कल कोई समय खाली नहीं है। मदद के लिए 104 पर कॉल करें।",
        "te": "క్షమించండి, రేపు ఖాళీ సమయాలు లేవు. సహాయం కోసం 104 కి కాల్ చేయండి.",
    },
    "ended": {
        "en": "This conversation is finished. Tap the reset button to start again.",
        "hi": "यह बातचीत पूरी हो गई है। फिर से शुरू करने के लिए रीसेट दबाइए।",
        "te": "ఈ సంభాషణ పూర్తయింది. మళ్లీ మొదలుపెట్టడానికి రీసెట్ నొక్కండి.",
    },
}

# ---------------------------------------------------------------- keywords
EMERGENCY = [
    "chest pain", "heart attack", "breath", "unconscious", "fainted", "seizure",
    "fits", "heavy bleeding", "bleeding a lot", "snake", "stroke", "drooping",
    "poison", "swallowed",
    "सीने में दर्द", "सीने मे दर्द", "सांस", "साँस", "बेहोश", "दौरा", "खून बहुत",
    "सांप", "साँप", "ज़हर", "जहर", "लकवा",
    "seene mein dard", "saans", "behosh", "chhati",
    "ఛాతీ నొప్పి", "ఛాతిలో", "ఛాతీలో", "శ్వాస", "ఊపిరి", "స్పృహ", "మూర్ఛ",
    "రక్తస్రావం", "పాము", "విషం", "పక్షవాతం",
]

MILD = [
    "headache", "cold", "cough", "sore throat", "body ache", "sneez", "tired",
    "सिरदर्द", "सिर दर्द", "सर्दी", "खांसी", "खाँसी", "गले में खराश", "थकान", "बदन दर्द",
    "sar dard", "khansi", "sardi",
    "తలనొప్పి", "జలుబు", "దగ్గు", "గొంతు నొప్పి", "అలసట", "ఒళ్ళు నొప్పులు",
]

FEVER = ["fever", "temperature", "बुखार", "bukhar", "జ్వరం", "jwaram"]

URGENT = [
    "vomit", "diarrh", "loose motion", "pain", "rash", "blood", "swelling",
    "infection", "dengue", "malaria", "jaundice", "pregnan", "baby", "infant",
    "sugar", "pressure", "dizz",
    "उल्टी", "दस्त", "दर्द", "खून", "सूजन", "पीलिया", "गर्भ", "बच्चा", "बच्चे", "चक्कर",
    "dard", "ulti",
    "వాంతి", "విరేచన", "నొప్పి", "రక్తం", "వాపు", "గర్భ", "పిల్ల", "తల తిరుగు",
]

NUMW = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "teen": 3, "char": 4, "paanch": 5,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5,
    "ఒక": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5,
}
DAYW = ("day", "days", "din", "दिन", "రోజులు", "రోజు", "రోజుల")

YES = {"yes", "yeah", "yep", "ok", "okay", "sure", "please", "book", "haan", "han", "ha",
       "हाँ", "हां", "जी", "ठीक", "बुक", "अवश्य", "అవును", "సరే", "ఆ", "avunu", "sare"}
NO = {"no", "nope", "nahi", "nahin", "dont", "don't", "नहीं", "ना", "मत",
      "వద్దు", "కాదు", "వద్దండి", "vaddu"}

ORD = {
    0: {"first", "one", "1", "pehla", "pehle", "पहला", "पहले", "एक", "మొదటి", "మొదటిది", "ఒకటి", "ఒకటవ"},
    1: {"second", "two", "2", "dusra", "doosra", "दूसरा", "दो", "రెండవ", "రెండో", "రెండు", "రెండవది"},
    2: {"third", "three", "3", "teesra", "तीसरा", "तीन", "మూడవ", "మూడో", "మూడు", "మూడవది"},
}
MORNING = {"morning", "subah", "सुबह", "ఉదయం"}
EVENING = {"evening", "afternoon", "shaam", "शाम", "दोपहर", "సాయంత్రం", "మధ్యాహ్నం"}

_NAME_PREFIX = re.compile(
    r"^(my name is|i am|i'm|this is|mera naam|mera nam|मेरा नाम|मैं|नाम|నా పేరు|నేను|పేరు)\s+",
    re.I,
)


# ---------------------------------------------------------------- helpers
def detect_lang(text, current):
    if re.search(r"[\u0C00-\u0C7F]", text):
        return "te"
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    return current if current in LANGS else "en"


def tokens(text):
    out = []
    for t in text.lower().replace("’", "'").split():
        t = t.strip(".,!?।\"'")
        if t:
            out.append(t)
    return out


def msg(key, lang, **kw):
    return MSG[key].get(lang, MSG[key]["en"]).format(**kw)


def _blank(text, words):
    found = False
    for w in words:
        if w in text:
            found = True
            text = text.replace(w, " ")
    return text, found


def duration_days(text):
    toks = tokens(text)
    for i, t in enumerate(toks):
        n = None
        if t.isdigit():
            n = int(t)
        elif t in NUMW:
            n = NUMW[t]
        if n is not None and i + 1 < len(toks) and toks[i + 1] in DAYW:
            return n
    m = re.search(r"(\d+)\s*(?:days?|din|दिन|రోజ)", text.lower())
    return int(m.group(1)) if m else None


def triage(text):
    """Return (level, matched) where level in emergency/urgent/mild/unknown."""
    t = text.lower().replace("’", "'")
    if any(k in t for k in EMERGENCY):
        return "emergency"
    t, mild = _blank(t, MILD)
    if any(k in t for k in URGENT):
        return "urgent"
    fever = any(k in t for k in FEVER)
    if fever:
        days = duration_days(text)
        if days is not None and days >= 3:
            return "urgent"
        if any(w in t for w in ("high fever", "very high", "तेज़ बुखार", "तेज बुखार", "ఎక్కువ జ్వరం", "తీవ్ర")):
            return "urgent"
        return "mild"
    return "mild" if mild else "unknown"


def is_yes(text):
    t = set(tokens(text))
    if t & NO:
        return False
    if t & YES:
        return True
    return None


def pick_slot(text, slots):
    t = set(tokens(text))
    for idx, words in ORD.items():
        if idx < len(slots) and t & words:
            return idx
    if t & MORNING:
        return 0
    if t & EVENING:
        return len(slots) - 1
    for i, s in enumerate(slots):
        hour = s.split(":")[0]
        if hour in t or s.lower().replace(" ", "") in {x.replace(" ", "") for x in t}:
            return i
    return None


def clean_name(text):
    n = _NAME_PREFIX.sub("", text.strip())
    n = re.sub(r"[^\w\u0900-\u097F\u0C00-\u0C7F\s.'-]", "", n, flags=re.UNICODE).strip()
    return n[:40]


# ---------------------------------------------------------------- session
def new_session(lang="en"):
    return {"stage": "symptom", "lang": lang if lang in LANGS else "en", "tries": 0,
            "symptoms": "", "level": None, "slots": [], "slot": None, "name": None}


def greeting(s):
    return msg("greet", s["lang"])


def step(s, text, free_slots):
    """Advance the dialogue. Returns (reply, action).
    action is None or {"book": {...}} for the server to persist."""
    text = (text or "").strip()
    s["lang"] = detect_lang(text, s["lang"])
    lang = s["lang"]
    stage = s["stage"]

    if stage in ("done", "ended"):
        return msg("ended", lang), None

    if stage == "symptom":
        level = triage(text) if text else "unknown"
        if level == "unknown":
            s["tries"] += 1
            if s["tries"] >= 3:
                s["level"] = "urgent"
                s["symptoms"] = text
                s["stage"] = "offer"
                return msg("urgent", lang) + " " + msg("ask_book", lang), None
            return msg("retry_symptom", lang), None
        s["symptoms"] = text
        s["level"] = level
        if level == "emergency":
            s["stage"] = "ended"
            return msg("emergency", lang), None
        s["stage"] = "offer"
        return msg(level, lang) + " " + msg("ask_book", lang), None

    if stage == "offer":
        ans = is_yes(text)
        if ans is None:
            return msg("retry_yesno", lang), None
        if not ans:
            s["stage"] = "ended"
            return msg("declined", lang), None
        if not free_slots:
            s["stage"] = "ended"
            return msg("noslots", lang), None
        s["slots"] = list(free_slots)[:3]
        s["stage"] = "slot"
        return msg("slots", lang, slots=", ".join(s["slots"])), None

    if stage == "slot":
        idx = pick_slot(text, s["slots"])
        if idx is None:
            return msg("retry_slot", lang), None
        s["slot"] = s["slots"][idx]
        s["stage"] = "name"
        return msg("ask_name", lang, slot=s["slot"]), None

    if stage == "name":
        name = clean_name(text)
        if len(name) < 2:
            return msg("retry_name", lang), None
        s["name"] = name
        bid = "AV" + str(random.randint(1000, 9999))
        s["stage"] = "done"
        s["booking_id"] = bid
        reply = msg("booked", lang, name=name, slot=s["slot"], bid=bid)
        return reply, {"book": {"id": bid, "slot": s["slot"], "name": name,
                                "lang": lang, "symptoms": s["symptoms"], "level": s["level"]}}

    return msg("ended", lang), None
