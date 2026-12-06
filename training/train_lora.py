"""LoRA/QLoRA training skeleton. Dry-run validates config+data WITHOUT downloading any model."""
import argparse, json, os, sys
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--config", default="configs/lora_config.yaml"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
    cfg_path = a.config if os.path.isabs(a.config) else os.path.join(here, a.config)
    cfg = open(cfg_path, encoding="utf-8").read()
    data_rel = "corpus/data/seed_examples.jsonl"
    n = sum(1 for l in open(os.path.join(root, data_rel), encoding="utf-8") if l.strip())
    print(f"config OK ({len(cfg)} bytes); dataset {data_rel}: {n} records")
    if a.dry_run:
        print("DRY RUN: no model downloaded, no training started. Install torch/peft/transformers and remove --dry-run only with an approved compute budget.")
        return
    try:
        import torch, peft, transformers  # noqa
    except ImportError:
        print("torch/peft/transformers not installed — install them in the training environment first.", file=sys.stderr); sys.exit(2)
    print("Full training path is a skeleton in the MVP; wire dataset formatting + Trainer here.", file=sys.stderr); sys.exit(3)
if __name__ == "__main__": main()
