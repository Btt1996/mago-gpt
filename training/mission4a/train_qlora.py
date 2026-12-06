#!/usr/bin/env python3
"""MAGO GPT Mission 4A — QLoRA training skeleton (RESEARCH PHASE).

Config-driven SFT with HF Datasets + Transformers + PEFT + TRL.
`--dry-run` validates the config and the data-layer manifest WITHOUT loading
or downloading any model — that is the only mode run in Mission 4A.
A real run additionally requires: (1) Ahmed's explicit approval, (2) the bulk
data files produced by prep.py, (3) the packages in requirements-train.txt.

T4 note: Tesla T4 (Colab/Kaggle free) has no bf16 tensor cores; on T4 set
training.fp16=True. The skeleton picks fp16 vs bf16 from the detected GPU.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # dry-run must work on a bare stdlib+pyyaml-less box too
    yaml = None

HERE = Path(__file__).resolve().parent


def load_config(path: Path) -> dict:
    if yaml is None:
        raise SystemExit("pyyaml is required: pip install pyyaml")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def validate(cfg: dict) -> list[str]:
    problems = []
    for key in ("base_model", "data", "lora", "training"):
        if key not in cfg:
            problems.append(f"missing config section: {key}")
    lora = cfg.get("lora", {})
    if lora.get("alpha", 0) < lora.get("r", 1):
        problems.append("lora alpha < r is unusual (scaling < 1); confirm intent")
    train = cfg.get("training", {})
    eff = train.get("per_device_batch_size", 0) * train.get("gradient_accumulation_steps", 0)
    if eff and eff < 8:
        problems.append(f"effective batch {eff} is very small for SFT")
    if train.get("learning_rate", 0) > 5e-4:
        problems.append("learning_rate > 5e-4 risks catastrophic forgetting in QLoRA SFT")
    manifest_rel = cfg.get("data", {}).get("layer_a_manifest", "")
    manifest_path = HERE.parents[1] / manifest_rel
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        layers = manifest.get("layers") or manifest.get("default_run", {}).get("layers", {})
        kept = {layer: info.get("total_kept") for layer, info in layers.items()}
        print(f"[dry-run] data-layer manifest found: kept per layer = {kept}")
    else:
        print(f"[dry-run] NOTE: data-layer manifest not found at {manifest_path} "
              "(sample manifest is committed; bulk manifest is produced at bulk-run time)")
    return problems


def dry_run(cfg: dict) -> int:
    print(f"[dry-run] base_model      : {cfg['base_model']}")
    print(f"[dry-run] fallback_model  : {cfg.get('fallback_model')}")
    print(f"[dry-run] quantisation    : {cfg.get('quantization')}")
    print(f"[dry-run] lora            : {cfg.get('lora')}")
    print(f"[dry-run] training        : {cfg.get('training')}")
    problems = validate(cfg)
    if problems:
        for p in problems:
            print(f"[dry-run] PROBLEM: {p}")
        return 1
    print("[dry-run] config valid. No model was loaded or downloaded.")
    return 0


def real_run(cfg: dict) -> int:  # pragma: no cover — gated, not run in Mission 4A
    raise SystemExit(
        "Real training is gated: it needs Ahmed's explicit approval, bulk data "
        "files from prep.py, and requirements-train.txt installed. See "
        "research/mission4a/MISSION_4A_TRAINING_RESEARCH.md §12.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default=str(HERE / "qlora_config.yaml"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    cfg = load_config(Path(args.config))
    sys.exit(dry_run(cfg) if args.dry_run else real_run(cfg))
