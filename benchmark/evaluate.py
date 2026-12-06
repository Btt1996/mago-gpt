"""MAGO Benchmark evaluator.

Usage:
  python evaluate.py                      # demo provider (offline, default)
  python evaluate.py --provider gemini    # live Gemini free-tier run
  python evaluate.py --provider gemini --delay 7 --out results.json

Scoring (identical for every provider): a question passes if >= half of its
expected_keywords appear (case-insensitive) in the answer; an empty keyword
list means manual review (excluded from the auto score).

Gemini runs are spaced (--delay seconds between calls) to respect the free
tier's rate window, and HTTP 429 is retried with a 60s wait (429 on Ahmed's
AI Studio keys is a rate window, not a hard cap). The API key comes from
GEMINI_API_KEY, or — inside Muse's environment — from the registered
custom.google-ai-studio connector via dynamic_credentials (surrogate only,
in-process, never printed or written to disk).
"""
import argparse, asyncio, json, os, sys, time

# httpx crashes on bracketed IPv6 entries ([::1]) in NO_PROXY in some sandboxes.
for _var in ("NO_PROXY", "no_proxy"):
    if _var in os.environ:
        os.environ[_var] = ",".join(
            e for e in os.environ[_var].split(",") if not e.strip().startswith("["))

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apps", "api"))


def build_provider(name):
    if name == "demo":
        from app.providers.demo import DemoProvider
        return DemoProvider()
    if name == "gemini":
        if not os.environ.get("GEMINI_API_KEY"):
            sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
            from dynamic_credentials import dynamic_credential_entry
            # Mission 4: MAGO_CONNECTOR rotates the credential source across
            # Ahmed's registered AI Studio connectors when 429 windows bite
            # (same pattern as benchmark/adversarial/run_adversarial.py).
            # Default unchanged: custom.google-ai-studio.
            conn = os.environ.get("MAGO_CONNECTOR", "custom.google-ai-studio")
            os.environ["GEMINI_API_KEY"] = dynamic_credential_entry(
                conn)["surrogate"]
        from app.providers.gemini import GeminiProvider
        return GeminiProvider()
    raise SystemExit(f"unknown provider: {name}")


def score_answer(answer: str, expected_keywords) -> str:
    """The benchmark's keyword scorer, extracted verbatim from main() by the
    2026-12-06 audit (MAGO-AUD-010) so it can be unit-tested. Behaviour is
    intentionally UNCHANGED: >= half (rounded up) of the non-empty keywords
    appearing as case-insensitive substrings = pass; no keywords = manual.
    Known weaknesses of this scorer are documented in AUDIT_REPORT.md —
    do not change the formula without re-baselining every published score."""
    kws = [k for k in expected_keywords if k]
    if not kws:
        return "manual"
    hits = sum(1 for k in kws if k.lower() in answer.lower())
    return "pass" if hits >= (len(kws) + 1) // 2 else "fail"


async def ask_with_retry(provider, question, retries=3):
    import httpx
    for attempt in range(retries + 1):
        try:
            return await provider.chat([{"role": "user", "content": question}])
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429 and attempt < retries:
                print("  429 rate window — waiting 60s", flush=True)
                await asyncio.sleep(60)
                continue
            raise


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="demo", choices=["demo", "gemini"])
    ap.add_argument("--delay", type=float, default=None,
                    help="seconds between calls (default: 0 demo, 7 gemini)")
    ap.add_argument("--out", default=None, help="write per-question results JSON here")
    args = ap.parse_args()
    delay = args.delay if args.delay is not None else (7.0 if args.provider == "gemini" else 0.0)

    qs = [json.loads(l) for l in open(os.path.join(os.path.dirname(__file__), "questions", "seed_questions.jsonl"), encoding="utf-8") if l.strip()]
    p = build_provider(args.provider)
    print(f"provider={p.name} model={getattr(p, 'model', '-')} questions={len(qs)} delay={delay}s", flush=True)

    passed = manual = errors = 0
    results = []
    for i, item in enumerate(qs):
        if i and delay:
            await asyncio.sleep(delay)
        try:
            ans = await ask_with_retry(p, item["question"])
        except Exception as e:  # noqa: BLE001 — record and continue the run
            errors += 1
            results.append({"id": item["id"], "category": item["category"], "error": str(e)[:200]})
            print(f"[{i+1}/{len(qs)}] {item['id']} ERROR {str(e)[:120]}", flush=True)
            continue
        verdict = score_answer(ans, item["expected_keywords"])
        if verdict == "manual":
            manual += 1
        elif verdict == "pass":
            passed += 1
        results.append({"id": item["id"], "category": item["category"], "verdict": verdict,
                        "answer": ans})
        print(f"[{i+1}/{len(qs)}] {item['id']} {verdict}", flush=True)

    scored = len(qs) - manual - errors
    pct = 100 * passed / scored if scored else 0.0
    print(f"provider={p.name} questions={len(qs)} auto_scored={scored} manual_review={manual} errors={errors} passed={passed} score={passed}/{scored} ({pct:.1f}%)")
    if p.name == "demo":
        print("NOTE: demo provider is a canned-response stub; a low score is expected and honest.")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({"provider": p.name, "model": getattr(p, "model", None),
                       "passed": passed, "auto_scored": scored, "manual_review": manual,
                       "errors": errors, "results": results}, f, ensure_ascii=False, indent=2)
        print(f"results written to {args.out}")


if __name__ == "__main__":
    asyncio.run(main())
