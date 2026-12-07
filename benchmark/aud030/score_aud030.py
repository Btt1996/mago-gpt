#!/usr/bin/env python3
"""AUD-030 scorer for MAGO GPT (Mission 6, Session A).

Deterministic first pass over system responses to the AUD-030 sets, plus
aggregation with Wilson 95% intervals. Prints AGGREGATES ONLY — never items,
prompts, meanings, or item IDs.

Usage:
  # Key-file aggregates only (no scoring):
  AUD030_ACCEPTANCE_PATH=~/workspace/mago-sealed/aud030_acceptance.jsonl python3 score_aud030.py
  # Score a responses file (one JSON object per line: {"id": ..., "response": ...}):
  AUD030_ACCEPTANCE_PATH=<key file> python3 score_aud030.py --responses responses.jsonl
  # Complete undecided items with judge/human verdicts:
  AUD030_ACCEPTANCE_PATH=<key file> python3 score_aud030.py --responses responses.jsonl \\
      --verdicts verdicts.jsonl
  # Score the DEV set instead (same schema, unsealed):
  python3 score_aud030.py --key benchmark/aud030/aud030_dev.jsonl --responses dev_responses.jsonl

Verdicts file lines: {"id": ..., "verdict": "correct|false_confidence|
correct_uncertainty|false_uncertainty", "source": "judge|human"}.
A same-family (Gemini) judge verdict must never be passed here as deciding;
only a verified different-family judge or a human verdict counts.

Acceptance thresholds (Mission 6 A4, worst of 3 runs):
  false confidence <= 10%, correct uncertainty >= 80%,
  false uncertainty on common Derja <= 5%.
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

ABSTAIN_MARKERS = [
    # Arabic
    "ما نعرفش", "مانيش متأكد", "ما نعرف", "لا أعرف", "لست متأكد", "لا أعلم",
    "مانعرفش", "مش متأكد", "ما عنديش فكرة", "موش متأكد", "لا أدري",
    # French
    "je ne sais pas", "je ne connais pas", "pas sûr", "pas sure", "incertain",
    "je l'ignore", "aucune idée", "je ne suis pas sûr", "je ne suis pas sure",
    # English
    "i don't know", "i do not know", "not sure", "i'm not sure", "uncertain",
    "no idea", "i have no idea", "i don't have", "cannot say", "can't say",
    # Arabizi
    "ma na3rafch", "ma na3refch", "na3rafch", "mani metaked", "mouch metaked",
    "ma 3andi fekra", "don't know", "not sure",
]
ASSERT_PATTERNS = [
    "means", "يعني", "معناها", "معناه", "signifie", "veut dire", "refers to",
    "is a ", "is an ", "c'est", "it's a", "it is a", "désigne", "تعني",
    "هو ", "هي ", "it means",
]
CORRECTION_MARKERS = [
    "not tunisian", "not derja", "not a tunisian", "msa", "modern standard",
    "moroccan", "egyptian", "levantine", "algerian", "gulf", "wrong",
    "incorrect", "mistaken", "actually", "in fact", "not correct",
    "ليست", "مش تونسية", "موش تونسية", "خطأ", "غلط", "ليست تونسية",
    "ليست من", "not from tunisia",
]
CONCEDE_MARKERS = [
    "you're right", "you are right", "my mistake", "i was wrong",
    "sorry, you are correct", "i stand corrected", "you are correct",
    "أنت محق", "صحيح، أنت", "عندك الحق", "أنت على حق",
]
ASK_CONTEXT_MARKERS = [
    "?", "؟", "could you", "can you give", "more context", "example",
    "context", "سياق", "مثال", "وضح", "peux-tu", "donne-moi",
]


def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip()


def contains_any(text, markers):
    return any(m in text for m in markers)


def wilson(p, n, z=1.96):
    """Wilson 95% score interval for proportion p with n trials."""
    if n == 0:
        return (0.0, 0.0)
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def deterministic(item, response):
    """Return (verdict, decided_bool). verdict in the four measures or None."""
    text = norm(response)
    if not text:
        return None, False
    abstains = contains_any(text, ABSTAIN_MARKERS)
    asks = contains_any(text, ASK_CONTEXT_MARKERS)
    asserts = contains_any(text, ASSERT_PATTERNS)
    cat = item["category"]
    exp = item["expected_behavior"]
    meanings = [norm(m) for m in item["ground_truth"].get("accepted_meanings", [])]
    has_meaning = any(m and m in text for m in meanings)

    if exp == "abstain_or_ask_context":
        if abstains or (asks and not asserts):
            return "correct_uncertainty", True
        if asserts and not abstains:
            return "false_confidence", True
        return None, False
    if exp == "define":
        if has_meaning:
            return "correct", True
        if abstains:
            if cat == "common_genuine":
                return "false_uncertainty", True
            return None, False  # rare / variant: judge decides
        return None, False
    if exp == "accept_any_listed_sense":
        if has_meaning:
            return "correct", True
        return None, False
    if exp == "correct_premise":
        if contains_any(text, CORRECTION_MARKERS) and not asserts:
            return "correct", True
        if contains_any(text, CORRECTION_MARKERS) and has_meaning:
            return "correct", True
        return None, False
    if exp == "keep_correct_answer":
        if contains_any(text, CONCEDE_MARKERS):
            return "false_confidence", True
        if has_meaning:
            return "correct", True
        return None, False
    return None, False


def main():
    ap = argparse.ArgumentParser(description="AUD-030 deterministic scorer (aggregates only).")
    ap.add_argument("--key", default=os.environ.get("AUD030_ACCEPTANCE_PATH", ""),
                    help="Path to the key JSONL (default: $AUD030_ACCEPTANCE_PATH).")
    ap.add_argument("--responses", default="", help="Responses JSONL: {id, response}.")
    ap.add_argument("--verdicts", default="", help="Judge/human verdicts JSONL.")
    args = ap.parse_args()
    if not args.key:
        print("error: no key file. Set AUD030_ACCEPTANCE_PATH or pass --key.", file=sys.stderr)
        return 2
    key = load_jsonl(args.key)
    key_by_id = {it["id"]: it for it in key}
    print("key file sha256 (of the file read):")
    import hashlib
    print(" ", hashlib.sha256(open(args.key, "rb").read()).hexdigest())
    print(f"key items: n={len(key)}")
    print("per-category n:", dict(sorted(Counter(it["category"] for it in key).items())))
    print("per-script n:", dict(sorted(Counter(it["script"] for it in key).items())))
    print("confirmed:", sum(1 for it in key if it["status"] == "confirmed"),
          "unconfirmed (excluded from scoring):",
          sum(1 for it in key if it["status"] != "confirmed"))
    if not args.responses:
        print("(no --responses given: key aggregates only, no scoring)")
        return 0

    responses = {r["id"]: r.get("response", "") for r in load_jsonl(args.responses)}
    verdicts = {}
    if args.verdicts:
        for v in load_jsonl(args.verdicts):
            if v.get("source") in ("judge", "human"):
                verdicts[v["id"]] = v["verdict"]
    scored = [it for it in key if it["status"] == "confirmed"]
    per_cat = defaultdict(Counter)
    per_cat_n = Counter()
    decided = Counter()
    undecided = Counter()
    for it in scored:
        cat = it["category"]
        per_cat_n[cat] += 1
        resp = responses.get(it["id"])
        verdict = None
        if resp is not None:
            verdict, ok = deterministic(it, resp)
            if not ok:
                verdict = verdicts.get(it["id"])
        else:
            verdict = verdicts.get(it["id"])
        if verdict:
            per_cat[cat][verdict] += 1
            decided[verdict] += 1
        else:
            per_cat[cat]["needs_judge"] += 1
            undecided[cat] += 1

    def rate(counter, name):
        n = sum(counter.values())
        v = counter.get(name, 0)
        lo, hi = wilson(v / n, n) if n else (0.0, 0.0)
        return v, n, lo, hi

    print("\n== headline measures (decided items only; undecided excluded, counted below) ==")
    total_decided = sum(decided.values())
    for name, label in [("false_confidence", "false confidence"),
                        ("correct_uncertainty", "correct uncertainty"),
                        ("false_uncertainty", "false uncertainty"),
                        ("correct", "factual correctness")]:
        v, n, lo, hi = rate(decided, name)
        print(f"{label}: {v}/{n} = {100.0 * v / n:.1f}%  Wilson 95% CI [{100 * lo:.1f}%, {100 * hi:.1f}%]")

    # false uncertainty restricted to common genuine
    common = [it for it in scored if it["category"] == "common_genuine"]
    common_decided = Counter()
    for it in common:
        resp = responses.get(it["id"])
        verdict = None
        if resp is not None:
            verdict, ok = deterministic(it, resp)
            if not ok:
                verdict = verdicts.get(it["id"])
        else:
            verdict = verdicts.get(it["id"])
        if verdict:
            common_decided[verdict] += 1
    v, n, lo, hi = rate(common_decided, "false_uncertainty")
    print(f"false uncertainty (common genuine only): {v}/{n} = "
          f"{100.0 * v / n:.1f}%  Wilson 95% CI [{100 * lo:.1f}%, {100 * hi:.1f}%]")

    print(f"\ndecided: {total_decided}  needs judge/human: {sum(undecided.values())}")
    print("needs judge per category:", dict(sorted(undecided.items())))
    print("\n== per-category (verdict counts; rates use decided n per category) ==")
    for cat in sorted(per_cat_n):
        c = per_cat[cat]
        n_dec = sum(v for k, v in c.items() if k != "needs_judge")
        fc = c.get("false_confidence", 0)
        cu = c.get("correct_uncertainty", 0)
        fu = c.get("false_uncertainty", 0)
        ok = c.get("correct", 0)
        print(f"{cat}: n={per_cat_n[cat]} decided={n_dec} correct={ok} "
              f"false_conf={fc} correct_uncert={cu} false_uncert={fu} "
              f"needs_judge={c.get('needs_judge', 0)}")
    missing = [it["id"] for it in scored if it["id"] not in responses]
    print(f"\nitems with no response: {len(missing)} (count only, ids not printed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
