#!/usr/bin/env python3
"""VERBATIM copy of the pre-remediation (Mission 4A, commit dc6501d) Layer S
functions, preserved ONLY so the remediation evaluation can compute honest
BEFORE metrics with the original code. Extracted mechanically from
`git show dc6501d:training/mission4a/social/social_prep.py`.
Do not import this from production or pipeline code.
"""
from __future__ import annotations
import re

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
TN_PHONE_RE = re.compile(r"(?:\+216|00216)?[\s.-]?[24579]\d[\s.-]?\d{3}[\s.-]?\d{3}\b")
URL_RE = re.compile(r"https?://\S+|www\.\S+")
HANDLE_RE = re.compile(r"@\w+")
NAME_INTRO_RE = re.compile(
    r"(اسمي|انا\s+اسمي|je m'appelle|mon nom est|my name is)\s+[\w\u0600-\u06FF]+",
    re.IGNORECASE)


def scrub_pii(text: str) -> tuple[str, dict]:
    hits = {"email": 0, "phone": 0, "url": 0, "handle": 0, "name_intro": 0}
    text, hits["email"] = EMAIL_RE.subn("[EMAIL]", text)
    text, hits["phone"] = TN_PHONE_RE.subn("[PHONE]", text)
    text, hits["url"] = URL_RE.subn("[URL]", text)
    text, hits["handle"] = HANDLE_RE.subn("[USER]", text)
    text, hits["name_intro"] = NAME_INTRO_RE.subn(r"\1 [NAME]", text)
    return text, hits


SPAM_MARKERS = ("اشترك", "subscribe", "follow me", "gagner", "ربح", "promo code", "bit.ly")
TOXIC_MARKERS = ("عاهرة", "لواط", "تفوو", "كلب", "حيوان")  # tiny seed lexicon — sample code only;
# a production run needs a trained toxicity classifier (documented limitation).


def quality_check(text: str) -> tuple[bool, str]:
    t = text.strip()
    if len(t) < 3:
        return False, "too_short"
    if len(t) > 1000:
        return False, "too_long"
    low = t.lower()
    if any(m in low for m in SPAM_MARKERS):
        return False, "spam_marker"
    if any(m in t for m in TOXIC_MARKERS):
        return False, "toxic_marker"
    words = t.split()
    if words and len(set(words)) / len(words) < 0.35 and len(words) > 8:
        return False, "repetitive"
    return True, "ok"


DERJA_AR = {"علاش", "كيفاش", "قداش", "برشا", "توة", "شنوة", "فمة", "مفماش", "يعيشك",
            "لاباس", "نحب", "بربي", "هكة", "برشة", "يزي", "مازال", "برشا"}
MSA_MARKERS = {"الذي", "التي", "لذلك", "حيث", "وقد", "إنّ", "أنّ", "ليس", "غير أن",
               "بالإضافة", "علاوة", "يُعد", "تعتبر", "وفقاً", "نحو"}
DERJA_LAT = {"ahla", "labas", "barcha", "barsha", "tawa", "kifech", "3lech", "9adech",
             "ye3aychek", "nheb", "famma", "mafamech", "chnahwelek", "yesser", "haka"}
FRENCH = {"bonjour", "merci", "comment", "pourquoi", "vous", "avec", "mais", "alors",
          "je", "tu", "les", "des", "une", "est", "pas"}
ENGLISH = {"hello", "please", "what", "why", "how", "the", "is", "can", "you", "thanks", "and"}
ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_RE = re.compile(r"[A-Za-z]")


def classify(text: str) -> str:
    """Returns one of: derja_arabic, derja_arabizi, msa, french, english, mixed."""
    ar_chars = len(ARABIC_RE.findall(text))
    la_chars = len(LATIN_RE.findall(text))
    total = ar_chars + la_chars
    if total == 0:
        return "mixed"
    ar_share = ar_chars / total
    if 0.25 < ar_share < 0.8:
        return "mixed"
    if ar_share >= 0.8:
        words = set(re.findall(r"[\u0600-\u06FF]+", text))
        derja_hits = len(words & DERJA_AR)
        msa_hits = len(words & MSA_MARKERS)
        if derja_hits and derja_hits >= msa_hits:
            return "derja_arabic"
        if msa_hits > derja_hits:
            return "msa"
        return "derja_arabic" if derja_hits else "msa"
    # Latin-dominant
    toks = set(re.findall(r"[a-z']+", text.lower()))
    derja_lat = len(toks & DERJA_LAT) + (1 if re.search(r"\b[379][a-z]", text.lower()) else 0)
    fr = len(toks & FRENCH)
    en = len(toks & ENGLISH)
    scores = {"derja_arabizi": derja_lat, "french": fr, "english": en}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "derja_arabizi"  # Latin-script Tunisian context default in Layer S sources
    return best

