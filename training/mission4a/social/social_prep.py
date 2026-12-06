#!/usr/bin/env python3
"""MAGO Social Derja Learning — Layer S preparation pipeline (research phase).

Processes *already-licensed* social-media-derived Derja samples (in this
mission: the Tweet_TN and TSAC configs of linagora/Tunisian_Derja_Dataset,
fetched as small samples through the HF datasets-server API — NO scraping of
any platform is performed or supported by this code).

Stages: fetch sample -> PII scrub -> quality filter -> language/script
classification -> dedup -> benchmark decontamination -> provenance tagging.

Layer S is kept strictly separate from Layer C (verified knowledge).
Social text is noisy register data, never a source of facts.

Usage:
  python3 social_prep.py --limit 1000 --outdir /tmp/mago_social
  python3 social_prep.py --eval-classifier labelled_test.jsonl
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
COLLECTION_DATE = "2026-12-06"

SOCIAL_SOURCES = [
    {"dataset": "linagora/Tunisian_Derja_Dataset", "config": "Tweet_TN",
     "platform_origin": "X/Twitter (as documented by the source dataset)",
     "license": "cc-by-sa-4.0 (aggregate card; upstream terms not individually stated)"},
    {"dataset": "linagora/Tunisian_Derja_Dataset", "config": "TSAC",
     "platform_origin": "Facebook comments (TSAC: Tunisian Social media Arabic Corpus)",
     "license": "cc-by-sa-4.0 (aggregate card); standalone tunis-ai/tsac is LGPL-3.0"},
]

# ---------------------------------------------------------------------------
# PII scrubbing — regex + heuristics. DOCUMENTED LIMITS: regex catches
# structured identifiers (phones, emails, URLs, @handles). It does NOT
# reliably catch free-text names, addresses written in words, or indirect
# identifiers. Layer S therefore also drops name-introduction contexts and
# must never be treated as anonymised in the legal sense.
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# Quality filtering
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# Language / script classification — extends apps/api/app/language.py
# (same lexicon approach, finer classes + MSA separation + mixed detection).
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# Fetch + pipeline
# ---------------------------------------------------------------------------

def fetch_rows(dataset: str, config: str, limit: int) -> list[dict]:
    rows, offset = [], 0
    while len(rows) < limit:
        n = min(100, limit - len(rows))
        url = (f"{ROWS_API}?dataset={urllib.parse.quote(dataset, safe='')}"
               f"&config={urllib.parse.quote(config)}&split=train&offset={offset}&length={n}")
        req = urllib.request.Request(url, headers={"User-Agent": "mago-social-prep/1.0"})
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


def run(limit: int, outdir: Path) -> dict:
    bench = load_benchmark_shingles()
    manifest: dict = {"limit_per_source": limit, "sources": {}}
    outdir.mkdir(parents=True, exist_ok=True)
    all_records: list[dict] = []
    seen: set[str] = set()
    for src in SOCIAL_SOURCES:
        stats = {"fetched": 0, "pii_records_touched": 0, "dropped_quality": {},
                 "dropped_dup": 0, "dropped_contaminated": 0, "kept": 0,
                 "classes": {}}
        rows = fetch_rows(src["dataset"], src["config"], limit)
        stats["fetched"] = len(rows)
        for row in rows:
            raw = unicodedata.normalize("NFC", str(row.get("text", "")))
            text, hits = scrub_pii(raw)
            if any(hits.values()):
                stats["pii_records_touched"] += 1
            ok, reason = quality_check(text)
            if not ok:
                stats["dropped_quality"][reason] = stats["dropped_quality"].get(reason, 0) + 1
                continue
            h = hashlib.sha256(normalise(text).lower().encode()).hexdigest()
            if h in seen:
                stats["dropped_dup"] += 1
                continue
            if word_shingles(text) & bench:
                stats["dropped_contaminated"] += 1
                continue
            seen.add(h)
            cls = classify(text)
            stats["classes"][cls] = stats["classes"].get(cls, 0) + 1
            stats["kept"] += 1
            all_records.append({
                "text": text,
                "layer": "S",
                "platform_origin": src["platform_origin"],
                "source_dataset": f"{src['dataset']}#{src['config']}",
                "source_route": "HF datasets-server sample (licensed dataset, no scraping)",
                "license": src["license"],
                "collected_at": COLLECTION_DATE,
                "transformations": ["pii_scrub", "quality_filter", "dedup",
                                    "decontamination", "classification"],
                "class": cls,
                "region": None,  # not inferable from these sources — stated, not guessed
            })
        manifest["sources"][src["config"]] = stats
        print(f"{src['config']}: {stats}")
    out_path = outdir / "layer_s_sample.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    manifest["total_kept"] = len(all_records)
    (outdir / "layer_s_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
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
              "accuracy": round(correct / total, 4) if total else 0, "confusion": confusion}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=1000)
    ap.add_argument("--outdir", type=str, default="/tmp/mago_social")
    ap.add_argument("--eval-classifier", type=str, default=None)
    args = ap.parse_args()
    if args.eval_classifier:
        eval_classifier(Path(args.eval_classifier))
    else:
        run(args.limit, Path(args.outdir))
