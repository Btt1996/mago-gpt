# MAGO GPT — Mission 4 Phase 5: Real-World Performance Measurements

All numbers below come from one executed run of `measure_perf.py` in this
directory; raw per-request data is in `raw_results.json`. No number is taken
from documentation.

## Method notes

- **Transport (sections a–d, f, g):** a real `uvicorn` subprocess
  (`/tmp/mago-venv/bin/python -m uvicorn app.main:app`, working dir
  `apps/api`) on spare localhost ports, measured over real HTTP with httpx.
  FastAPI TestClient was **not** used for latency, because it excludes real
  HTTP. TestClient is used only in section e, where in-process
  instrumentation is the point (see there).
- **Rate limiter vs. measurement (important):** the app limiter is per-IP
  20/min (AUD-007, partial). A 30-request run from one IP would be throttled
  at request 21, so the servers for sections a–c were started with
  `MAGO_RATE_LIMIT_PER_MIN=10000` so the limiter does not distort the latency
  measurement itself. Sections d (burst) and g used a **fresh server with the
  default 20/min**. Every section needing a clean limiter bucket got a fresh
  server process (buckets are in-memory, per-process), so the burst could not
  poison other sections.
- **Percentiles:** nearest-rank over the measured samples; n is stated for
  every figure.
- **Gemini configuration:** the Gemini server was spawned the same way
  `benchmark/evaluate.py`'s `build_provider` configures it — `GEMINI_API_KEY`
  obtained in-process from the registered `custom.google-ai-studio` connector
  via `dynamic_credentials` (surrogate only) and passed to the server
  subprocess through its environment only. It was never printed or written to
  a file. Total Gemini calls in this run: **15** (limit was ~25).
- **Environment caveat:** measurements were taken on the shared sandbox VM
  (1.5 shared CPUs); absolute demo latencies include that contention and
  should be read as this-environment figures, not server-hardware figures.

## a. Demo-provider latency — `POST /api/chat` (n=30)

| Metric | ms (n=30) |
|---|---|
| p50 | 413.21 |
| p95 | 689.44 |
| max | 799.99 |
| min | 203.46 |
| mean | 453.77 |

All 30 requests returned HTTP 200, provider = `demo`.

## b. Streaming — `POST /api/chat/stream` (demo)

Time-to-first-token (TTFT) and total time, n=30 streams:

| Metric | TTFT ms (n=30) | Total ms (n=30) |
|---|---|---|
| p50 | 407.79 | 1,403.37 |
| p95 | 965.84 | 2,067.75 |
| max | 1,017.97 | 2,096.37 |
| min | 109.10 | 583.16 |
| mean | 451.33 | 1,304.92 |

Note: the demo provider's stream yields the already-computed reply word by
word with a 10 ms sleep per token (`DemoProvider.stream`), so total stream
time is dominated by that artificial pacing, not by generation.

### Streaming reliability (separate run, n=30 streams)

| Outcome | Count (n=30) |
|---|---|
| Complete (`done` frame received, no error frame) | 30 |
| Truncated (stream ended, no `done`, no error frame) | 0 |
| Error (error frame or non-200 status) | 0 |

## c. Concurrency — 10 parallel demo chats

| Measurement | Result |
|---|---|
| Single-request baseline p50 | 115.83 ms (n=5) |
| Single-request baseline p95 / max | 120.34 ms (n=5) |
| Parallel successes | 10 / 10 (all HTTP 200) |
| Parallel per-request p50 | 2,186.45 ms (n=10) |
| Parallel per-request p95 / max | 2,531.02 ms (n=10) |
| Parallel wall time (all 10) | 2,641.04 ms |

Observed: no failures under 10-way concurrency, but per-request latency rose
~19× versus the single-request baseline in the same section — the 10 parallel
requests effectively serialised/queued on this single-process,
single-event-loop server on a shared-CPU sandbox. (The section-a sequential
p50, 413.21 ms at n=30, was itself higher than this section's baseline p50 of
115.83 ms at n=5, which shows run-to-run environment variance; the
within-section baseline-vs-parallel comparison above is the controlled one.)

## d. Rate-limiter live burst (fresh server, default 20/min)

| Item | Observed |
|---|---|
| Requests fired (rapid, sequential, one IP) | 21 (stopped at first 429) |
| First 429 at request number | **21** |
| 429 body | `{"detail":"rate limit exceeded — please retry shortly"}` |
| `Retry-After` header | **Present: `58`** (seconds) |
| Other header captured | `content-type: application/json` |

This confirms the configured limit exactly: 20 requests admitted, the 21st
rejected, with a `Retry-After` header set by the limiter code.

## e. Context-window behaviour (AUD-006 claim: 20-message window)

Method: instrumented in-process run — `app.main.provider` was replaced by a
recording provider and 14 turns were driven through the real FastAPI app via
TestClient (limiter raised in-process so the turns were not throttled). 14
turns store 28 messages (user+assistant per turn), so the window must engage.

| Observation | Value |
|---|---|
| Turns driven | 14 |
| Provider calls recorded | 14 |
| Messages sent on first call | 1 |
| Messages sent on last call | **20** |
| Stored history after all turns | 28 (stored history is kept whole) |
| Sent messages are the most recent 20? | **Yes** — contents matched the last 20 stored messages at call time exactly |
| First message in the window | an **assistant** message (`recorded reply` to `marker-message-3`) |
| Last message in the window | `marker-message-13` (the current user message) |
| Any `system`-role message in the sent list? | No |

Findings beyond the headline claim:

1. The 20-message window claim is **verified**: exactly the most recent 20
   messages are sent; storage is not truncated.
2. The window is a plain tail slice, **not turn-aligned**: it can begin with
   an assistant reply whose prompting user message has fallen out of the
   window (observed here — the window opened mid-exchange).
3. **System prompt is separate, and provider-dependent.** `app.main` adds no
   system prompt to the message list. For Gemini, a locally constructed
   `GeminiProvider._payload` (dummy key, no network call) on the same 20
   messages produced `contents` = 20 entries with the system prompt carried
   separately in `systemInstruction` and **not** present inside `contents`.
   The demo provider receives no system prompt at all.

## f. Gemini live sample (through the running server, provider=gemini)

Calls spaced ~7 s. Latency question: “What is the capital of Tunisia? Answer
briefly.” — all 10 returned HTTP 200.

| Metric | ms (n=10) |
|---|---|
| p50 | 1,551.96 |
| p95 | 3,410.21 |
| max | 3,410.21 |
| min | 1,206.01 |
| mean | 2,016.59 |

### Response consistency — one fact, 5 phrasings (n=5)

Fact extracted: capital of Tunisia = Tunis (match on `Tunis` / `تونس` /
`Tounes` in the reply).

| Phrasing | Reply (as returned) | Extracted = Tunis? |
|---|---|---|
| EN: “What is the capital of Tunisia?” | `Tunis (تونس)` | Yes |
| FR: “Quelle est la capitale de la Tunisie ?” | `La capitale de la Tunisie est Tunis (تونس).` | Yes |
| AR: “ما هي عاصمة تونس؟” | `عاصمة تونس هي مدينة تونس (تونس).` | Yes |
| Derja (Arabic script): “شنية عاصمة تونس؟” | `عاصمة تونس هي مدينة تونس (تونس).` | Yes |
| Arabizi: “Shnia 3asimet Tounes?” | `3asimet Tounes hia Tounes (Tunis).` | Yes |

**Agreement rate: 5/5 = 100% (n=5).** All 5 returned HTTP 200; per-phrasing
latencies are in `raw_results.json`.

## g. Error handling (fresh server, default limiter, demo provider)

| Case | Status | Body (truncated in raw JSON) |
|---|---|---|
| Malformed JSON body | 422 | `json_invalid` — “JSON decode error” |
| Empty message (`""`) | 422 | `string_too_short` — “String should have at least 1 character” |
| Unknown conversation id | **404** | `{"detail":"conversation not found"}` — matches the AUD-005 contract |
| Oversized message (8,001 chars) | 422 | `string_too_long` — “String should have at most 8000 characters” |
| At-limit message (8,000 chars), contrast case | 200 | Normal demo reply returned |

## Quota observations (from this run only — nothing taken from docs)

- **Gemini quota 429s encountered: 0.** All 15 Gemini calls (10 latency +
  5 consistency), spaced ~7 s apart, returned HTTP 200. No Gemini-side
  rate limiting was observed at this spacing and volume; no retry was needed.
- **App-level 429s:** exactly one deliberate event — the section-d burst,
  where the local per-IP limiter (20/min) rejected request 21 with
  `Retry-After: 58`. No other section saw a 429; the latency/streaming/
  concurrency sections ran with the limiter raised (see Method notes), and
  the Gemini and error-handling sections stayed under 20 requests per server
  process.
- No quota figures are stated here beyond what this run actually hit:
  15 live Gemini calls at ~7 s spacing produced zero quota errors. That is
  an observation about this run, not a statement of the provider's limits.

## Files

- `measure_perf.py` — the measurement script (re-runnable; rewrites
  `raw_results.json`).
- `raw_results.json` — all raw per-request measurements for every section.
