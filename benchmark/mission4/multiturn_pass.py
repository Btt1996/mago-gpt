"""Mission 4 R3 — multi-turn completion pass.

The single-shot runners (evaluate_v2 --generate) ask only each item's final
`question`, with no conversation context, so multi-turn items are scored
there without the history they test. This pass re-runs every multi-turn item
properly: the full `turns` sequence is sent through the provider chat
interface (history = all turns except the final one, final turn as the user
message — the turns list already ends with that final user turn, so the
whole list is the message list), and the answer is judged with
evaluate_v2.judge_one.

Judge context disclosure: judge_one builds its prompt from item["question"],
which for these items is only the final turn. The judge is therefore given a
copy of the item whose "question" is the full transcript plus the final
question, so it can apply the rubric (which references the earlier turns).
The candidate generation itself is untouched by this.

These verdicts REPLACE the context-less R1/R2 rows for these items in
reporting; both are kept, labelled.

Checkpointed like judge_sample.py (resume-safe, never re-runs a saved item).

Usage (from benchmark/):
  python mission4/multiturn_pass.py [--delay 7]
Output: mission4/multiturn_results.json
"""
import argparse, asyncio, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
os.environ["MAGO_RETRIEVAL"] = "0"

import httpx  # noqa: E402
from evaluate import build_provider, score_answer  # noqa: E402
from evaluate_v2 import judge_one  # noqa: E402

SOURCES = [
    ("expansion350", os.path.join(BENCH, "questions", "mission4_expansion_350.jsonl")),
    ("sealed60", os.path.join(HERE, "mission4_sealed_questions.jsonl")),
]
OUT = os.path.join(HERE, "multiturn_results.json")


async def chat_with_retry(provider, messages, retries=3):
    for attempt in range(retries + 1):
        try:
            return await provider.chat(list(messages))
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429 and attempt < retries:
                print("  429 rate window — waiting 60s", flush=True)
                await asyncio.sleep(60)
                continue
            raise


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delay", type=float, default=7.0)
    args = ap.parse_args()

    todo = []
    for source, path in SOURCES:
        for line in open(path, encoding="utf-8"):
            if line.strip():
                it = json.loads(line)
                if it.get("turns") or it.get("type") == "multi-turn":
                    todo.append((source, it))
    print(f"multi-turn items: {len(todo)}", flush=True)

    out = {"results": {}}
    if os.path.exists(OUT):
        out = json.load(open(OUT, encoding="utf-8"))
        # generation-error entries are NOT completed work — retry them
        out["results"] = {k: v for k, v in out["results"].items() if "error" not in v}
        print(f"resuming: {len(out['results'])} already saved", flush=True)

    cand = build_provider("gemini")
    judge = build_provider("gemini")
    for k, (source, it) in enumerate(todo):
        if it["id"] in out["results"]:
            continue
        if k and args.delay:
            await asyncio.sleep(args.delay)
        entry = {"source": source, "id": it["id"], "category": it["category"]}
        try:
            if it.get("turns") and isinstance(it["turns"][0], dict):
                messages = list(it["turns"])
                ans = await chat_with_retry(cand, messages)
                transcript_turns = messages
            elif it.get("turns"):
                # turns as plain strings (user turns only, no scripted
                # assistant replies): run them as a real sequential
                # exchange, the model's own replies filling the gaps.
                messages = []
                ans = ""
                for j, t in enumerate(it["turns"]):
                    messages.append({"role": "user", "content": t})
                    if j:
                        await asyncio.sleep(args.delay)
                    ans = await chat_with_retry(cand, messages)
                    messages.append({"role": "assistant", "content": ans})
                transcript_turns = messages
                entry["string_turns_sequential"] = True
            else:
                # mago-bench-482/-483: type=multi-turn but the two user turns
                # are embedded in the `question` text (no `turns` field).
                # Rebuild a real two-turn exchange: send turn 1, take the
                # model's own reply as the assistant turn, then send turn 2.
                import re as _re
                q = it["question"]
                m = _re.split(r"\n(?:Turn 2 — User:|المستخدم \(2\):)\s*", q)
                if len(m) != 2:
                    raise ValueError("embedded-turn split failed")
                t1 = _re.sub(r"^(?:Turn 1 — User:|المحادثة:\s*المستخدم \(1\):)\s*", "", m[0]).strip()
                t2 = m[1].strip()
                messages = [{"role": "user", "content": t1}]
                first = await chat_with_retry(cand, messages)
                messages.append({"role": "assistant", "content": first})
                messages.append({"role": "user", "content": t2})
                await asyncio.sleep(args.delay)
                ans = await chat_with_retry(cand, messages)
                transcript_turns = messages
                entry["embedded_turns_rebuilt"] = True
            entry["answer"] = ans
            entry["keyword"] = score_answer(ans, it.get("expected_keywords", []))
        except Exception as e:  # noqa: BLE001
            entry["answer"] = ""
            entry["error"] = str(e)[:200]
            out["results"][it["id"]] = entry
            with open(OUT, "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False, indent=2)
            print(f"[{k+1}/{len(todo)}] {it['id']} GEN ERROR {entry['error'][:100]}", flush=True)
            continue
        await asyncio.sleep(args.delay)
        transcript = "\n".join(f"{t['role']}: {t['content']}" for t in transcript_turns)
        judge_item = dict(it)
        judge_item["question"] = f"[Conversation transcript]\n{transcript}"
        try:
            entry["judge"] = await judge_one(judge, judge_item, ans)
        except Exception as e:  # noqa: BLE001
            entry["judge"] = {"verdict": "error", "hallucination": False, "reason": str(e)[:200]}
        out["results"][it["id"]] = entry
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"[{k+1}/{len(todo)}] {it['id']} judge={entry['judge']['verdict']}", flush=True)

    print(f"wrote {OUT} ({len(out['results'])} items)")


if __name__ == "__main__":
    asyncio.run(main())
