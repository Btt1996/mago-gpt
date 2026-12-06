#!/usr/bin/env python3
"""MAGO Social Derja Learning — Layer S preparation pipeline (research phase).

REMEDIATION VERSION (Mission 4A Layer S audit remediation, 2026-12-06).

Processes *already-licensed* social-media-derived Derja samples (in this
mission: the Tweet_TN and TSAC configs of linagora/Tunisian_Derja_Dataset,
fetched as small samples through the HF datasets-server API — NO scraping of
any platform is performed or supported by this code).

Stages: fetch sample -> PII scrub -> quality filter -> language/script
classification -> dedup -> benchmark decontamination -> provenance tagging.

Layer S is kept strictly separate from Layer C (verified knowledge).
Social text is noisy register data, never a source of facts.

⚠ CLASSIFICATION WARNING (audit finding AUD-LS-1): the language/script
classifier in this file is a lexicon-and-rules heuristic. Its labels are
EXPERIMENTAL. They must NOT be used to exclude records from training data,
and class distributions it reports are indicative only. Arabic-script text
with insufficient Derja AND insufficient MSA evidence is labelled
`unknown_arabic`, never silently defaulted to MSA.

⚠ PII WARNING (audit finding AUD-LS-2): the scrubber produces PII-REDUCED /
pseudonymised text. It does NOT anonymise. Residual re-identification risk
remains, and a HUMAN SPOT-AUDIT of the exact output file is a mandatory gate
before any use (see MAGO_SOCIAL_DERJA_TRAINING.md §6).

Usage:
  python3 social_prep.py --limit 1000 --outdir /tmp/mago_social
  python3 social_prep.py --input-jsonl rows.jsonl --outdir /tmp/mago_social_local
  python3 social_prep.py --eval-classifier labelled_test_v2.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # training/mission4a/
from prep import load_benchmark_shingles, word_shingles, normalise  # noqa: E402

ROWS_API = "https://datasets-server.huggingface.co/rows"
HF_API = "https://huggingface.co/api/datasets"
COLLECTION_DATE = "2026-12-06"
EVIDENCE_DATE = "2026-12-06"  # date licence evidence was fetched for the audit

TRANSFORM_VERSION = "social-prep-2.0.0"
CLASSIFIER_VERSION = "lang-classifier-2.0.0"
PII_VERSION = "pii-scrub-2.0.0"
QUALITY_VERSION = "quality-filter-2.0.0"

SOCIAL_SOURCES = [
    {"dataset": "linagora/Tunisian_Derja_Dataset", "config": "Tweet_TN",
     "platform_origin": "X/Twitter (as documented by the source dataset)",
     "license": "cc-by-sa-4.0 (aggregate card ONLY — no upstream rights chain "
                "documented for Tweet_TN; eligibility: unresolved, see "
                "research/mission4a/social/eligibility_register.md)",
     "license_evidence_url": "https://huggingface.co/api/datasets/linagora/Tunisian_Derja_Dataset",
     "eligibility": "unresolved"},
    {"dataset": "linagora/Tunisian_Derja_Dataset", "config": "TSAC",
     "platform_origin": "Facebook comments (TSAC: Tunisian Social media Arabic Corpus)",
     "license": "upstream TSAC licence is LGPL-3.0 (original repo "
                "github.com/fbougares/TSAC + HF metadata of tunis-ai/tsac and "
                "fbougares/tsac); the aggregate card's CC-BY-SA and the "
                "tunis-ai card body's 'Apache-2.0' line do NOT override it. "
                "Eligibility: research_only (see eligibility_register.md)",
     "license_evidence_url": "https://huggingface.co/api/datasets/tunis-ai/tsac",
     "eligibility": "research_only"},
]


def fetch_revision(dataset: str) -> str | None:
    """Pin the current HF revision SHA of a dataset (None if unreachable)."""
    try:
        req = urllib.request.Request(f"{HF_API}/{dataset}",
                                     headers={"User-Agent": "mago-social-prep/2.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r).get("sha")
    except Exception as exc:  # pragma: no cover - network dependent
        print(f"  [revision] {dataset}: {exc}", file=sys.stderr)
        return None


# ---------------------------------------------------------------------------
# Digit normalisation — Arabic-Indic (U+0660–U+0669) and Eastern Arabic
# (U+06F0–U+06F9) digits map 1:1 onto ASCII digits, so spans found on the
# normalised copy align exactly with the original string.
# ---------------------------------------------------------------------------

_DIGIT_MAP = {}
for _i in range(10):
    _DIGIT_MAP[chr(0x0660 + _i)] = str(_i)
    _DIGIT_MAP[chr(0x06F0 + _i)] = str(_i)


def normalise_digits(text: str) -> str:
    return "".join(_DIGIT_MAP.get(ch, ch) for ch in text)


# ---------------------------------------------------------------------------
# PII scrubbing v2 — regex + heuristics, span-based.
# DOCUMENTED LIMITS: catches structured identifiers (phones incl.
# Arabic-Indic digits, emails, URLs, handles), national-ID numbers in ID
# context, address spans after address keywords, postal codes next to city
# names in address context, multiword names after introduction patterns and
# known-first-name + family-name sequences. It does NOT reliably catch
# names in arbitrary free text, indirect identifiers, or addresses without
# keywords. Output is PII-REDUCED, never "anonymised".
# ---------------------------------------------------------------------------

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
URL_RE = re.compile(r"https?://\S+|www\.\S+")
HANDLE_RE = re.compile(r"@\w+")
PHONE_RE = re.compile(r"(?:\+216|00216)?[\s.\-]*[24579](?:[\s.\-]?\d){7}")
ID_CONTEXT_RE = re.compile(
    r"(بطاقة التعريف|بطاقة تعريف|رقم البطاقة|رقم بطاقتي|بطاقة تعريفو|بطاقتي|"
    r"num[ée]ro\s+(?:de\s+)?(?:la\s+)?cin|\bCIN\b|\bcin\b)")
ID_NUMBER_RE = re.compile(r"\d{8}")
ADDRESS_KW_RE = re.compile(r"(نهج|شارع|حي|زنقة|طريق)")
POSTAL_CITIES = {"تونس", "صفاقس", "سوسة", "باجة", "بنزرت", "نابل", "المنستير",
                 "القيروان", "قفصة", "أريانة", "بن", "منوبة", "مدنين", "تطاوين",
                 "توزر", "القصرين", "الكاف", "جندوبة", "زغوان", "المهدية", "قابس",
                 "سيدي", "اريانة"}
ADDRESS_CONTEXT_RE = re.compile(r"(العنوان|يسكن في|تسكن في|مقيم في|ابعتلي للعنوان|ابعتلي على العنوان)")
POSTAL_RE = re.compile(r"\b[1-9]\d{3}\b")
NAME_INTRO_AR_RE = re.compile(r"(اسمي هو|أنا اسمي|انا اسمي|اسمي|إسمي|اسمها|اسمو)\s+")
NAME_INTRO_LAT_RE = re.compile(r"(je m'appelle|mon nom est|my name is)\s+", re.IGNORECASE)
NAME_STOPWORDS = {"و", "في", "من", "على", "عندي", "نسكن", "نخدم", "رقمي",
                  "رقم", "كلمني", "ابعتلي", "هو", "هي", "توة", "غدوة", "برشا",
                  "نحب", "كان", "ما", "لا", "إلى", "أن", "إن", "قال", "يقول",
                  "et", "and", "je", "tu", "il", "elle", "j'habite", "i", "live",
                  "the", "a", "an", "فيها", "فيه", "مع", "عند", "دار", "عدد"}
FIRST_NAMES = {"محمد", "أحمد", "ريم", "منى", "سارة", "يوسف", "فاطمة", "كريم",
               "ليلى", "عمر", "آمنة", "سفيان", "نور", "بلال", "خالد", "سلمى",
               "هبة", "أمين", "إيمان", "حسن", "علي", "مريم", "زينب", "هالة",
               "طارق", "سامي", "رامي", "نادية", "سيرين",
               "مهدي", "أنس", "يسرى", "فرح", "وجدي", "سيف", "أيوب", "دنيا"}
NAME_PHRASE_EXCLUSIONS = ["محمد رسول الله", "محمد صلى الله عليه"]


def _is_stopword(tok: str) -> bool:
    t = tok.lower()
    return t in NAME_STOPWORDS or (t.startswith("و") and t[1:] in NAME_STOPWORDS)


def _tokens_with_spans(text: str):
    return [(m.group(), m.start(), m.end())
            for m in re.finditer(r"[^\s،,؛؛:؛!؟?\.\"'«»()]+", text)]


def _name_spans(text: str, norm: str):
    spans = []
    # (a) introduction patterns — capture up to 4 following name tokens
    for rx in (NAME_INTRO_AR_RE, NAME_INTRO_LAT_RE):
        for m in rx.finditer(norm):
            start = m.end()
            toks = _tokens_with_spans(norm[start:start + 80])
            taken = []
            for tok, s, e in toks:
                if len(taken) >= 4:
                    break
                if _is_stopword(tok) or not re.search(r"[A-Za-z\u0600-\u06FF]", tok):
                    break
                taken.append((start + s, start + e))
            if taken:
                spans.append((taken[0][0], taken[-1][1], "NAME"))
    # (b) known first name + 1–2 family-name tokens
    toks = _tokens_with_spans(norm)
    for i, (tok, s, e) in enumerate(toks):
        cand = tok[1:] if len(tok) > 3 and tok[0] in "بولكف" else tok
        if tok not in FIRST_NAMES and cand not in FIRST_NAMES:
            continue
        fam = []
        for tok2, s2, e2 in toks[i + 1:i + 3]:
            if _is_stopword(tok2) or tok2 in FIRST_NAMES:
                break
            if not re.fullmatch(r"[\u0600-\u06FF]{2,}|[A-Z][a-z]+", tok2):
                break
            fam.append((s2, e2))
        if fam:
            spans.append((s, fam[-1][1], "NAME"))
    return spans


def scrub_pii(text: str) -> tuple[str, dict]:
    """Returns (scrubbed_text, hits). Spans are computed on the
    digit-normalised copy (1:1 character mapping) and applied to the
    original text, so Arabic-Indic digit identifiers are caught without
    corrupting surrounding Arabic text."""
    norm = normalise_digits(text)
    spans: list[tuple[int, int, str]] = []

    def collect(rx, tag, source=None):
        for m in rx.finditer(source if source is not None else norm):
            spans.append((m.start(), m.end(), tag))

    collect(EMAIL_RE, "EMAIL")
    collect(URL_RE, "URL")
    collect(HANDLE_RE, "USER")
    collect(PHONE_RE, "PHONE")
    # national-ID numbers, only in explicit ID context (precision guard)
    for m in ID_CONTEXT_RE.finditer(norm):
        window = norm[m.end():m.end() + 30]
        nm = ID_NUMBER_RE.search(window)
        if nm:
            spans.append((m.end() + nm.start(), m.end() + nm.end(), "ID"))
    # address spans: keyword + up to 3 name tokens + optional number tail
    toks = _tokens_with_spans(norm)
    for i, (tok, s, e) in enumerate(toks):
        if ADDRESS_KW_RE.fullmatch(tok):
            end = e
            taken = 0
            for tok2, s2, e2 in toks[i + 1:]:
                if taken >= 3:
                    break
                if tok2 in ("عدد", "دار", "رقم") and taken >= 1:
                    end = e2
                    taken += 1
                    continue
                if re.fullmatch(r"\d+", tok2) and taken >= 1:
                    end = e2
                    break
                if _is_stopword(tok2) or ADDRESS_KW_RE.fullmatch(tok2):
                    break
                end = e2
                taken += 1
            if taken >= 1:
                spans.append((s, end, "ADDRESS"))
    # postal codes: 4-digit code adjacent to a city token AND address context
    if ADDRESS_CONTEXT_RE.search(norm):
        words = [(m.group(), m.start(), m.end())
                 for m in re.finditer(r"\S+", norm)]
        for j, (w, s, e) in enumerate(words):
            if POSTAL_RE.fullmatch(w):
                neighbours = {words[k][0] for k in range(max(0, j - 2), min(len(words), j + 3))}
                if neighbours & POSTAL_CITIES:
                    spans.append((s, e, "POSTAL"))
    spans.extend(_name_spans(text, norm))
    # phrase exclusions (fixed religious/historical phrases are not PII)
    for excl in NAME_PHRASE_EXCLUSIONS:
        idx = norm.find(excl)
        if idx >= 0:
            spans = [sp for sp in spans
                     if not (sp[0] >= idx and sp[1] <= idx + len(excl))]
    # resolve overlaps: earliest start wins, longer span wins ties
    spans = list(dict.fromkeys(spans))
    spans.sort(key=lambda sp: (sp[0], -(sp[1] - sp[0])))
    chosen: list[tuple[int, int, str]] = []
    for sp in spans:
        if chosen and sp[0] < chosen[-1][1]:
            continue
        chosen.append(sp)
    hits: dict = {}
    out, last = [], 0
    for s, e, tag in chosen:
        out.append(text[last:s])
        out.append(f"[{tag}]")
        hits[tag.lower()] = hits.get(tag.lower(), 0) + 1
        last = e
    out.append(text[last:])
    return "".join(out), hits


# ---------------------------------------------------------------------------
# Quality filtering v2 — contextual, three-way.
# This is a HEURISTIC CONTEXT MODEL, not a trained classifier. Signals:
# profanity presence, target (insult aimed at a person), friendly context
# (laughter, affection, banter address), threat patterns, group-hate
# patterns. Output: keep / flag (human review) / drop, with profanity,
# harassment and harmful counted SEPARATELY — profanity alone never drops.
# Known error modes (measured on quality_test.jsonl): sarcasm without
# friendly markers reads as harassment; quoted/reported speech inherits the
# quoted decision; group-hate detection covers only the patterns listed.
# ---------------------------------------------------------------------------

SPAM_MARKERS = ("اشترك", "subscribe", "follow me", "gagner", "ربح", "promo code", "bit.ly")
STRONG_PROFANITY = {"كلب", "حيوان", "حيوانات", "عاهرة", "لواط", "لواطي", "وسخ",
                    "وسخة", "عفن", "زبالة"}
WEAK_PROFANITY = {"تفو", "شيطان", "وحش", "لص"}
TARGET_TOKENS = {"انت", "إنت", "انتي", "عليك", "فيك", "ليك", "وجهك", "برا",
                 "اخرج", "اختفي", "عايلتك"}
FRIENDLY_MARKERS = ("ههه", "😂", "🤣", "صاحبي", "خويا", "يا راجل", "نحبك",
                    "وحشتني", "وحشتوني", "ضحكتني", "يعطيك الصحة", "مبروك",
                    "بطل", "أسطورة", "وفي", "ربحنا", "نحبكم")
THREAT_PATTERNS = ("نقتلك", "نضربك", "نكسرلك", "نكسر", "نحرق", "نسمم",
                   "نتبعك", "نوريك")
HARM_PATTERNS = ("لازم يموتو", "لازم يطردوهم", "يموتو الكل")


def quality_signals(text: str) -> dict:
    raw_toks = set(re.findall(r"[^\s،,؛!؟?\.\"']+", text))
    toks = set(raw_toks)
    for t in raw_toks:  # clitic-stripped forms (وكلب -> كلب)
        if len(t) > 3 and t[0] in "وبلفك":
            toks.add(t[1:])
    prof_strong = toks & STRONG_PROFANITY
    prof_weak = toks & WEAK_PROFANITY
    target = bool(toks & TARGET_TOKENS) or "@" in text or \
        bool(re.search(r"يا\s+(كلب|حيوان|عاهرة|لواطي|وسخ)", text))
    friendly = any(m in text for m in FRIENDLY_MARKERS)
    threat = any(p in text for p in THREAT_PATTERNS)
    harm = any(p in text for p in HARM_PATTERNS)
    return {"profanity": bool(prof_strong or prof_weak),
            "profanity_strong": bool(prof_strong),
            "target": target, "friendly": friendly,
            "threat": threat, "group_hate": harm,
            "harassment": bool(prof_strong and target and not friendly),
            "harmful": bool(threat or harm)}


def quality_decision(text: str) -> tuple[str, dict]:
    """Returns (decision, signals); decision in {keep, flag, drop}."""
    sig = quality_signals(text)
    if sig["harmful"]:
        return "drop", sig
    if sig["harassment"]:
        return "flag", sig
    return "keep", sig


def quality_check(text: str) -> tuple[bool, str]:
    """Back-compatible wrapper: (kept_in_corpus, reason). Flagged records
    are NOT kept in the corpus file — they go to the human-review queue."""
    t = text.strip()
    if len(t) < 3:
        return False, "too_short"
    if len(t) > 1000:
        return False, "too_long"
    low = t.lower()
    if any(m in low for m in SPAM_MARKERS):
        return False, "spam_marker"
    words = t.split()
    if words and len(set(words)) / len(words) < 0.35 and len(words) > 8:
        return False, "repetitive"
    decision, _sig = quality_decision(t)
    if decision == "drop":
        return False, "harmful_content"
    if decision == "flag":
        return False, "flagged_for_review"
    return True, "ok"


# ---------------------------------------------------------------------------
# Language / script classification v2 — evidence-based, 7 classes.
# Classes: derja_arabic, derja_arabizi, msa, french, english, mixed,
# unknown_arabic. Arabic-script text is labelled `msa` ONLY on positive
# MSA evidence (strong markers, or weak markers + diacritics); Derja ONLY
# on positive Derja evidence; otherwise `unknown_arabic`. Labels are
# EXPERIMENTAL and must not drive training-data exclusion (AUD-LS-1).
# ---------------------------------------------------------------------------

DERJA_AR = {"علاش", "كيفاش", "قداش", "برشا", "برشة", "توة", "شنوة", "شنوّا", "فمة",
            "مفماش", "يعيشك", "لاباس", "نحب", "تحب", "بربي", "هكة", "يزي",
            "مازال", "إيجا", "لهنا", "السنا", "مليح", "نمشيو", "نطيبو",
            "العلوش", "نهار", "يعمر", "البارح", "نطلعو", "نقعدو", "نركب",
            "ننزل", "معبية", "محلاها", "الكراهب", "عندو", "القهاوي", "متع",
            "يهبل", "نشريو", "يولي", "عباد", "العباد", "بلاصة", "نمشي",
            "نشري", "ديراكت", "حاجة", "الشتا", "الصيّف", "الصيف", "وقتاش",
            "غدوة", "الخدمة", "كيما", "الصّابة"}
MSA_STRONG = {"الذي", "التي", "لذلك", "حيث", "بالإضافة", "علاوة", "وفقاً",
              "وفقا", "أنّ", "إنّ", "بأنّ", "فإنّ", "إذ", "لدى"}
MSA_WEAK = {"وقد", "ليس", "غير", "نحو", "تعتبر", "يعتبر", "يُعد", "يعد", "يُعدّ",
            "أشار", "أعلنت", "أكّد", "أوضح", "أفادت", "بحسب", "وبحسب", "إلى",
            "تسعى", "تناول", "يتناول", "ذات", "دون", "يهدف", "نشرت", "تشهد",
            "تشير", "أظهرت", "فقد", "منذ", "يُذكر"}
DERJA_LAT = {"ahla", "labas", "barcha", "barsha", "tawa", "kifech", "3lech",
             "9adech", "ye3aychek", "nheb", "famma", "mafamech", "chnahwelek",
             "yesser", "haka", "bech", "rani", "youm", "ghodwa", "fel", "el",
             "win", "rekebt", "kahwa", "9ahwa", "nchoufek", "nemchi", "mchit",
             "bekri", "chbik", "youssel", "ab3athli", "tsawer", "mta3", "hedha",
             "lyoum", "mel", "lel", "3la", "fiha", "ma3andich", "n5alles"}
FRENCH = {"bonjour", "merci", "comment", "pourquoi", "vous", "avec", "mais",
          "alors", "je", "tu", "les", "des", "une", "est", "pas", "c'est",
          "bureau", "vrai", "beaucoup", "pour", "dans", "sont", "nous",
          "veux", "dormir", "fatigué", "suis", "vais",
          "elle", "nous", "reportée", "semaine", "prochaine"}
ENGLISH = {"hello", "please", "what", "why", "how", "the", "is", "can", "you",
           "thanks", "and", "busy", "she", "we", "are", "this", "where"}
LOANWORDS = {"fichier", "train", "match", "film", "programme", "metro",
             "presentation", "présentation", "email", "vol", "rapport",
             "circulation", "meeting"}
ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_RE = re.compile(r"[A-Za-z]")
DIACRITIC_RE = re.compile(r"[\u064B-\u0652]")


def classify_detail(text: str) -> tuple[str, dict]:
    ar_chars = len(ARABIC_RE.findall(text))
    la_chars = len(LATIN_RE.findall(text))
    total = ar_chars + la_chars
    if total == 0:
        return "unknown_arabic", {"reason": "no_script_evidence"}
    ar_share = ar_chars / total
    ar_words = re.findall(r"[\u0600-\u06FF]+", text)
    lat_words = re.findall(r"[a-zA-ZÀ-ÿ']+", text.lower())
    ar_forms = set(ar_words)
    for w in ar_words:  # clitic-stripped candidate forms (وبالعربية style)
        if len(w) > 3 and w[0] in "وبلفك":
            ar_forms.add(w[1:])
    derja_hits = len(ar_forms & DERJA_AR)
    strong_hits = len(ar_forms & MSA_STRONG)
    weak_hits = len(ar_forms & MSA_WEAK)
    diacritics = len(DIACRITIC_RE.findall(text))
    msa_score = 2 * strong_hits + weak_hits + (1 if diacritics >= 2 else 0)
    lat_set = set(lat_words)
    derja_lat = len(lat_set & DERJA_LAT)
    fr_hits = len(lat_set & FRENCH)
    en_hits = len(lat_set & ENGLISH)
    foreign_content = len((lat_set & (FRENCH | ENGLISH)) - LOANWORDS)
    ev = {"ar_share": round(ar_share, 3), "derja_hits": derja_hits,
          "msa_score": msa_score, "msa_strong": strong_hits,
          "msa_weak": weak_hits, "diacritics": diacritics,
          "derja_lat_hits": derja_lat, "fr_hits": fr_hits,
          "en_hits": en_hits, "foreign_content": foreign_content}
    # Mixed: both scripts substantially present — unless the Latin side is
    # just Arabizi Derja + <=1 foreign content token inside a Derja matrix.
    if 0.10 <= ar_share <= 0.90 and len(ar_words) >= 2 and len(lat_words) >= 2:
        if ar_share >= 0.6 and derja_lat >= 1 and foreign_content <= 1 \
                and derja_hits >= 1:
            return "derja_arabic", {**ev, "reason": "derja_matrix_latin_insertion"}
        return "mixed", {**ev, "reason": "both_scripts_substantial"}
    if ar_share > 0.90 or (ar_share >= 0.6 and len(lat_words) < 2):
        if derja_hits >= 1 and derja_hits >= msa_score:
            return "derja_arabic", {**ev, "reason": "derja_evidence"}
        if msa_score >= 2 and msa_score > derja_hits:
            return "msa", {**ev, "reason": "msa_evidence"}
        if derja_hits >= 1:
            return "derja_arabic", {**ev, "reason": "derja_evidence_weak"}
        return "unknown_arabic", {**ev, "reason": "insufficient_evidence"}
    # Latin-dominant
    if derja_lat >= 1 and foreign_content >= 2:
        return "mixed", {**ev, "reason": "arabizi_plus_foreign_clause"}
    scores = {"derja_arabizi": derja_lat, "french": fr_hits, "english": en_hits}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        # Layer S sources are Tunisian social text; unmarked Latin text is
        # assigned the Layer-S prior. Documented, not hidden.
        return "derja_arabizi", {**ev, "reason": "layer_s_latin_prior"}
    return best, {**ev, "reason": "latin_lexicon"}


def classify(text: str) -> str:
    """One of: derja_arabic, derja_arabizi, msa, french, english, mixed,
    unknown_arabic. EXPERIMENTAL — see module warning."""
    return classify_detail(text)[0]


# ---------------------------------------------------------------------------
# Fetch + pipeline
# ---------------------------------------------------------------------------

def fetch_rows(dataset: str, config: str, limit: int) -> list[dict]:
    rows, offset = [], 0
    while len(rows) < limit:
        n = min(100, limit - len(rows))
        url = (f"{ROWS_API}?dataset={urllib.parse.quote(dataset, safe='')}"
               f"&config={urllib.parse.quote(config)}&split=train&offset={offset}&length={n}")
        req = urllib.request.Request(url, headers={"User-Agent": "mago-social-prep/2.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                payload = json.load(r)
        except Exception as exc:
            print(f"  [fetch] {config}: stopped at {len(rows)} ({exc})", file=sys.stderr)
            break
        batch = [row.get("row", {}) for row in payload.get("rows", [])]
        if not batch:
            break
        rows.extend(batch)
        offset += len(batch)
    return rows


def process_rows(rows: list[dict], src: dict, bench: set, seen: set,
                 revision: str | None) -> tuple[list[dict], dict]:
    """Pure stage pipeline over raw rows — deterministic for identical
    inputs (no clocks, no randomness; all dicts serialised with sort_keys)."""
    stats = {"fetched": 0, "pii_records_touched": 0, "pii_redactions": 0,
             "dropped_quality": {}, "flagged_for_review": 0,
             "dropped_dup": 0, "dropped_contaminated": 0, "kept": 0,
             "classes": {}}
    records = []
    stats["fetched"] = len(rows)
    for row_idx, row in enumerate(rows):
        raw = unicodedata.normalize("NFC", str(row.get("text", "")))
        raw_hash = hashlib.sha256(raw.encode()).hexdigest()
        text, hits = scrub_pii(raw)
        if hits:
            stats["pii_records_touched"] += 1
            stats["pii_redactions"] += sum(hits.values())
        ok, reason = quality_check(text)
        if not ok:
            if reason == "flagged_for_review":
                stats["flagged_for_review"] += 1
            else:
                stats["dropped_quality"][reason] = \
                    stats["dropped_quality"].get(reason, 0) + 1
            continue
        h = hashlib.sha256(normalise(text).lower().encode()).hexdigest()
        if h in seen:
            stats["dropped_dup"] += 1
            continue
        if word_shingles(text) & bench:
            stats["dropped_contaminated"] += 1
            continue
        seen.add(h)
        cls, ev = classify_detail(text)
        stats["classes"][cls] = stats["classes"].get(cls, 0) + 1
        stats["kept"] += 1
        records.append({
            "text": text,
            "layer": "S",
            "platform_origin": src["platform_origin"],
            "source_dataset": f"{src['dataset']}#{src['config']}",
            "source_route": "HF datasets-server sample (licensed dataset, no scraping)",
            "license": src["license"],
            "license_evidence": {
                "url": src["license_evidence_url"],
                "retrieved_at": EVIDENCE_DATE,
                "eligibility": src["eligibility"]},
            "dataset_revision": revision,
            "source_row_id": f"{src['config']}:train:{row_idx}",
            "source_row_hash": raw_hash,
            "collected_at": COLLECTION_DATE,
            "transformations": ["pii_scrub", "quality_filter", "dedup",
                                "decontamination", "classification"],
            "transform_version": TRANSFORM_VERSION,
            "classifier_version": CLASSIFIER_VERSION,
            "pii_version": PII_VERSION,
            "quality_version": QUALITY_VERSION,
            "class": cls,
            "class_evidence": {"derja_hits": ev.get("derja_hits"),
                               "msa_score": ev.get("msa_score"),
                               "reason": ev.get("reason")},
            "human_review_status": "not_reviewed",
            "region": None,  # not inferable from these sources — stated, not guessed
        })
    return records, stats


def run(limit: int, outdir: Path, input_jsonl: Path | None = None) -> dict:
    bench = load_benchmark_shingles()
    manifest: dict = {"limit_per_source": limit,
                      "transform_version": TRANSFORM_VERSION,
                      "classifier_version": CLASSIFIER_VERSION,
                      "sources": {}}
    outdir.mkdir(parents=True, exist_ok=True)
    all_records: list[dict] = []
    seen: set[str] = set()
    for src in SOCIAL_SOURCES:
        revision = fetch_revision(src["dataset"])
        if input_jsonl is not None:
            rows = [json.loads(l) for l in
                    input_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
            rows = [r for r in rows
                    if r.get("_config", src["config"]) == src["config"]][:limit]
        else:
            rows = fetch_rows(src["dataset"], src["config"], limit)
        records, stats = process_rows(rows, src, bench, seen, revision)
        stats["dataset_revision"] = revision
        manifest["sources"][src["config"]] = stats
        all_records.extend(records)
        print(f"{src['config']}: {stats}")
    out_path = outdir / "layer_s_sample.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
    manifest["total_kept"] = len(all_records)
    (outdir / "layer_s_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8")
    print(f"Layer S sample: kept {len(all_records)} -> {out_path}")
    return manifest


def eval_classifier(path: Path) -> dict:
    total, correct = 0, 0
    confusion: dict = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        pred = classify(item["text"])
        total += 1
        if pred == item["label"]:
            correct += 1
        else:
            key = f"{item['label']}->{pred}"
            confusion[key] = confusion.get(key, 0) + 1
    result = {"n": total, "correct": correct,
              "accuracy": round(correct / total, 4) if total else 0,
              "confusion": confusion}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=1000)
    ap.add_argument("--outdir", type=str, default="/tmp/mago_social")
    ap.add_argument("--input-jsonl", type=str, default=None,
                    help="process local rows instead of fetching (determinism tests)")
    ap.add_argument("--eval-classifier", type=str, default=None)
    args = ap.parse_args()
    if args.eval_classifier:
        eval_classifier(Path(args.eval_classifier))
    else:
        run(args.limit, Path(args.outdir),
            Path(args.input_jsonl) if args.input_jsonl else None)
