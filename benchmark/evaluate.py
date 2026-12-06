import asyncio, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apps", "api"))
os.environ.pop("HUGGINGFACE_API_TOKEN", None); os.environ.pop("OPENAI_API_KEY", None)
from app.providers.demo import DemoProvider

async def main():
    qs = [json.loads(l) for l in open(os.path.join(os.path.dirname(__file__), "questions", "seed_questions.jsonl"), encoding="utf-8") if l.strip()]
    p = DemoProvider(); passed = 0; manual = 0
    for item in qs:
        ans = (await p.chat([{"role": "user", "content": item["question"]}])).lower()
        kws = [k for k in item["expected_keywords"] if k]
        if not kws: manual += 1; continue
        hits = sum(1 for k in kws if k.lower() in ans)
        if hits >= (len(kws) + 1) // 2: passed += 1
    scored = len(qs) - manual
    print(f"provider=demo questions={len(qs)} auto_scored={scored} manual_review={manual} passed={passed} score={passed}/{scored} ({(100*passed/scored if scored else 0):.1f}%)")
    print("NOTE: demo provider is a canned-response stub; a low score is expected and honest.")
asyncio.run(main())
