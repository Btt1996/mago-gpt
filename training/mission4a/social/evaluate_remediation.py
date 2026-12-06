#!/usr/bin/env python3
"""Layer S remediation evaluation harness.

Computes BEFORE (v1 code, preserved verbatim in classify_v1_reference.py,
extracted from commit dc6501d) vs AFTER (social_prep.py v2) metrics for:

  1. Language classification — labelled_test_v2.jsonl (160 items):
     accuracy, per-class precision/recall/F1, FULL confusion matrices for
     both versions, Derja->MSA and Derja->unknown_arabic cells, per-region
     and per-script-slice accuracy of v2.
  2. PII scrubbing — pii_test.jsonl (63 synthetic cases):
     span recall on positives, span precision, false-positive rate and
     survival rate on negative controls — reported SEPARATELY.
  3. Quality filtering — quality_test.jsonl (42 authored items):
     3-way (keep/flag/drop) accuracy for v2; v1 (binary keep/drop) mapped
     onto keep/drop with flag counted as its own outcome, plus binary
     keep-vs-not accuracy for a fair comparison.

Every number in LAYER_S_AUDIT_REMEDIATION.md comes from running:
  python3 evaluate_remediation.py --out metrics.json
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import classify_v1_reference as v1
import social_prep as v2

HERE = Path(__file__).resolve().parent
CLASSES_V2 = ["derja_arabic", "derja_arabizi", "msa", "french", "english",
              "mixed", "unknown_arabic"]


def prf(conf: dict, classes: list[str]) -> dict:
    out = {}
    for c in classes:
        tp = conf.get((c, c), 0)
        fp = sum(v for (g, p), v in conf.items() if p == c and g != c)
        fn = sum(v for (g, p), v in conf.items() if g == c and p != c)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[c] = {"precision": round(prec, 4), "recall": round(rec, 4),
                  "f1": round(f1, 4), "support": tp + fn}
    return out


def eval_classifier() -> dict:
    items = [json.loads(l) for l in
             (HERE / "labelled_test_v2.jsonl").read_text(encoding="utf-8").splitlines()
             if l.strip()]
    res = {"n": len(items)}
    for name, fn, classes in (("v1", v1.classify, CLASSES_V2[:-1]),
                              ("v2", v2.classify, CLASSES_V2)):
        conf: Counter = Counter()
        for it in items:
            conf[(it["label"], fn(it["text"]))] += 1
        correct = sum(v for (g, p), v in conf.items() if g == p)
        matrix = {g: {p: conf.get((g, p), 0) for p in classes + (["unknown_arabic"] if name == "v1" else [])}
                  for g in classes}
        derja_n = sum(v for (g, p), v in conf.items() if g == "derja_arabic")
        res[name] = {
            "accuracy": round(correct / len(items), 4),
            "correct": correct,
            "per_class": prf(conf, classes),
            "confusion_matrix": matrix,
            "derja_to_msa": conf.get(("derja_arabic", "msa"), 0),
            "derja_to_unknown_arabic": conf.get(("derja_arabic", "unknown_arabic"), 0),
            "derja_support": derja_n,
            "derja_to_msa_rate": round(conf.get(("derja_arabic", "msa"), 0) / derja_n, 4) if derja_n else 0,
        }
    # v2 slices
    slices: dict = defaultdict(lambda: [0, 0])
    for it in items:
        pred = v2.classify(it["text"])
        for key in (f"region:{it.get('region') or 'n/a'}", f"slice:{it.get('slice')}"):
            slices[key][1] += 1
            slices[key][0] += int(pred == it["label"])
    res["v2_slices"] = {k: {"n": n, "accuracy": round(c / n, 4)}
                        for k, (c, n) in sorted(slices.items())}
    return res


def _pii_metrics(scrub) -> dict:
    cases = [json.loads(l) for l in
             (HERE / "pii_test.jsonl").read_text(encoding="utf-8").splitlines()
             if l.strip()]
    spans_total = spans_caught = 0
    tags_total = 0
    neg_cases = neg_hit = 0
    per_case = []
    for case in cases:
        out, hits = scrub(case["text"])
        n_tags = sum(hits.values()) if isinstance(hits, dict) else 0
        if case["kind"] == "positive":
            caught = 0
            for span in case["spans"]:
                spans_total += 1
                if span not in out:
                    caught += 1
                    spans_caught += 1
            tags_total += n_tags
            per_case.append({"id": case["id"], "spans": len(case["spans"]),
                             "caught": caught, "tags": n_tags})
        else:
            neg_cases += 1
            tags_total += n_tags
            if out != case["text"]:
                neg_hit += 1
            per_case.append({"id": case["id"], "survived": out == case["text"],
                             "tags": n_tags})
    # span precision: caught spans / all redaction tags emitted. A tag that
    # does not correspond to an annotated span (extra redaction in a
    # positive, or any redaction in a negative) counts against precision.
    precision = round(spans_caught / tags_total, 4) if tags_total else 0.0
    return {"span_recall": round(spans_caught / spans_total, 4) if spans_total else 0,
            "spans_caught": spans_caught, "spans_total": spans_total,
            "span_precision": precision, "tags_total": tags_total,
            "negative_cases": neg_cases,
            "negative_hit": neg_hit,
            "negative_fp_rate": round(neg_hit / neg_cases, 4) if neg_cases else 0,
            "negative_survival_rate": round(1 - neg_hit / neg_cases, 4) if neg_cases else 0,
            "per_case": per_case}


def eval_pii() -> dict:
    return {"v1": _pii_metrics(v1.scrub_pii), "v2": _pii_metrics(v2.scrub_pii)}


def eval_quality() -> dict:
    items = [json.loads(l) for l in
             (HERE / "quality_test.jsonl").read_text(encoding="utf-8").splitlines()
             if l.strip()]
    res = {"n": len(items)}
    # v2 three-way
    conf: Counter = Counter()
    for it in items:
        decision, _ = v2.quality_decision(it["text"])
        conf[(it["expected"], decision)] += 1
    correct = sum(v for (g, p), v in conf.items() if g == p)
    res["v2"] = {"accuracy_3way": round(correct / len(items), 4), "correct": correct,
                 "confusion": {f"{g}->{p}": v for (g, p), v in sorted(conf.items()) if g != p},
                 "counters": dict(Counter(p for (_g, p) in conf.elements()))}
    # v1 binary: kept->keep, dropped->drop (v1 has no flag outcome)
    conf1: Counter = Counter()
    for it in items:
        kept, _reason = v1.quality_check(it["text"])
        pred = "keep" if kept else "drop"
        conf1[(it["expected"], pred)] += 1
    correct1 = sum(v for (g, p), v in conf1.items() if g == p)
    binary_correct = sum(v for (g, p), v in conf1.items()
                         if (g == "keep") == (p == "keep"))
    res["v1"] = {"accuracy_3way_mapped": round(correct1 / len(items), 4),
                 "accuracy_binary_keep_vs_not": round(binary_correct / len(items), 4),
                 "confusion": {f"{g}->{p}": v for (g, p), v in sorted(conf1.items()) if g != p}}
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    metrics = {"classifier": eval_classifier(), "pii": eval_pii(),
               "quality": eval_quality()}
    text = json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
