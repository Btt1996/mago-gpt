#!/usr/bin/env python3
"""MAGO GPT Mission 4A — training-data preparation pipeline (research phase).

Builds the three training data layers from *sampled* public Derja datasets:

  Layer A  raw language corpus      (continued pretraining)
  Layer B  instruction dataset      (SFT)
  Layer C  knowledge corpus         (RAG / grounding)

Data is streamed page-by-page from the Hugging Face datasets-server rows API
(no bulk downloads). Every source is licence-gated in the SOURCES registry:
research-only or licence-unknown sources are excluded unless explicitly
requested with --include-research-only, and are always tagged in the output.

Mandatory stages for every layer:
  clean -> script tag -> length filter -> exact dedup (sha256 of normalised
  text) -> near-dedup (word-shingle Jaccard >= 0.85 within the run) ->
  DECONTAMINATION (drop any row sharing a word 8-gram with any MAGO benchmark
  or sealed held-out question).

Usage:
  python3 prep.py layer-a --limit 300 --out /tmp/layer_a.jsonl
  python3 prep.py layer-b --limit 300 --out /tmp/layer_b.jsonl
  python3 prep.py layer-c --limit 300 --out /tmp/layer_c.jsonl
  python3 prep.py all     --limit 300 --outdir /tmp/mago_layers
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

ROWS_API = "https://datasets-server.huggingface.co/rows"
REPO_ROOT = Path(__file__).resolve().parents[2]

# --------------------------------------------------------------------------
# Source registry — licence status verified in Mission 4A audit (2026-12-06).
# commercial_ok=False sources never enter a commercial path.
# --------------------------------------------------------------------------
SOURCES = {
    # --- Layer A sources -------------------------------------------------
    "linagora_derja": {
        "layer": "A", "dataset": "linagora/Tunisian_Derja_Dataset",
        "config": "Derja_tunsi", "split": "train", "text_field": "text",
        "license": "cc-by-sa-4.0", "commercial_ok": True,
        "note": "Original Derja sentences. Other configs of this dataset are "
                "EXCLUDED here: MADAR/QADI subsets carry their own restrictive "
                "upstream terms that the aggregate CC-BY-SA card cannot override.",
    },
    "linagora_tunswitch": {
        "layer": "A", "dataset": "linagora/Tunisian_Derja_Dataset",
        "config": "TunSwitchTunisiaOnly", "split": "train", "text_field": "text",
        "license": "cc-by-sa-4.0 (aggregate card); upstream TunSwitch licence unstated",
        "commercial_ok": False,
        "note": "Code-switching transcripts; upstream licence conflict — research only.",
    },
    "fineweb2_aeb": {
        "layer": "A", "dataset": "linagora/fineweb2_Tunisian_Arabic",
        "config": "default", "split": "train", "text_field": "text",
        "license": "odc-by-1.0", "commercial_ok": True,
        "note": "Web crawl; language_score in source should be filtered >= 0.5 in bulk runs.",
    },
    "hamza_unified": {
        "layer": "A", "dataset": "hamzabouajila/tunisian-derja-unified-raw-corpus",
        "config": "default", "split": "train", "text_field": "text",
        "license": "cc-by-sa-4.0 (card); aggregates sources incl. licence-unknown ones",
        "commercial_ok": False,
        "note": "Aggregator of aggregators — provenance risk; research only, and "
               "must be cross-deduped against every other source (it ingests several).",
    },
    # --- Layer B sources -------------------------------------------------
    "abdouuu_chatbot": {
        "layer": "B", "dataset": "abdouuu/tunisian_chatbot_data",
        "config": "default", "split": "train",
        "instruction_field": "instruction", "response_field": "output",
        "license": "apache-2.0", "commercial_ok": True,
        "note": "Alpaca-style Derja QA; answers are MSA-leaning — quality filter advised.",
    },
    "syrinesmati_qr": {
        "layer": "B", "dataset": "Syrinesmati/tunisian-question-response-dataset",
        "config": "default", "split": "train",
        "instruction_field": "instruction", "response_field": "response",
        "license": "cc-by-4.0", "commercial_ok": True,
        "note": "Conversational Derja with categories incl. cultural_knowledge.",
    },
    # --- Layer C sources -------------------------------------------------
    "tunisian_msa_parallel": {
        "layer": "C", "dataset": "tunis-ai/tunisian-msa-parallel-corpus",
        "config": "default", "split": "train", "text_field": None,  # handled specially if present
        "license": "cc-by-4.0", "commercial_ok": True,
        "note": "Derja<->MSA parallel pairs (translation knowledge).",
    },
}

BENCHMARK_FILES = [
    REPO_ROOT / "benchmark/questions/seed_questions.jsonl",
    REPO_ROOT / "benchmark/mission3/original50_questions.jsonl",
    REPO_ROOT / "benchmark/mission3/heldout_questions.jsonl",
]

# --------------------------------------------------------------------------
# Fetching (streamed, paginated, small)
# --------------------------------------------------------------------------

def fetch_rows(dataset: str, config: str, split: str, limit: int) -> list[dict]:
    rows: list[dict] = []
    offset = 0
    while len(rows) < limit:
        n = min(100, limit - len(rows))
        url = (f"{ROWS_API}?dataset={urllib.parse.quote(dataset, safe='')}"
               f"&config={urllib.parse.quote(config)}&split={split}"
               f"&offset={offset}&length={n}")
        req = urllib.request.Request(url, headers={"User-Agent": "mago-prep/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                payload = json.load(r)
        except Exception as exc:  # sampling failure is reported, not hidden
            print(f"  [fetch] {dataset}/{config}: stopped at {len(rows)} rows ({exc})",
                  file=sys.stderr)
            break
        batch = [row.get("row", {}) for row in payload.get("rows", [])]
        if not batch:
            break
        rows.extend(batch)
        offset += len(batch)
    return rows

# --------------------------------------------------------------------------
# Cleaning / tagging
# --------------------------------------------------------------------------

ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_RE = re.compile(r"[A-Za-z]")
TATWEEL = "ـ"
DIACRITICS = re.compile(r"[\u064B-\u0652\u0670]")


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    text = text.replace(TATWEEL, "")
    text = re.sub(r"[إأآ]", "ا", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"[@#]\w+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def script_tag(text: str) -> str:
    ar = len(ARABIC_RE.findall(text))
    la = len(LATIN_RE.findall(text))
    if ar and la:
        return "mixed"
    if ar:
        return "arabic"
    if la:
        return "arabizi"  # Latin-script Derja context; generic Latin tagged the same in Layer A/B
    return "other"


def word_shingles(text: str, n: int = 8) -> set[str]:
    words = normalise(text).lower().split()
    if len(words) < n:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)

# --------------------------------------------------------------------------
# Decontamination
# --------------------------------------------------------------------------

def load_benchmark_shingles() -> set[str]:
    shingles: set[str] = set()
    for path in BENCHMARK_FILES:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                q = json.loads(line)
            except json.JSONDecodeError:
                continue
            text = q.get("question") or q.get("prompt") or ""
            shingles |= word_shingles(text)
    return shingles


def contaminated(text: str, bench_shingles: set[str]) -> bool:
    return bool(word_shingles(text) & bench_shingles)

# --------------------------------------------------------------------------
# Layer builders
# --------------------------------------------------------------------------

def dedup_stage(records: list[dict], text_key: str, bench: set[str], stats: dict) -> list[dict]:
    seen_hash: set[str] = set()
    seen_shingles: list[set] = []
    out = []
    for rec in records:
        text = rec[text_key]
        h = hashlib.sha256(normalise(text).lower().encode()).hexdigest()
        if h in seen_hash:
            stats["dropped_exact_dup"] += 1
            continue
        sh = word_shingles(text, n=5)
        if any(jaccard(sh, prev) >= 0.85 for prev in seen_shingles):
            stats["dropped_near_dup"] += 1
            continue
        if contaminated(text, bench):
            stats["dropped_contaminated"] += 1
            continue
        seen_hash.add(h)
        seen_shingles.append(sh)
        out.append(rec)
    return out


def new_stats() -> dict:
    return {"fetched": 0, "dropped_short": 0, "dropped_exact_dup": 0,
            "dropped_near_dup": 0, "dropped_contaminated": 0, "kept": 0}


def build_layer_a(limit: int, include_research_only: bool) -> tuple[list[dict], dict]:
    bench = load_benchmark_shingles()
    all_stats: dict = {}
    out: list[dict] = []
    for name, src in SOURCES.items():
        if src["layer"] != "A":
            continue
        if not src["commercial_ok"] and not include_research_only:
            all_stats[name] = {"skipped": "research-only/licence-risk source excluded"}
            continue
        stats = new_stats()
        rows = fetch_rows(src["dataset"], src["config"], src["split"], limit)
        stats["fetched"] = len(rows)
        recs = []
        for row in rows:
            text = clean_text(str(row.get(src["text_field"], "")))
            if len(text) < 15:
                stats["dropped_short"] += 1
                continue
            recs.append({"text": text, "source": name, "dataset": src["dataset"],
                         "config": src["config"], "script": script_tag(text),
                         "license": src["license"]})
        recs = dedup_stage(recs, "text", bench, stats)
        stats["kept"] = len(recs)
        all_stats[name] = stats
        out.extend(recs)
    return out, all_stats


def build_layer_b(limit: int, include_research_only: bool) -> tuple[list[dict], dict]:
    bench = load_benchmark_shingles()
    all_stats: dict = {}
    out: list[dict] = []
    for name, src in SOURCES.items():
        if src["layer"] != "B":
            continue
        if not src["commercial_ok"] and not include_research_only:
            all_stats[name] = {"skipped": "research-only/licence-risk source excluded"}
            continue
        stats = new_stats()
        rows = fetch_rows(src["dataset"], src["config"], src["split"], limit)
        stats["fetched"] = len(rows)
        recs = []
        for row in rows:
            instr = clean_text(str(row.get(src["instruction_field"], "")))
            resp = clean_text(str(row.get(src["response_field"], "")))
            if len(instr) < 3 or len(resp) < 3:
                stats["dropped_short"] += 1
                continue
            recs.append({"instruction": instr, "response": resp,
                         "text": instr + " " + resp,
                         "source": name, "dataset": src["dataset"],
                         "script": script_tag(instr), "license": src["license"]})
        recs = dedup_stage(recs, "text", bench, stats)
        for rec in recs:
            rec.pop("text")
        stats["kept"] = len(recs)
        all_stats[name] = stats
        out.extend(recs)
    return out, all_stats


def build_layer_c(limit: int) -> tuple[list[dict], dict]:
    """Layer C is built from MAGO's own verified knowledge base (no external
    download): each KB record becomes a knowledge document."""
    bench = load_benchmark_shingles()
    stats = new_stats()
    kb_path = REPO_ROOT / "corpus/knowledge_base.jsonl"
    recs = []
    if kb_path.exists():
        for line in kb_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            stats["fetched"] += 1
            kb = json.loads(line)
            text = kb.get("fact") or kb.get("text") or json.dumps(kb, ensure_ascii=False)
            recs.append({"text": clean_text(str(text)), "source": "mago_kb",
                         "dataset": "corpus/knowledge_base.jsonl",
                         "script": script_tag(str(text)),
                         "license": "original-authored (MAGO Corpus)"})
    recs = dedup_stage(recs, "text", bench, stats)
    stats["kept"] = len(recs)
    return recs[:limit], {"mago_kb": stats}


def write_jsonl(records: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("layer", choices=["layer-a", "layer-b", "layer-c", "all"])
    ap.add_argument("--limit", type=int, default=300,
                    help="max rows fetched per source (sampling; default 300)")
    ap.add_argument("--out", type=str, default=None)
    ap.add_argument("--outdir", type=str, default="/tmp/mago_layers")
    ap.add_argument("--include-research-only", action="store_true",
                    help="also sample licence-risk sources (tagged; never for commercial path)")
    ap.add_argument("--manifest", type=str, default=None)
    args = ap.parse_args()

    manifest: dict = {"limit_per_source": args.limit,
                      "include_research_only": args.include_research_only, "layers": {}}
    outdir = Path(args.outdir)

    jobs = []
    if args.layer in ("layer-a", "all"):
        jobs.append(("A", lambda: build_layer_a(args.limit, args.include_research_only)))
    if args.layer in ("layer-b", "all"):
        jobs.append(("B", lambda: build_layer_b(args.limit, args.include_research_only)))
    if args.layer in ("layer-c", "all"):
        jobs.append(("C", lambda: build_layer_c(args.limit)))

    for layer, fn in jobs:
        records, stats = fn()
        out_path = Path(args.out) if (args.out and len(jobs) == 1) else outdir / f"layer_{layer.lower()}.jsonl"
        write_jsonl(records, out_path)
        manifest["layers"][layer] = {"output": str(out_path), "total_kept": len(records),
                                     "per_source": stats}
        print(f"Layer {layer}: kept {len(records)} -> {out_path}")
        for src, s in stats.items():
            print(f"  {src}: {s}")

    if args.manifest:
        Path(args.manifest).write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
        print(f"Manifest -> {args.manifest}")


if __name__ == "__main__":
    main()
