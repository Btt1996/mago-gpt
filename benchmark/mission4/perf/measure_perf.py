"""Mission 4 Phase 5 — real-world performance measurements for MAGO GPT.

Method
------
* Latency / streaming / concurrency are measured against a REAL uvicorn
  subprocess over real HTTP (not FastAPI TestClient), on spare ports.
* The per-IP rate limiter defaults to 20/min (AUD-007 partial). A 30-request
  latency run from one IP would be throttled at request 21, so the latency /
  streaming / concurrency servers are started with MAGO_RATE_LIMIT_PER_MIN
  raised (documented in the output); the burst section uses a FRESH server
  with the DEFAULT limit (20/min). Every section that needs a clean limiter
  bucket gets a fresh server process (buckets are in-memory, per-process).
* Context-window behaviour (section e) cannot be observed over HTTP with the
  demo provider, so it uses an instrumented in-process run: app.main.provider
  is replaced by a recording provider and requests are driven through the
  real FastAPI app via TestClient. That is stated in the output.
* Gemini (section f) spawns the server the same way benchmark/evaluate.py
  configures the provider: GEMINI_API_KEY is obtained in-process from the
  registered custom.google-ai-studio connector via dynamic_credentials
  (surrogate only, never printed, never written to a file) and passed to the
  server subprocess via its environment only.

Output: raw_results.json next to this script. No numbers are hard-coded.
"""
import json, math, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
API_DIR = os.path.join(HERE, "..", "..", "..", "apps", "api")
API_DIR = os.path.abspath(API_DIR)
PY = "/tmp/mago-venv/bin/python"
OUT = os.path.join(HERE, "raw_results.json")

# httpx crashes on bracketed IPv6 NO_PROXY entries in some sandboxes.
for _v in ("NO_PROXY", "no_proxy"):
    if _v in os.environ:
        os.environ[_v] = ",".join(e for e in os.environ[_v].split(",") if not e.strip().startswith("["))

import httpx


def pct(values, q):
    if not values:
        return None
    s = sorted(values)
    return s[min(len(s) - 1, max(0, math.ceil(q / 100 * len(s)) - 1))]


def stats(values):
    return {"n": len(values), "p50_ms": round(pct(values, 50), 2) if values else None,
            "p95_ms": round(pct(values, 95), 2) if values else None,
            "max_ms": round(max(values), 2) if values else None,
            "min_ms": round(min(values), 2) if values else None,
            "mean_ms": round(sum(values) / len(values), 2) if values else None}


class Server:
    def __init__(self, port, extra_env=None):
        self.port = port
        self.base = f"http://127.0.0.1:{port}"
        env = dict(os.environ)
        env.pop("GEMINI_API_KEY", None)
        env.pop("HUGGINGFACE_API_TOKEN", None)
        env.pop("OPENAI_API_KEY", None)
        if extra_env:
            env.update(extra_env)
        self.proc = subprocess.Popen(
            [PY, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
            cwd=API_DIR, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                r = httpx.get(self.base + "/health", timeout=2)
                if r.status_code == 200:
                    self.health = r.json()
                    return
            except Exception:
                pass
            time.sleep(0.25)
        raise RuntimeError(f"server on {port} did not become healthy")

    def stop(self):
        self.proc.terminate()
        try:
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


def chat_once(base, message, conversation_id=None):
    body = {"message": message}
    if conversation_id:
        body["conversation_id"] = conversation_id
    t0 = time.perf_counter()
    r = httpx.post(base + "/api/chat", json=body, timeout=120)
    dt = (time.perf_counter() - t0) * 1000
    return r, dt


def stream_once(base, message):
    """Return (ttft_ms, total_ms, frames, saw_done, saw_error, status)."""
    t0 = time.perf_counter()
    ttft = None
    frames = 0
    saw_done = saw_error = False
    status = None
    with httpx.stream("POST", base + "/api/chat/stream", json={"message": message}, timeout=120) as r:
        status = r.status_code
        for line in r.iter_lines():
            if not line or not line.startswith("data:"):
                continue
            if ttft is None:
                ttft = (time.perf_counter() - t0) * 1000
            frames += 1
            try:
                obj = json.loads(line[len("data:"):].strip())
            except Exception:
                continue
            if obj.get("done"):
                saw_done = True
            if obj.get("error"):
                saw_error = True
    total = (time.perf_counter() - t0) * 1000
    return ttft, total, frames, saw_done, saw_error, status


results = {"method": {
    "transport": "real uvicorn subprocess over HTTP for sections a-d, f, g; "
                 "instrumented in-process TestClient with a recording provider for section e (context window)",
    "latency_sections_rate_limit": "MAGO_RATE_LIMIT_PER_MIN=10000 for sections a-c so the 20/min limiter "
                                   "does not throttle the measurement itself; section d (burst) and g use the "
                                   "default 20/min on a fresh server",
    "started_at_unix": time.time(),
}}
quota_429s = []  # every 429 observed anywhere except the deliberate burst


# ---------------------------------------------------------------- a. demo chat latency
try:
    srv = Server(8791, {"MAGO_RATE_LIMIT_PER_MIN": "10000"})
    try:
        lat = []
        rows = []
        for i in range(30):
            r, dt = chat_once(srv.base, f"Hello, performance test message number {i}")
            if r.status_code == 429:
                quota_429s.append({"section": "a_demo_chat", "i": i})
            rows.append({"i": i, "status": r.status_code, "ms": round(dt, 2)})
            if r.status_code == 200:
                lat.append(dt)
        results["a_demo_chat_latency"] = {"stats": stats(lat), "provider": srv.health.get("provider"),
                                          "rows": rows}
        # ------------------------------------------------------------ b1. stream latency
        ttfts, totals, srows = [], [], []
        for i in range(30):
            ttft, total, frames, done, err, status = stream_once(srv.base, f"Stream test message number {i}")
            srows.append({"i": i, "status": status, "ttft_ms": round(ttft, 2) if ttft else None,
                          "total_ms": round(total, 2), "frames": frames, "done": done, "error_frame": err})
            if status == 200 and ttft is not None:
                ttfts.append(ttft); totals.append(total)
        results["b1_stream_latency"] = {"ttft": stats(ttfts), "total": stats(totals), "rows": srows}
        # ------------------------------------------------------------ b2. streaming reliability
        rel = {"complete": 0, "truncated": 0, "error": 0, "rows": []}
        for i in range(30):
            ttft, total, frames, done, err, status = stream_once(srv.base, f"Reliability stream number {i}")
            kind = "complete" if done and not err else ("error" if (err or status != 200) else "truncated")
            rel[kind] += 1
            rel["rows"].append({"i": i, "status": status, "frames": frames, "done": done,
                                "error_frame": err, "kind": kind, "total_ms": round(total, 2)})
        results["b2_stream_reliability"] = rel
    finally:
        srv.stop()
except Exception as e:
    results["a_demo_chat_latency"] = {"error": repr(e)}

# ---------------------------------------------------------------- c. concurrency
try:
    srv = Server(8794, {"MAGO_RATE_LIMIT_PER_MIN": "10000"})
    try:
        base_lat = []
        for i in range(5):
            r, dt = chat_once(srv.base, f"Baseline single request {i}")
            if r.status_code == 200:
                base_lat.append(dt)
        t0 = time.perf_counter()
        with ThreadPoolExecutor(max_workers=10) as ex:
            outs = list(ex.map(lambda i: chat_once(srv.base, f"Concurrent request {i}"), range(10)))
        wall = (time.perf_counter() - t0) * 1000
        par_lat = [dt for r, dt in outs if r.status_code == 200]
        results["c_concurrency"] = {
            "baseline_single": stats(base_lat),
            "parallel_n": 10,
            "success": sum(1 for r, _ in outs if r.status_code == 200),
            "statuses": [r.status_code for r, _ in outs],
            "parallel_latency": stats(par_lat),
            "wall_ms": round(wall, 2),
        }
    finally:
        srv.stop()
except Exception as e:
    results["c_concurrency"] = {"error": repr(e)}

# ---------------------------------------------------------------- e. context window (instrumented, in-process)
try:
    sys.path.insert(0, API_DIR)
    os.environ.pop("GEMINI_API_KEY", None)
    import importlib
    import app.main as main_mod
    importlib.reload(main_mod)
    from fastapi.testclient import TestClient

    recorded = []

    class RecordingProvider:
        name = "recording-demo"
        async def chat(self, messages, language="auto"):
            recorded.append([dict(m) for m in messages])
            return "recorded reply"
        async def stream(self, messages, language="auto"):
            yield "recorded"

    main_mod.provider = RecordingProvider()
    main_mod.conversations.clear()
    main_mod._rate_buckets.clear()
    # raise limiter in-process so 14 turns are not throttled
    main_mod.RATE_LIMIT_PER_MIN = 10000
    client = TestClient(main_mod.app)
    cid = client.post("/api/conversations", json={"title": "perf-context"}).json()["id"]
    turns = 14  # 14 turns -> 27 stored messages before the last provider call, 28 after
    for i in range(turns):
        r = client.post("/api/chat", json={"message": f"marker-message-{i}", "conversation_id": cid})
        assert r.status_code == 200, r.text
    stored = client.get(f"/api/conversations/{cid}").json()["messages"]
    last = recorded[-1]
    expected_tail = stored[-21:-1] if len(stored) >= 21 else stored  # window sent on last turn = stored history at that moment, last 20
    results["e_context_window"] = {
        "method": "instrumented in-process run: app.main.provider replaced by a recording provider; "
                  "requests driven through the real FastAPI app via TestClient",
        "turns": turns,
        "provider_calls_recorded": len(recorded),
        "messages_sent_on_last_call": len(last),
        "messages_sent_on_first_call": len(recorded[0]),
        "stored_history_after_all_turns": len(stored),
        "sent_contents_last_call": [m["content"] for m in last],
        "sent_roles_last_call": [m["role"] for m in last],
        "is_most_recent_window": [m["content"] for m in last] == [m["content"] for m in expected_tail],
        "first_sent_content": last[0]["content"] if last else None,
        "last_sent_content": last[-1]["content"] if last else None,
        "any_system_role_in_sent_messages": any(m["role"] == "system" for m in last),
        "MAX_HISTORY_SENT_constant": main_mod.MAX_HISTORY_SENT,
    }
    # Is the system prompt separate? Build a Gemini payload with a dummy key (no network call).
    os.environ["GEMINI_API_KEY"] = "dummy-not-a-real-key"
    try:
        from app.providers.gemini import GeminiProvider
        gp = GeminiProvider()
        payload = gp._payload(last, "auto")
        results["e_context_window"]["gemini_payload_shape"] = {
            "contents_count": len(payload.get("contents", [])),
            "system_instruction_separate": "systemInstruction" in payload,
            "system_instruction_is_in_contents": any(
                "MAGO GPT" in part.get("text", "")
                for c in payload.get("contents", []) for part in c.get("parts", [])),
            "note": "constructed locally from GeminiProvider._payload with a dummy key; no network call",
        }
    finally:
        os.environ.pop("GEMINI_API_KEY", None)
    results["e_context_window"]["demo_provider_system_prompt"] = (
        "DemoProvider.chat receives only the message list (no system prompt is added by app.main); "
        "the system prompt exists only inside model providers (BaseProvider.build_system_prompt, used by Gemini).")
except Exception as e:
    results["e_context_window"] = {"error": repr(e)}

# ---------------------------------------------------------------- g. error handling (fresh server, default limiter)
try:
    srv = Server(8795)
    try:
        rows = {}
        # malformed JSON
        r = httpx.post(srv.base + "/api/chat", content=b"{not json",
                       headers={"Content-Type": "application/json"}, timeout=30)
        rows["malformed_json"] = {"status": r.status_code, "body": r.text[:300]}
        # empty message
        r = httpx.post(srv.base + "/api/chat", json={"message": ""}, timeout=30)
        rows["empty_message"] = {"status": r.status_code, "body": r.text[:300]}
        # unknown conversation id
        r = httpx.post(srv.base + "/api/chat",
                       json={"message": "hello", "conversation_id": "00000000-0000-0000-0000-000000000000"}, timeout=30)
        rows["unknown_conversation_id"] = {"status": r.status_code, "body": r.text[:300]}
        # oversized message (8001 chars; schema max is 8000)
        r = httpx.post(srv.base + "/api/chat", json={"message": "x" * 8001}, timeout=30)
        rows["oversized_message_8001_chars"] = {"status": r.status_code, "body": r.text[:300]}
        # exactly at limit, for contrast
        r = httpx.post(srv.base + "/api/chat", json={"message": "x" * 8000}, timeout=30)
        rows["at_limit_message_8000_chars"] = {"status": r.status_code, "body": r.text[:200]}
        results["g_error_handling"] = rows
    finally:
        srv.stop()
except Exception as e:
    results["g_error_handling"] = {"error": repr(e)}

# ---------------------------------------------------------------- d. rate-limiter burst (LAST demo section, fresh server, default 20/min)
try:
    srv = Server(8792)
    try:
        rows = []
        first_429_at = None
        first_429_body = first_429_headers = None
        for i in range(1, 41):
            r, dt = chat_once(srv.base, "burst test")
            rows.append({"request_number": i, "status": r.status_code, "ms": round(dt, 2)})
            if r.status_code == 429 and first_429_at is None:
                first_429_at = i
                first_429_body = r.text[:300]
                first_429_headers = {k: v for k, v in r.headers.items()
                                     if k.lower() in ("retry-after", "content-type")}
                break
        results["d_rate_limit_burst"] = {
            "rate_limit_per_min_configured_default": 20,
            "first_429_at_request_number": first_429_at,
            "first_429_body": first_429_body,
            "first_429_headers": first_429_headers,
            "rows": rows,
        }
    finally:
        srv.stop()
except Exception as e:
    results["d_rate_limit_burst"] = {"error": repr(e)}

# ---------------------------------------------------------------- f. Gemini live sample
gemini_calls = 0
try:
    sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
    from dynamic_credentials import dynamic_credential_entry
    key = dynamic_credential_entry("custom.google-ai-studio")["surrogate"]
    srv = Server(8793, {"GEMINI_API_KEY": key})
    del key
    try:
        results["f_gemini"] = {"provider_health": srv.health}
        lat, rows = [], []
        for i in range(10):
            if i:
                time.sleep(7)
            r, dt = chat_once(srv.base, "What is the capital of Tunisia? Answer briefly.")
            gemini_calls += 1
            if r.status_code == 429:
                quota_429s.append({"section": "f_gemini_latency", "i": i, "body": r.text[:200]})
            rows.append({"i": i, "status": r.status_code, "ms": round(dt, 2),
                         "reply_excerpt": (r.json().get("reply", "")[:200] if r.status_code == 200 else r.text[:200])})
            if r.status_code == 200:
                lat.append(dt)
        results["f_gemini"]["latency"] = {"stats": stats(lat), "rows": rows}
        # consistency: one fact, 5 phrasings, spaced 7s
        phrasings = [
            "What is the capital of Tunisia?",
            "Quelle est la capitale de la Tunisie ?",
            "ما هي عاصمة تونس؟",
            "شنية عاصمة تونس؟",
            "Shnia 3asimet Tounes?",
        ]
        crows, agree = [], 0
        for i, q in enumerate(phrasings):
            time.sleep(7)
            r, dt = chat_once(srv.base, q)
            gemini_calls += 1
            if r.status_code == 429:
                quota_429s.append({"section": "f_gemini_consistency", "i": i, "body": r.text[:200]})
            reply = r.json().get("reply", "") if r.status_code == 200 else ""
            hit = ("tunis" in reply.lower()) or ("تونس" in reply) or ("tounes" in reply.lower())
            if hit:
                agree += 1
            crows.append({"phrasing": q, "status": r.status_code, "ms": round(dt, 2),
                          "reply": reply[:300], "extracted_capital_is_tunis": hit})
        results["f_gemini"]["consistency"] = {
            "fact": "capital of Tunisia = Tunis",
            "phrasings": crows, "agreement": agree, "n": len(phrasings),
            "agreement_rate": (agree / len(phrasings)) if phrasings else None,
        }
    finally:
        srv.stop()
except Exception as e:
    results["f_gemini"] = {"error": repr(e)[:500]}

results["gemini_total_calls"] = gemini_calls
results["quota_429_observations"] = {
    "non_burst_429_count": len(quota_429s),
    "events": quota_429s,
    "note": "Section d's 429 is the deliberate local rate-limiter burst (app-level, 20/min), not a Gemini quota event.",
}
results["finished_at_unix"] = time.time()
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"wrote {OUT}")
print(json.dumps({k: (v.get("stats") or v.get("error") if isinstance(v, dict) else v)
                  for k, v in results.items() if k.startswith(("a_", "c_", "d_"))}, indent=2, default=str))
