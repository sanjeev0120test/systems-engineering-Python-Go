# systems-engineering-Python-Go

**Local Python and Go practice lab for Java developers.**  
Python-first (Steps 1–31). Go last: basics (Steps 32–36), then production use cases (Steps 37–41). Everything runs on your machine — no cloud.

## Start in 60 seconds

```bash
./setup.sh && ./check.sh 0    # once — must print PASS
./run.sh 1                    # learn
./check.sh 1                  # verify before next step
```

Windows: `.\setup.ps1` → `.\check.ps1 0` → `.\run.ps1 1` → `.\check.ps1 1`

Go on Windows (Steps 32–41): install Go once (`winget install GoLang.Go`), then `.\run.ps1 32` and `.\check.ps1 32` — no WSL required.

**Every step is the same:** read `lesson.py` output → edit `exercise.py` → compare `solution.py` → `./check.sh N` must PASS.

## Setup verification — confirm 100% ready before Step 1

Run these after `setup.ps1` / `setup.sh`. Every command must succeed before you start learning.

| Check | Windows | WSL/Linux |
|-------|---------|-----------|
| Step 0 env | `.\check.ps1 0` → **PASS** | `./check.sh 0` → **PASS** |
| Full test suite | `.\check.ps1 all` → **ALL PYTHON + GO TESTS PASS** | `./check.sh all` |
| 5-pass audit | `.\scripts\verify_setup.ps1` | `./scripts/verify_setup.sh` |
| Maintainer cross-check | `python scripts\validate_all.py` | same |

**What “ready” means on your machine:**

| Component | Required | Verified by |
|-----------|----------|-------------|
| Python 3.11+ in `.venv` | All steps | `check.ps1 0` |
| `requirements.txt` deps | All steps | imports in Step 0 check |
| `PYTHONPATH` = repo root | All Python steps | set automatically in `run.ps1` / `check.ps1` |
| Go 1.22+ | Steps 32–41 | `check.ps1 32` … `check.ps1 41` |
| WSL2 Ubuntu | Optional — Step 10 Linux subprocess only | `wsl echo ok` (warn if missing) |
| Sample data under `sample_data/` | Steps 7+ | Step 0 + verify script |

**Run / compile a single file directly (when not using step helpers):**

```powershell
# Python — no compile; always use the venv Python + PYTHONPATH
cd C:\dev\systems-engineering-Python-Go
$env:PYTHONPATH = (Get-Location)
.\.venv\Scripts\python.exe python\01_python_basics\step_01_variables\lesson.py

# Go — run without compiling, or build a binary
cd go\01_go_basics
go run .                    # interpret-like run
go build -o logproc.exe .   # compile to single binary
.\logproc.exe               # run compiled output
```

## Expert: critical production concepts (do not skip)

These are the ideas senior platform engineers expect you to internalize — mapped to this lab.

### Observability trinity (Metrics + Logs + Traces)

Production systems need **three correlated signals**, not just “is the server up?”:

| Signal | What it answers | Lab step | Java equivalent |
|--------|-----------------|----------|-----------------|
| **Metrics** | How much / how fast / saturation? | Step 29 (`/metrics`) | Micrometer + Prometheus |
| **Logs** | What happened on this request? | Step 9 (`trace_id` JSON logs) | SLF4J + MDC |
| **Traces** | Where did latency accumulate? | Step 9 `trace_id` (correlation ID) | OpenTelemetry span ID |

**Rule:** Every tool from Step 9 onward logs with `trace_id`. Metrics without logs tell you *something broke*; logs without trace IDs tell you *what* but not *which user journey*.

### Timeouts, retries, and idempotency (the reliability triangle)

| Pattern | When | Lab | Production mistake if skipped |
|---------|------|-----|-------------------------------|
| **Timeout** | Every network/subprocess call | Steps 10–11 | Hung cron jobs, stuck thread pools |
| **Retry + backoff** | Transient failures only | Steps 11, 21 | Thundering herd on recovering service |
| **Idempotency** | Retries on writes | Step 19 SQLite dedup | Duplicate charges, duplicate pages |

**Expert rule:** Retry **reads** freely; retry **writes** only when idempotent (dedup key, idempotency token).

### 12-factor config (`LAB_*` env vars)

Steps 8 and 26 teach **config hierarchy**: YAML defaults → `LAB_*` env override → no code change per environment. Same pattern as Spring `application-prod.yml` + env vars. Never commit secrets; override at deploy time.

### Concurrency decision (the #1 Python trap for Java devs)

```
CPU-bound  → multiprocessing or Go (Steps 32–36)   # GIL blocks Python threads
I/O-bound  → ThreadPoolExecutor (Step 14) or asyncio (Step 15)
Many probes → asyncio (Step 15)                     # lower memory than 500 threads
Infra CLI   → Go single binary (Steps 32–36)        # no JVM, native parallelism
```

### Failure modes you must design for

| Failure | Lab pattern | Production example |
|---------|-------------|-------------------|
| Dependency down | Circuit breaker (Step 21) | Stop calling dead payment API |
| Noisy client | Rate limiter (Step 20) | Return 429 before OOM |
| Job crash mid-run | File queue + DLQ (Step 22) | Replay failed report jobs |
| Alert storm | SQLite dedup (Step 19) | One page per incident, not 500 |
| Config drift | Step 26 diff | Prod YAML ≠ git → compliance fail |

### SLI → SLO → error budget chain

Step 18 computes **SLIs** (error rate, p95 latency from logs). Step 19 fires alerts when SLIs breach **SLO** thresholds in `rules.yaml`. In production, when the **error budget** is exhausted, stop risky releases — reliability beats features.


## Critical concepts only (what this lab covers)

| Area | Steps | Production skill |
|------|-------|------------------|
| Python basics | 1–6 | types, functions, classes, errors (Java → Python) |
| Files & config | 7–9 | logs, YAML/JSON, structured logging with `trace_id` |
| Automation | 10 | subprocess with timeouts (replace brittle bash) |
| HTTP | 11–12 | health client + FastAPI server |
| Concurrency | 13–15 | when to use threads vs asyncio (GIL trap for Java devs) |
| Observability | 16–19 | health checks → metrics → log SLIs → alerts |
| Reliability | 20–22 | rate limit, circuit breaker, job queue |
| Platform sims | 23–31 | proxy, LB, scheduler, metrics, capstone pipeline |
| Go basics | 32–36 | syntax, goroutines, HTTP, workers, log parser |
| Go production | 37–41 | API gateway, retry + circuit breaker, job queue + DLQ, SLO burn rate + canary, consistent-hash LB |

You already know Java. Each `lesson.py` has Java comparisons in comments — this README is your full concept guide.

---

## Programming concepts deep dive (Java → Python → Go)

This section explains **what each concept is**, **how Java does it**, **how Python/Go do it in this repo**, **why teams choose it**, and **which production problem it solves**. References point to official documentation.

### Official documentation (authoritative sources)

| Language / library | Official docs | Used in this lab |
|--------------------|---------------|------------------|
| Python tutorial | [docs.python.org/3/tutorial/](https://docs.python.org/3/tutorial/) | Steps 1–6 |
| Python typing | [docs.python.org/3/library/typing.html](https://docs.python.org/3/library/typing.html) | Step 6 |
| Context managers (`with`) | [docs.python.org/3/reference/compound_stmts.html#the-with-statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement) | Step 7 |
| `json` module | [docs.python.org/3/library/json.html](https://docs.python.org/3/library/json.html) | Step 8 |
| `logging` module | [docs.python.org/3/library/logging.html](https://docs.python.org/3/library/logging.html) | Step 9 |
| `subprocess` | [docs.python.org/3/library/subprocess.html](https://docs.python.org/3/library/subprocess.html) | Step 10 |
| GIL (Global Interpreter Lock) | [docs.python.org/3/glossary.html#term-global-interpreter-lock](https://docs.python.org/3/glossary.html#term-global-interpreter-lock) | Steps 13–15 |
| `threading` | [docs.python.org/3/library/threading.html](https://docs.python.org/3/library/threading.html) | Step 14 |
| `asyncio` | [docs.python.org/3/library/asyncio.html](https://docs.python.org/3/library/asyncio.html) | Step 15 |
| `venv` | [docs.python.org/3/library/venv.html](https://docs.python.org/3/library/venv.html) | Step 0 |
| FastAPI | [fastapi.tiangolo.com](https://fastapi.tiangolo.com/) | Step 12 |
| Go tour & docs | [go.dev/doc/](https://go.dev/doc/) | Steps 32–36 |
| Effective Go | [go.dev/doc/effective_go](https://go.dev/doc/effective_go) | Steps 32–36 |
| Go concurrency rationale | [go.dev/doc/faq#Why_goroutines](https://go.dev/doc/faq#Why_goroutines) | Step 33 |
| `net/http` | [pkg.go.dev/net/http](https://pkg.go.dev/net/http) | Step 34 |

---

### 1. How Java, Python, and Go think differently

| Dimension | Java | Python (this lab) | Go (Steps 32–36) |
|-----------|------|-------------------|------------------|
| **Typing** | Static, enforced at compile time | Dynamic at runtime; [type hints](https://docs.python.org/3/library/typing.html) for humans/tools | Static, enforced at compile time |
| **Null safety** | `null`, `Optional<T>` | `None`, `T \| None` in hints | `nil`, pointer checks |
| **Errors** | Exceptions (`try/catch`) | Exceptions (`try/except`) — no checked exceptions | Values: `(result, error)` — [Effective Go: Errors](https://go.dev/doc/effective_go#errors) |
| **OOP** | Classes, interfaces, inheritance | Classes optional; [dataclasses](https://docs.python.org/3/library/dataclasses.html); duck typing | Structs + methods; no inheritance required |
| **Concurrency** | OS threads, `ExecutorService` | Threads (I/O), `asyncio` (I/O), GIL limits CPU in threads | Goroutines — lightweight, multiplexed on OS threads |
| **Packaging** | JAR + Maven/Gradle | `venv` + `pip` + [requirements.txt](requirements.txt) | `go.mod` + `go build` single binary |
| **Web APIs** | Spring Boot | FastAPI + uvicorn | `net/http` |

**Architect view:** Java optimizes for large enterprise codebases with compile-time safety. Python optimizes for **speed of automation** — readable scripts that become production tools. Go optimizes for **simple deployable binaries** and **native concurrency** in infrastructure (Kubernetes, Docker, Prometheus are written in Go).

**Why this lab order:** Python first because most platform glue (health scripts, log parsers, alert automation) is written in Python. Go last because you need it when Python's GIL or deployment model becomes the bottleneck.

---

### 2. Python core concepts (Steps 1–6)

#### 2.1 Variables, dynamic typing, and f-strings (Step 1)

**Concept:** In Python, a name binds to an object at runtime. Types are not fixed at declaration — unlike Java's `String hostname = ...`.

**Java:**
```java
String hostname = URI.create(url).getHost();
String alert = String.format("CRITICAL: %s status=%d", hostname, code);
```

**Python (this repo — `python/01_python_basics/step_01_variables/solution.py`):**
```python
hostname: str = urlparse(url).hostname  # hint only — not enforced at runtime
alert = f"CRITICAL: {hostname} status={code}"  # f-string — see Step 1 lesson
```

**Why f-strings:** [Python 3 f-strings](https://docs.python.org/3/reference/lexical_analysis.html#f-strings) are the standard for readable string formatting — faster and clearer than `%` or `.format()` for on-call alert messages.

**Use case:** Parse hostnames from URLs and log lines before routing alerts. Wrong hostname = wrong team paged.

**Production examples:** PagerDuty alert enrichment; extracting `host=` from log lines for auto-triage; building Slack messages with severity + hostname + region; normalizing URLs from runbook links before HTTP probes.

**Run:** `./run.sh 1` · **File:** `step_01_variables/lesson.py`

---

#### 2.2 Control flow and truthiness (Step 2)

**Concept:** Python uses **indentation** for blocks (no `{ }`). Empty containers, zero, `None`, and empty strings are **falsy** — unlike Java where only `null` and `false` are falsy in boolean context.

**Java:**
```java
if (statusCode >= 500) { severity = "CRITICAL"; }
if (hostname != null && !hostname.isEmpty()) { ... }
```

**Python (Step 2 — `step_02_control_flow/solution.py`):**
```python
if status_code >= 500:
    severity = "CRITICAL"
if hostname:  # falsy if None or ""
    ...
```

**Why it matters:** Platform scripts branch on HTTP status codes, disk thresholds, and config flags constantly. Python's truthiness reduces boilerplate but surprises Java devs — always know what is falsy ([Python docs: Boolean operations](https://docs.python.org/3/library/stdtypes.html#truth-value-testing)).

**Use case:** Classify HTTP status into WARNING vs CRITICAL for alert routing.

**Production examples:** Route 5xx to P1 page, 4xx to ticket only; skip processing when config list is empty; branch deploy script on `if disk_percent > 90`.

#### 2.3 Functions, defaults, and multiple returns (Step 3)

**Concept:** Python functions are first-class objects. Default arguments and `*args` replace many Java overload patterns. Functions often return tuples instead of wrapper objects.

**Java:** Method overloading or builder pattern for optional parameters.

**Python (Step 3 — `step_03_functions/solution.py`):**
```python
def build_probe_url(host: str, path: str = "/health", port: int = 8080) -> str:
    return f"http://{host}:{port}{path}"
```

**Why:** Health-check URLs share a pattern — defaults avoid repeating `8080` and `/health` across 50 services.

**Official ref:** [Defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)

**Production examples:** One `format_timestamp()` used by reports, alerts, and CSV exports; `build_probe_url()` shared by checker and load test scripts; validation helpers returning `(ok, error_msg)` tuples instead of throwing for batch jobs.

---

#### 2.4 Classes, dataclasses, and duck typing (Step 4)

**Concept:** Python classes exist but many production scripts use [`@dataclass`](https://docs.python.org/3/library/dataclasses.html) for plain data containers — equivalent to Java POJOs or Lombok `@Data`.

**Java:**
```java
@Data
public class Server {
    private String hostname;
    private String role;
    private boolean healthy;
}
```

**Python (Step 4 — `step_04_classes/solution.py`):**
```python
@dataclass
class Server:
    hostname: str
    role: str
    healthy: bool = True
```

**Duck typing:** Python does not require `implements HealthCheckable`. If an object has the methods you call, it works — like Java interfaces but without formal declaration. For large teams, use type hints + `Protocol` ([typing.Protocol](https://docs.python.org/3/library/typing.html#typing.Protocol)).

**Use case:** Model inventory of hosts/roles before running health checks across a fleet.

---

#### 2.5 Exceptions — EAFP vs LBYL (Step 5)

**Concept:** Python culture prefers **EAFP** (Easier to Ask Forgiveness than Permission) — `try/except` — over **LBYL** (Look Before You Leap) — checking preconditions first. There are **no checked exceptions** like Java.

**Java:**
```java
try {
    return a / b;
} catch (ArithmeticException e) {
    return Optional.empty();
}
```

**Python (Step 5 — `step_05_exceptions/solution.py`):**
```python
try:
    return a / b
except ZeroDivisionError:
    return None
```

**Why in production:** Subprocess calls, HTTP requests, and file reads fail often. Handle failures at the boundary, log with context, return structured errors — do not crash the whole automation job.

**Official ref:** [Errors and exceptions](https://docs.python.org/3/tutorial/errors.html)

---

#### 2.6 Type hints and TypedDict (Step 6)

**Concept:** [PEP 484 type hints](https://docs.python.org/3/library/typing.html) document intent without changing runtime behavior — unlike Java where types are enforced by the compiler.

**Python (Step 6 — `step_06_typing/solution.py`):**
```python
class HostMetric(TypedDict):
    host: str
    cpu_percent: float
    memory_percent: float
```

**Why:** Metrics JSON from agents needs predictable keys. Hints help IDEs and `mypy` catch typos — same reason you use types in Java, but optional at runtime.

**Use case:** Parse host metrics before deciding overload alerts (Step 17 builds on this).

---

### 3. Python for production systems (Steps 7–22)

#### 3.1 Context managers and file I/O (Step 7)

**Concept:** The [`with` statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement) guarantees files close even when exceptions occur — direct equivalent of Java try-with-resources.

**Java:**
```java
try (BufferedReader reader = Files.newBufferedReader(path)) {
    return reader.lines().toList();
}
```

**Python (Step 7 — `02_file_handling/solution.py`):**
```python
with path.open("r", encoding="utf-8") as handle:
    return handle.read().splitlines()
```

**Use case:** Read access logs line-by-line for parsing (Step 18). Always specify `encoding="utf-8"` — production logs are UTF-8.

**Why not bash `cat`:** Python adds filtering, error handling, and JSON output in one script.

---

#### 3.2 JSON, YAML, and configuration (Step 8)

**Concept:** Config files are the contract between services and operators. Python reads JSON ([json](https://docs.python.org/3/library/json.html)) and YAML (`yaml.safe_load` — never `yaml.load` without Loader).

**Java:** Jackson `ObjectMapper`, SnakeYAML with typed binding.

**Python (Step 8 + `python/common/config_loader.py`):**
```python
config = load_service_config(sample_data_path("configs", "service.yaml"))
# LAB_ENVIRONMENT=prod overrides YAML when set — 12-factor app pattern
```

**Why env override:** Same code runs in dev/staging/prod; only env vars change — no code change per environment.

**Use case:** Load service endpoints for health checks (Step 16), alert rules (Step 19), agent intervals (Step 17).

---

#### 3.3 Structured logging (Step 9)

**Concept:** The [`logging`](https://docs.python.org/3/library/logging.html) module is Python's standard — like SLF4J. Production systems emit **JSON log lines** so Elasticsearch/Loki/Datadog index fields without regex.

**Java:** SLF4J + Logback JSON encoder + MDC for trace IDs.

**Python (Step 9 + `python/common/logging_setup.py`):**
```python
logger = get_logger("health_checker", json_logs=True)
trace_id = new_trace_id()  # 16-char correlation ID
logger.info("probe completed", extra={"trace_id": trace_id, "service": "payment-api"})
```

**Why `trace_id`:** Links health check → log parse → alert → ticket during an incident. Without it, you cannot follow one request across microservices.

**Use case:** Every tool from Step 9 onward should log structured JSON, not `print()`.

---

#### 3.4 Subprocess automation (Step 10)

**Concept:** [`subprocess.run`](https://docs.python.org/3/library/subprocess.html) replaces shell scripts when you need branching, JSON output, or error handling. **Always set `timeout`** — hung processes are a top cause of stuck automation.

**Java:** `ProcessBuilder` with `waitFor(timeout, unit)`.

**Python (Step 10 — `05_subprocess_linux/solution.py`):**
```python
result = subprocess.run(
    command,
    capture_output=True,
    text=True,
    timeout=30,
    check=False,
)
# inspect result.returncode, result.stdout, result.stderr
```

**Use case:** Wrap `df`, `free`, `uptime` for host snapshots. Requires **Linux/WSL** — use WSL terminal for Step 10.

**Why not raw `os.system`:** No timeout, no structured capture, shell injection risk.

---

#### 3.5 HTTP client and server (Steps 11–12)

**HTTP client (Step 11):** [`requests`](https://requests.readthedocs.io/) is the standard sync HTTP library — like Java's RestTemplate/WebClient simplified.

**Python (`06_rest_api/client/solution.py`):**
```python
for attempt in range(1, retries + 1):
    response = session.get(url, timeout=timeout)
    if response.ok:
        return {"ok": True, "body": response.json(), ...}
    time.sleep(backoff * attempt)
```

**Why retry with backoff:** Transient network blips should not page on-call. Exponential backoff prevents hammering a recovering service.

**HTTP server (Step 12):** [FastAPI](https://fastapi.tiangolo.com/) — minimal ASGI framework. Like Spring `@RestController` with less boilerplate.

**Python (`06_rest_api/server/solution.py`):**
```python
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "practice-lab"}
```

**Use case:** Internal health endpoints polled by Step 11 client and Step 16 health checker. Step 12 server blocks the terminal — use Ctrl+C or a second terminal.

---

#### 3.6 Concurrency — GIL, threading, asyncio (Steps 13–15)

**The GIL:** CPython's [Global Interpreter Lock](https://docs.python.org/3/glossary.html#term-global-interpreter-lock) allows only one thread to execute Python bytecode at a time. **Java threads can run CPU work in parallel; Python threads cannot for CPU-bound tasks.**

| Workload type | Java | Python choice in this lab | Why |
|---------------|------|---------------------------|-----|
| CPU-bound (parse 10GB logs) | `parallelStream()` | `multiprocessing` or Go Step 36 | Bypass GIL |
| I/O-bound (HTTP probes) | `ExecutorService` | `ThreadPoolExecutor` (Step 14) | Threads wait on network, GIL released during I/O |
| Many concurrent I/O | WebClient reactive | `asyncio` (Step 15) | Single thread, many coroutines — lower memory |

**Step 14 (`08_threading/solution.py`):** `ThreadPoolExecutor` probes multiple hosts in parallel — simple, readable.

**Step 15 (`09_asyncio/solution.py`):** `asyncio.gather()` for many concurrent HTTP checks — scales better than threads at high fan-out.

**Architect rule for Java devs:** Do not assume "more threads = faster" in Python. Match concurrency model to I/O vs CPU.

---

#### 3.7 Observability pipeline (Steps 16–19)

This is the **production core** — four steps that mirror real on-call workflows:

```text
Step 16  health_checker     → synthetic probes (HTTP/TCP), JSON report
Step 17  monitoring_agent   → collect CPU/mem/disk metrics periodically
Step 18  log_parser          → SLIs: error_rate, latency_p95_ms from logs
Step 19  alerting_engine      → YAML rules + SQLite deduplication
```

**Step 16 — Health checks (`13_health_checker/solution.py`):**
- **Java analogy:** Spring Boot Actuator `/actuator/health`, Micrometer health indicators.
- **Python:** `requests.get` with retries, TCP socket probes, writes `sample_data/output/health_report.json`.
- **Why:** Know if dependencies are reachable before users complain.

**Step 17 — Monitoring agent (`10_monitoring_agent/solution.py`):**
- **Java analogy:** JMX polling, Datadog agent pattern.
- **Python:** `psutil` reads host metrics, writes JSON snapshots.
- **Why:** Golden signal **saturation** — CPU/memory/disk trends predict outages.

**Step 18 — Log parser (`11_log_parser/solution.py`):**
- **Java analogy:** Batch log analysis job, ELK ingest pipeline.
- **Python:** Parse nginx-style access logs, compute error rate and p95 latency.
- **Why:** Log-based SLIs measure **user-visible** failures (5xx rate), not just server ping.

**Step 19 — Alerting (`12_alerting_engine/solution.py`):**
- **Java analogy:** Alertmanager routing rules.
- **Python:** Load rules from `sample_data/alerts/rules.yaml`, evaluate against metrics, `INSERT OR IGNORE` in SQLite to dedupe.
- **Why:** Without deduplication, one incident generates hundreds of duplicate pages.

---

#### 3.8 Reliability patterns (Steps 20–22)

**Step 20 — Rate limiter (`16_rate_limiter/solution.py`):**
- **Concept:** Token bucket limits requests per second — protects APIs from overload.
- **Java:** Bucket4j, Spring Cloud Gateway filters.
- **Why:** One noisy client should not take down a shared service.

**Step 21 — Retry + circuit breaker (`23_retry_circuit_breaker/solution.py`):**
- **Concept:** Retry transient failures with backoff; open circuit after repeated failures to stop cascading outages.
- **Java:** Resilience4j `@Retry`, `@CircuitBreaker`.
- **Why:** Calling a failing dependency repeatedly makes recovery harder.

**Step 22 — Queue worker (`24_queue_worker/solution.py`):**
- **Concept:** Durable job queue with `pending/` → `processing/` → `completed/` and dead-letter queue (DLQ).
- **Java:** JMS consumer, SQS worker, `@Async` with persistence.
- **Why:** Background tasks (reindex, cleanup, report generation) must survive restarts and handle failures.

---

#### 3.9 Python production use cases — complete reference

Every Python concept in this lab, with **what it solves in production**, **how Java teams do the same thing**, and **where to find it in this repo**. This is the concept index Java developers should bookmark.

| # | Python concept | Step | Repo file(s) | Java equivalent | Production use cases (real-world) |
|---|----------------|------|--------------|-----------------|-----------------------------------|
| 1 | **Dynamic typing + f-strings** | 1 | `step_01_variables/solution.py` | `String`, `String.format` | PagerDuty/Opsgenie alert text; extracting host from URLs in runbooks; normalizing log fields before routing to team channels |
| 2 | **Control flow + truthiness** | 2 | `step_02_control_flow/solution.py` | `if/else`, null checks | Map HTTP 4xx→WARNING and 5xx→CRITICAL; skip empty config entries; gate deploy scripts on disk threshold |
| 3 | **Functions + default args** | 3 | `step_03_functions/solution.py` | Overloading, builders | Build probe URLs for 200 microservices; format timestamps for reports; reusable validators shared across scripts |
| 4 | **`@dataclass` + duck typing** | 4 | `step_04_classes/solution.py` | POJO, Lombok `@Data` | Host inventory objects; config DTOs; probe result records passed between checker and reporter |
| 5 | **`try/except` (EAFP)** | 5 | `step_05_exceptions/solution.py` | `try/catch` | Graceful handling when disk full, API timeout, or bad JSON — script logs error and exits 1 instead of traceback to cron email |
| 6 | **Type hints + TypedDict** | 6 | `step_06_typing/solution.py` | Generics, records | Contract for metrics JSON from agents; IDE autocomplete in large automation repos; run `mypy` locally the way Java uses compile checks |
| 7 | **Context managers (`with`)** | 7 | `02_file_handling/solution.py` | try-with-resources | Stream large log files without leaking handles; write reports safely; read secrets from files on shared jump hosts |
| 8 | **JSON + YAML config** | 8 | `03_json_yaml/solution.py`, `common/config_loader.py` | Jackson, SnakeYAML, `@ConfigurationProperties` | Service manifests; alert rule files; feature flags; **`LAB_*` env override** = same pattern as Spring `application-prod.yml` |
| 9 | **`logging` + JSON + trace_id** | 9 | `04_logging/lesson.py`, `common/logging_setup.py` | SLF4J, Logback, MDC | Ship logs to ELK/Loki/Datadog; correlate health check → alert → ticket; replace `System.out.println` in ops scripts |
| 10 | **`subprocess.run` + timeout** | 10 | `05_subprocess_linux/solution.py` | `ProcessBuilder` | Disk cleanup checks (`df`); certificate expiry (`openssl`); package audits; **always timeout** — hung cron jobs block entire host automation |
| 11 | **HTTP client + retry** | 11 | `06_rest_api/client/solution.py` | RestTemplate, WebClient | Synthetic monitoring; webhook delivery; polling `/health` before deploy; polling external SaaS status APIs |
| 12 | **FastAPI + uvicorn** | 12 | `06_rest_api/server/solution.py` | Spring Boot Actuator | Internal health APIs; webhook receivers; small admin endpoints; sidecar-style services without full Spring stack |
| 13 | **GIL awareness** | 13 | `07_concurrency/solution.py` | Thread pool sizing | Choose threading vs asyncio vs multiprocessing before building fleet-wide checker — wrong choice = slow or broken at scale |
| 14 | **`ThreadPoolExecutor`** | 14 | `08_threading/solution.py` | `ExecutorService` | Parallel health checks across 20–50 hosts; concurrent file uploads; batch API calls where asyncio is overkill |
| 15 | **`asyncio` + async I/O** | 15 | `09_asyncio/solution.py` | CompletableFuture, reactive | 500+ endpoint probes from one process; async HTTP fan-out; high concurrency with lower memory than 500 threads |
| 16 | **Synthetic health checks** | 16 | `13_health_checker/solution.py` | Micrometer health, k8s probes | Pre-release smoke tests; dependency maps (DB, cache, payment gateway); TCP port checks; JSON reports for dashboards |
| 17 | **Monitoring agent** | 17 | `10_monitoring_agent/solution.py` | Datadog agent, Telegraf | Periodic CPU/mem/disk snapshots; capacity planning; saturation alerts before OOM; `LAB_CHECK_INTERVAL_SECONDS` for tuning |
| 18 | **Log parsing + SLIs** | 18 | `11_log_parser/solution.py` | Logstash, batch analytics | Error rate SLI from nginx logs; p95 latency SLI; SLO dashboards; post-incident "how bad was it?" analysis |
| 19 | **Alert rules + SQLite dedup** | 19 | `12_alerting_engine/solution.py` | Alertmanager, PagerDuty rules | Fire on SLO burn; dedupe with `INSERT OR IGNORE` so one outage = one page; rules in YAML like Alertmanager config |
| 20 | **Token bucket rate limit** | 20 | `16_rate_limiter/solution.py` | Bucket4j, API gateway | Protect internal APIs from runaway scripts; fair-share throttling; prevent cascade when one client retries aggressively |
| 21 | **Retry + circuit breaker** | 21 | `23_retry_circuit_breaker/solution.py` | Resilience4j | Call flaky payment API with backoff; stop calling dead dependency (open circuit); auto-recover (half-open) like Hystrix pattern |
| 22 | **File queue + DLQ worker** | 22 | `24_queue_worker/solution.py` | SQS, JMS, `@Async` | Nightly report jobs; config sync tasks; reindex jobs; failed jobs → DLQ for manual replay |
| 23 | **Reverse proxy simulation** | 23 | `14_reverse_proxy_sim/solution.py` | Nginx, Envoy | Forward requests; strip hop-by-hop headers; understand how ingress/gateway works before debugging 502 chains |
| 24 | **Load balancer simulation** | 24 | `15_load_balancer_sim/solution.py` | HAProxy, k8s Service | Round-robin across backends; see why sticky sessions and health checks matter |
| 25 | **Scheduler / cron jobs** | 25 | `17_scheduler_cron/solution.py` | Quartz, `@Scheduled`, cron | Run health checks every 5 min; rotate logs; trigger reports; `apscheduler` = Python cron without crontab syntax wars |
| 26 | **Config drift detection** | 26 | `18_config_management/solution.py` | GitOps diff, Ansible drift | Detect when prod YAML diverges from git; audit who changed alert thresholds; compliance snapshots |
| 27 | **Scheduler simulation (K8s-style)** | 27 | `19_kubernetes_sim/solution.py` | Kubernetes scheduler | Place pods on nodes by CPU/memory — understand scheduling before debugging Pending pods |
| 28 | **Incident timeline (SQLite)** | 28 | `20_incident_simulator/solution.py` | PagerDuty timeline, Jira | Postmortem timeline; who did what when; audit trail for severity changes during outage |
| 29 | **Prometheus `/metrics`** | 29 | `21_metrics_exporter/solution.py` | Micrometer, Prometheus client | Expose counters/gauges for scraping; golden signals; Grafana dashboards; `lab_*` metric prefix in this repo |
| 30 | **Leader election basics** | 30 | `22_distributed_system_basics/solution.py` | ZooKeeper, etcd leases | Only one agent runs cron job in cluster; avoid duplicate work; foundation for understanding distributed locks |
| 31 | **Deploy pipeline capstone** | 31 | `25_mini_platform_engineering/solution.py` | Jenkins, GitHub Actions | lint → test → deploy simulation; gate release on checks passing; same shape as real CI/CD pipelines |

##### Step 0 — Virtual environment (foundation, not a numbered lesson file)

| Concept | Java equivalent | Production use case | In this repo |
|---------|-----------------|---------------------|--------------|
| **`venv`** | Per-project classpath / isolated Maven deps | Reproducible deps on laptops, CI, and jump boxes — no "works on my machine" | `./setup.sh` creates `.venv`; `requirements.txt` pins deps |
| **`PYTHONPATH`** | `-cp` classpath | Import `python.common.*` from any step when running via `./run.sh` | Set in `run.sh`, `check.sh`, `run.ps1` |
| **`if __name__ == "__main__"`** | `public static void main` | Script runs when executed directly, not when imported as module | Every `lesson.py` and `solution.py` |

Official ref: [venv — Creation of virtual environments](https://docs.python.org/3/library/venv.html)

---

##### Production scenario walkthroughs (how concepts chain together)

**Scenario A — Service outage detected and resolved**

1. **Step 16** health checker finds payment-api `/health` returning 503 → writes `health_report.json`
2. **Step 9** logging emits JSON with `trace_id=abc123` on each probe
3. **Step 18** log parser computes `error_rate=0.12` from access logs (SLI)
4. **Step 19** alerting engine reads `rules.yaml`, fires alert, SQLite dedupes duplicate pages
5. **Step 28** incident simulator records timeline events for postmortem

**Scenario B — Noisy client overwhelming internal API**

1. **Step 20** rate limiter returns HTTP 429 after token bucket exhausted
2. **Step 21** circuit breaker opens on downstream DB failures after retry budget spent
3. **Step 9** structured logs show which client IP hit limit (searchable field)

**Scenario C — Fleet-wide health check before deploy**

1. **Step 3** `build_probe_url()` generates URLs for 80 services
2. **Step 14** `ThreadPoolExecutor` probes all hosts in parallel (I/O-bound)
3. **Step 31** capstone pipeline blocks deploy if lint/test/health gate fails

**Scenario D — Nightly batch job**

1. **Step 22** enqueue report job to `pending/`
2. Worker moves to `processing/`, runs handler
3. On failure after max attempts → `dlq/` for manual replay (same pattern as AWS SQS DLQ)

---

##### Python concepts Steps 23–31 — additional production detail

| Step | Production teams use this when… | Example | Repo function |
|------|--------------------------------|---------|---------------|
| 23 | Debugging 502/504 through a gateway | Ingress forwards to app but strips `Connection` header wrong | `proxy_health_summary()` in `14_reverse_proxy_sim/solution.py` |
| 24 | One backend is slow, others healthy | Round-robin must skip unhealthy backends (this lab teaches basic RR first) | `RoundRobinBalancer` in `15_load_balancer_sim/solution.py` |
| 25 | Cron on one server is not enough | Schedule metrics collection, cert checks, cache warming | `CronJobRunner` in `17_scheduler_cron/solution.py` |
| 26 | Someone edited prod config by hand | Compare live YAML to git snapshot; alert on drift | config drift functions in `18_config_management/solution.py` |
| 27 | Pod stuck Pending | Scheduler picks node with enough CPU/memory | `PodScheduler` in `19_kubernetes_sim/solution.py` |
| 28 | Postmortem needs exact timeline | Record "detected", "mitigated", "resolved" with actor | `IncidentStore` in `20_incident_simulator/solution.py` |
| 29 | Grafana needs scrape target | Expose `/metrics` in Prometheus text format | `metrics_payload()` in `21_metrics_exporter/solution.py` |
| 30 | Two cron agents run same job | Leader election — only leader executes | `LeaderElectionCluster` in `22_distributed_system_basics/solution.py` |
| 31 | Release needs automated gates | lint → test → deploy with pass/fail report | `run_pipeline()` in `25_mini_platform_engineering/solution.py` |

---

### 4. Go core concepts (Steps 32–36)

Go is included because infrastructure tooling (Kubernetes, Docker, Terraform providers, Prometheus) is largely Go. You need reading proficiency, not mastery.

#### 4.1 Structs, methods, and explicit errors (Step 32)

**File:** `go/01_go_basics/main.go`

**Java:** Class with fields + methods; exceptions for errors.

**Go:**
```go
type User struct {
    Name string
    Role string
}

func Divide(a, b float64) (float64, error) {
    if b == 0 {
        return 0, fmt.Errorf("divide by zero")
    }
    return a / b, nil
}
```

**Why `(value, error)`:** Go has no exceptions. Callers must handle errors explicitly — forces visibility of failure paths. See [Effective Go: Errors](https://go.dev/doc/effective_go#errors).

**Use case:** CLI tools that must exit with non-zero code on failure.

---

#### 4.2 Goroutines and sync primitives (Step 33)

**File:** `go/02_concurrency/main.go`

**Java:** `new Thread()`, `ExecutorService`, `synchronized`.

**Go:** Goroutines are lightweight — start thousands cheaply. [Why goroutines?](https://go.dev/doc/faq#Why_goroutines)

```go
// SumConcurrent — goroutines + sync.Mutex (like synchronized block)
// SquareAll — goroutines + channels for ordered results
```

**Why Go for concurrency:** No GIL. CPU + I/O parallelism in one process. Python Steps 14–15 teach I/O concurrency; Go Step 33 shows native parallel execution.

---

#### 4.3 HTTP server with net/http (Step 34)

**File:** `go/03_http_server/main.go` · **Docs:** [net/http](https://pkg.go.dev/net/http)

**Java:** Embedded Tomcat / Spring Boot.

**Go:**
```go
mux.HandleFunc("/health", HealthHandler)
http.ListenAndServe(":8081", mux)
```

**Why:** Single static binary, no JVM, minimal memory — ideal for sidecar health servers and small internal APIs. Same `/health` contract as Python Step 12.

---

#### 4.4 Worker pool and log processing (Steps 35–36)

**Step 35 (`go/04_worker_pool/main.go`):** Buffered channels + fixed worker count — like Java `ThreadPoolExecutor` with a bounded queue.

**Step 36 (`go/05_log_processor/main.go`):** Concurrent log parsing with worker pool — same problem as Python Step 18 but Go handles CPU parallelism natively.

**Python vs Go for log parsing:**
- **Python Step 18:** Simple, readable, fine for MB-scale logs; GIL limits CPU parallelism.
- **Go Step 36:** Better when parsing GB-scale logs with many cores.

---

#### 4.5 Production Go use cases (Steps 37–41)

Each module is standard-library only, runs a self-contained demo (`./run.sh N` starts local servers on random ports and exits), and ships a test suite (`./check.sh N`) with injectable clocks so time-based logic is tested deterministically.

| Step | What you build | Production failure it prevents | Key techniques |
|------|----------------|-------------------------------|----------------|
| 37 | **API gateway** (`go/06_api_gateway`) | One tenant's retry loop starves everyone; a nil-map bug kills connections; a slow upstream ties up every goroutine; a 2 GB POST exhausts memory | Per-tenant token bucket → `429` + `Retry-After`; API keys stored as SHA-256 hashes and unknown keys → `401`, so rotating fake keys cannot mint fresh buckets; anonymous callers limited by IP (never by spoofable `X-Forwarded-For`); `/healthz` exempt from limits; `X-Request-ID` propagation; panic → JSON `500`; `http.TimeoutHandler`; `MaxBytesReader` → `413`; `DisallowUnknownFields`; Slowloris-safe `http.Server` timeouts; graceful `Shutdown`; idle-bucket eviction. `go run . serve` runs it long-lived on `:8090`. |
| 38 | **Resilient HTTP client** (`go/07_resilient_client`) | Retry storms that hammer a recovering service; cascading failure when a dependency is down; retrying a `404` forever | Exponential backoff with **full jitter**; honors server `Retry-After` (seconds or HTTP-date, capped at `MaxDelay`); per-attempt timeout; `Permanent()` error classification (4xx never retried, never trips the breaker); circuit breaker closed → open → half-open with limited concurrent probes and generation counters so stale results can't corrupt state. |
| 39 | **Background job queue** (`go/08_job_queue`) | Double-charging a customer on redelivery; deploys dropping in-flight jobs; one panicking job killing the worker pool | Idempotency keys with a TTL and amortized sweep (bounded memory in long-running workers); non-blocking `Enqueue` with `ErrQueueFull` backpressure; retries with backoff; dead-letter queue with last error; per-job `context` timeouts; panic recovery; `Shutdown(ctx)` drains, and on deadline moves unfinished work to the DLQ — nothing is silently lost. |
| 40 | **SLO burn rate + canary judge** (`go/09_canary_analysis`) | Paging on noise; alerts that keep firing after recovery; promoting a release that regressed p99 for 2% of users | Google SRE Workbook multi-window burn rates (14.4× over 1h/5m, 6× over 6h/30m, 1× over 3d/6h); error-budget remaining; canary vs concurrent baseline; nearest-rank p99; **two-proportion z-test** so a 3-error blip yields `HOLD` instead of a false `ROLLBACK`. |
| 41 | **Consistent-hash load balancer** (`go/10_consistent_hash_lb`) | Cache stampede when one node dies and `hash % N` reshuffles every user; flapping from a single dropped probe | Hash ring with 160 virtual nodes; adding a node moves ~1/N keys (tested); unhealthy nodes skipped without moving healthy users; `GetN` replica placement (Dynamo/Cassandra style); active health checks with rise/fall hysteresis; `httputil.ReverseProxy` with `X-Backend`, `502` on dial failure, `503` when all down. |

**How they compose in a real platform:** a request enters the **gateway** (37), is routed by the **ring** (41) to a backend, which calls dependencies through the **resilient client** (38) and offloads slow work to the **job queue** (39). The **canary judge** (40) decides whether the new version of any of these ships.

---

### 5. Architecture decision guide

| Problem | Recommended in this lab | Step |
|---------|-------------------------|------|
| Parse hostnames from alerts | Python f-strings + urlparse | 1 |
| Read config files | Python YAML + env override | 8 |
| Automate Linux commands | Python subprocess + timeout | 10 |
| Poll health endpoints | Python requests + retry | 11, 16 |
| Expose internal API | Python FastAPI | 12 |
| Parallel I/O (few hosts) | Python ThreadPoolExecutor | 14 |
| Parallel I/O (many hosts) | Python asyncio | 15 |
| Metrics + logs + alerts | Python observability chain | 16–19 |
| Protect API from overload | Python token bucket | 20 |
| Background jobs with DLQ | Python file queue | 22 |
| Single-binary CLI agent | Go | 32–36 |
| CPU-heavy concurrent parse | Go worker pool | 36 |

**Golden rule:** Start with Python for automation and glue. Reach for Go when you need a **single binary**, **CPU parallelism**, or **millions of goroutines**.

---

## Table of contents

1. [Programming concepts deep dive (Java → Python → Go)](#programming-concepts-deep-dive-java--python--go) ← **start here for concept learning**
2. [Python production use cases — complete reference (§3.9)](#39-python-production-use-cases--complete-reference)
2. [Quick start](#quick-start)
3. [How every step works](#how-every-step-works)
4. [Repository layout](#repository-layout)
5. [Shared code (`python/common/`)](#shared-code-pythoncommon)
6. [Prerequisites and setup (Step 0)](#prerequisites-and-setup-step-0)
7. [Commands reference](#commands-reference)
8. [Full step index (0–41)](#full-step-index-041)
9. [Step-by-step concepts (Java → Python → files)](#step-by-step-concepts-java--python--files)
10. [What each block teaches](#what-each-block-teaches)
11. [Java to Python cheat sheet](#java-to-python-cheat-sheet)
12. [Concurrency: threads vs asyncio vs Go](#concurrency-threads-vs-asyncio-vs-go)
13. [SLI, SLO, and error budgets](#sli-slo-and-error-budgets)
14. [Go steps (Java → Go → files)](#go-steps-java--go--files)
15. [Java → Python → Go comparison](#java--python--go-comparison)
16. [Real-world use cases](#real-world-use-cases)
17. [Repository conventions](#repository-conventions)
18. [Troubleshooting](#troubleshooting)
19. [Keep practicing](#keep-practicing)

---

## Quick start

### WSL Ubuntu (recommended — full path including Go)

```bash
cd /mnt/c/dev/systems-engineering-Python-Go
chmod +x setup.sh run.sh check.sh
./setup.sh
./check.sh 0          # must print PASS
./run.sh 1
./check.sh 1
```

Follow [Full step index](#full-step-index-041) in order. Do not skip steps.

### Windows PowerShell (Python Steps 1–31 + Go Steps 32–41)

```powershell
cd C:\dev\systems-engineering-Python-Go
.\setup.ps1
.\check.ps1 0         # must print PASS
.\scripts\verify_setup.ps1   # 5-pass audit — all OK before Step 1
.\run.ps1 1
.\check.ps1 1
.\run.ps1 32          # Go — requires Go 1.22+ (winget install GoLang.Go)
.\check.ps1 all       # full Python + Go suite
```

For Linux subprocess modules (Step 10) if tests fail on Windows, install WSL and use `./setup.sh` / `./run.sh 10`.

---

## How every step works

Every Python step folder contains the same four files:

```text
lesson.py      # run first — commented walkthrough with Java notes
exercise.py    # your TODOs — edit and practice
solution.py    # reference answer (tests import this)
test_lesson.py # automated checks
```

**Workflow for each step N:**

1. Run `./run.sh N` (or `.\run.ps1 N`) — read the lesson output
2. Edit `exercise.py` → `./run.sh N exercise`
3. Compare with `solution.py`
4. Run `./check.sh N` (or `.\check.ps1 N`) — must show **PASS** before Step N+1

> **Important:** Step number ≠ folder name. Step 16 lives in `python/13_health_checker/` because folders group topics; steps follow learning order. See the [step index table](#full-step-index-041).

---

## Repository layout

```text
systems-engineering-Python-Go/
├── README.md                 # full guide (this file)
├── setup.sh / setup.ps1      # Step 0 — create .venv, install deps
├── run.sh / run.ps1          # run any step lesson/exercise/solution
├── check.sh / check.ps1      # verify step (pytest + PASS/FAIL)
├── requirements.txt          # Python dependencies
├── python/
│   ├── common/               # shared helpers (logging, config, paths)
│   ├── step_loader.py        # test helper — loads solution.py safely
│   ├── 01_python_basics/     # Steps 1–6 (micro-folders step_01_…)
│   ├── 02_file_handling/     # Step 7
│   ├── …                     # one folder per topic (see step index)
│   └── 25_mini_platform_engineering/  # Step 31 capstone
├── go/
│   ├── 01_go_basics/         # Step 32
│   ├── 05_log_processor/     # Step 36
│   ├── 06_api_gateway/       # Step 37 — production use cases start here
│   └── 10_consistent_hash_lb/  # Step 41
└── sample_data/              # logs, configs, metrics, alert rules (local inputs)
    └── output/               # runtime files (gitignored)
```

Every Python step folder has the **same four files**: `lesson.py`, `exercise.py`, `solution.py`, `test_lesson.py`.

---

## Shared code (`python/common/`)

Read these once — every later step imports them.

| File | What it does | Java equivalent | Used from |
|------|--------------|-----------------|-----------|
| `paths.py` | `sample_data_path()`, `output_path()` — stable file paths | `Paths.get("sample_data/...")` + project root discovery | Steps 7+ |
| `logging_setup.py` | `get_logger()`, `JsonFormatter`, `new_trace_id()` | SLF4J + Logback JSON + MDC trace ID | Step 9+ |
| `config_loader.py` | `load_yaml()`, `load_service_config()` with `LAB_*` env override | `@ConfigurationProperties` + env vars | Steps 8, 16, 17, 26 |

Example (paths — like a small utility class):

```python
from python.common.paths import sample_data_path, output_path

log_file = sample_data_path("logs", "access.log")   # input — in git
report = output_path("health_report.json")           # output — gitignored
```

Example (logging — like SLF4J with structured fields):

```python
from python.common.logging_setup import get_logger, new_trace_id

logger = get_logger("health_checker", json_logs=True)
trace_id = new_trace_id()
logger.info("probe ok", extra={"trace_id": trace_id, "service": "payment-api"})
```

Example (config — like Spring externalized config):

```python
from python.common.config_loader import load_service_config
from python.common.paths import sample_data_path

config = load_service_config(sample_data_path("configs", "service.yaml"))
# LAB_ENVIRONMENT=prod overrides YAML value when set
```

---

## Prerequisites and setup (Step 0)

| Tool | Required for | Install |
|------|--------------|---------|
| Python 3.11+ | All steps | [python.org](https://www.python.org/downloads/) or `sudo apt install python3 python3-venv python3-pip` |
| Go 1.22+ | Steps 32–41 | Windows: `winget install GoLang.Go` · WSL/Linux: [go.dev/dl](https://go.dev/dl/) |
| WSL2 Ubuntu | Optional — Step 10 Linux subprocess if native tests fail | `wsl --install` then Ubuntu |

**Step 0 — one-time setup:**

```bash
./setup.sh
./check.sh 0
```

**Expected output:** `PASS: Step 0 complete`

Dependencies install automatically from `requirements.txt` into a local `.venv`:

```text
pytest, fastapi, uvicorn, requests, httpx, pyyaml,
prometheus-client, apscheduler, psutil, black, ruff, mypy
```

Environment variables use the **`LAB_` prefix** (e.g. `LAB_ENVIRONMENT=prod`, `LAB_CHECK_INTERVAL_SECONDS=30`).

---

## Commands reference

| Command | Action |
|---------|--------|
| `./setup.sh` or `.\setup.ps1` | Create `.venv`, install deps (once) |
| `.\scripts\verify_setup.ps1` or `./scripts/verify_setup.sh` | 5-pass full environment audit |
| `./run.sh N` or `.\run.ps1 N` | Run step N lesson (Python 1–31, Go 32–41) |
| `./run.sh N exercise` | Run your practice file |
| `./run.sh N solution` | Run reference solution |
| `./run.sh 12 server` | Run FastAPI server (Step 12) |
| `./check.sh N` or `.\check.ps1 N` | Verify step N (Python + Go on Windows) |
| `./check.sh all` or `.\check.ps1 all` | Full Python + Go test suite |
| `python scripts/validate_all.py` | Maintainer structure + pytest cross-check |

---

## Full step index (0–41)

| Step | Topic | Folder path | Run | Check |
|------|-------|-------------|-----|-------|
| 0 | Setup | repo root | `./setup.sh` | `./check.sh 0` |
| 1 | Variables & f-strings | `python/01_python_basics/step_01_variables/` | `./run.sh 1` | `./check.sh 1` |
| 2 | Control flow | `python/01_python_basics/step_02_control_flow/` | `./run.sh 2` | `./check.sh 2` |
| 3 | Functions | `python/01_python_basics/step_03_functions/` | `./run.sh 3` | `./check.sh 3` |
| 4 | Classes & dataclasses | `python/01_python_basics/step_04_classes/` | `./run.sh 4` | `./check.sh 4` |
| 5 | Exceptions | `python/01_python_basics/step_05_exceptions/` | `./run.sh 5` | `./check.sh 5` |
| 6 | Typing | `python/01_python_basics/step_06_typing/` | `./run.sh 6` | `./check.sh 6` |
| 7 | File handling | `python/02_file_handling/` | `./run.sh 7` | `./check.sh 7` |
| 8 | JSON & YAML | `python/03_json_yaml/` | `./run.sh 8` | `./check.sh 8` |
| 9 | Structured logging | `python/04_logging/` | `./run.sh 9` | `./check.sh 9` |
| 10 | Subprocess / Linux | `python/05_subprocess_linux/` | `./run.sh 10` | `./check.sh 10` |
| 11 | REST client | `python/06_rest_api/client/` | `./run.sh 11` | `./check.sh 11` |
| 12 | FastAPI server | `python/06_rest_api/server/` | `./run.sh 12` | `./check.sh 12` |
| 13 | Concurrency overview | `python/07_concurrency/` | `./run.sh 13` | `./check.sh 13` |
| 14 | Threading | `python/08_threading/` | `./run.sh 14` | `./check.sh 14` |
| 15 | Asyncio | `python/09_asyncio/` | `./run.sh 15` | `./check.sh 15` |
| 16 | Health checker | `python/13_health_checker/` | `./run.sh 16` | `./check.sh 16` |
| 17 | Monitoring agent | `python/10_monitoring_agent/` | `./run.sh 17` | `./check.sh 17` |
| 18 | Log parser | `python/11_log_parser/` | `./run.sh 18` | `./check.sh 18` |
| 19 | Alerting engine | `python/12_alerting_engine/` | `./run.sh 19` | `./check.sh 19` |
| 20 | Rate limiter | `python/16_rate_limiter/` | `./run.sh 20` | `./check.sh 20` |
| 21 | Retry & circuit breaker | `python/23_retry_circuit_breaker/` | `./run.sh 21` | `./check.sh 21` |
| 22 | Queue worker | `python/24_queue_worker/` | `./run.sh 22` | `./check.sh 22` |
| 23 | Reverse proxy sim | `python/14_reverse_proxy_sim/` | `./run.sh 23` | `./check.sh 23` |
| 24 | Load balancer sim | `python/15_load_balancer_sim/` | `./run.sh 24` | `./check.sh 24` |
| 25 | Scheduler / cron | `python/17_scheduler_cron/` | `./run.sh 25` | `./check.sh 25` |
| 26 | Config drift detector | `python/18_config_management/` | `./run.sh 26` | `./check.sh 26` |
| 27 | Kubernetes scheduler sim | `python/19_kubernetes_sim/` | `./run.sh 27` | `./check.sh 27` |
| 28 | Incident simulator | `python/20_incident_simulator/` | `./run.sh 28` | `./check.sh 28` |
| 29 | Prometheus metrics | `python/21_metrics_exporter/` | `./run.sh 29` | `./check.sh 29` |
| 30 | Distributed systems | `python/22_distributed_system_basics/` | `./run.sh 30` | `./check.sh 30` |
| 31 | Platform capstone | `python/25_mini_platform_engineering/` | `./run.sh 31` | `./check.sh 31` |
| 32 | Go basics | `go/01_go_basics/` | `./run.sh 32` | `./check.sh 32` |
| 33 | Go concurrency | `go/02_concurrency/` | `./run.sh 33` | `./check.sh 33` |
| 34 | Go HTTP server | `go/03_http_server/` | `./run.sh 34` | `./check.sh 34` |
| 35 | Go worker pool | `go/04_worker_pool/` | `./run.sh 35` | `./check.sh 35` |
| 36 | Go log processor | `go/05_log_processor/` | `./run.sh 36` | `./check.sh 36` |
| 37 | Go API gateway (rate limit, timeouts, recovery) | `go/06_api_gateway/` | `./run.sh 37` | `./check.sh 37` |
| 38 | Go resilient client (retry + circuit breaker) | `go/07_resilient_client/` | `./run.sh 38` | `./check.sh 38` |
| 39 | Go job queue (idempotency, DLQ, drain) | `go/08_job_queue/` | `./run.sh 39` | `./check.sh 39` |
| 40 | Go SLO burn rate + canary judge | `go/09_canary_analysis/` | `./run.sh 40` | `./check.sh 40` |
| 41 | Go consistent-hash load balancer | `go/10_consistent_hash_lb/` | `./run.sh 41` | `./check.sh 41` |

**Final verification:** `./check.sh all` (WSL, with Go installed for Steps 32–41)

---

## Step-by-step concepts (Java → Python → files)

How each step maps from Java thinking to Python code **in this repo**. Open `lesson.py` first, then `solution.py`.

### Steps 1–6 — Python foundations

| Step | Concept | Java way | Python in this repo | Key files |
|------|---------|----------|---------------------|-----------|
| 1 | Variables, f-strings, parsing | `String.format`, `URI.getHost()` | `hostname: str`, f-strings, `urlparse()` | `step_01_variables/solution.py` — `parse_hostname_from_url()` |
| 2 | if/for/while, truthiness | `if (x != null)` | `if x:` (empty string/list is falsy) | `step_02_control_flow/solution.py` — `classify_status_code()` |
| 3 | Functions, defaults | method overloads (not in Java cleanly) | default args, `*args`, return tuples | `step_03_functions/solution.py` — `build_probe_url()` |
| 4 | Classes, dataclasses | POJO / Lombok `@Data` | `@dataclass` — auto `__init__`, `__repr__` | `step_04_classes/solution.py` — `Server`, `build_inventory()` |
| 5 | Exceptions | `try/catch`, checked exceptions | `try/except`, no checked exceptions | `step_05_exceptions/solution.py` — `safe_divide()` |
| 6 | Type hints | compile-time types | `list[str]`, `dict[str, Any]`, `TypedDict` | `step_06_typing/solution.py` — `HostMetric` typed dict |

**Java → Python mindset:** Java enforces types at compile time. Python uses hints for readability; runtime stays flexible. Prefer explicit return types on public functions — same discipline as Java interfaces.

### Steps 7–9 — Files, config, logging

| Step | Concept | Java way | Python in this repo | Key files |
|------|---------|----------|---------------------|-----------|
| 7 | File I/O | try-with-resources `BufferedReader` | `with open(path) as f:` | `02_file_handling/solution.py` — `read_log_lines()` |
| 8 | JSON & YAML | Jackson / SnakeYAML | `json.load`, `yaml.safe_load` | `03_json_yaml/solution.py` — `load_service_config()` |
| 9 | Structured logging | SLF4J + JSON appender | `logging` + `JsonFormatter` + `trace_id` | `04_logging/lesson.py`, `common/logging_setup.py` |

**Production rule:** Never `print()` in tools — use `logger.info(..., extra={"trace_id": ...})` so log aggregators can search by correlation ID.

### Steps 10–12 — Automation and HTTP

| Step | Concept | Java way | Python in this repo | Key files |
|------|---------|----------|---------------------|-----------|
| 10 | Subprocess | `ProcessBuilder`, exit codes | `subprocess.run(..., timeout=30)` | `05_subprocess_linux/solution.py` — `run_command()` |
| 11 | HTTP client | RestTemplate / WebClient | `requests.Session` + retry loop | `06_rest_api/client/solution.py` — `poll_health()` |
| 12 | HTTP server | Spring `@RestController` | FastAPI `@app.get("/health")` | `06_rest_api/server/solution.py`, `server.py` |

**Step 12 tip:** `./run.sh 12` runs the lesson. `./run.sh 12 server` starts uvicorn. Use a second terminal for `./run.sh 11` to poll it.

### Steps 13–15 — Concurrency (critical for Java devs)

| Step | Concept | Java way | Python in this repo | Key files |
|------|---------|----------|---------------------|-----------|
| 13 | When to parallelize | `ExecutorService` | GIL explained — threads ≠ CPU parallelism | `07_concurrency/solution.py` |
| 14 | Threading for I/O | `ExecutorService.submit()` | `ThreadPoolExecutor` | `08_threading/solution.py` — `parallel_health_checks()` |
| 15 | Async I/O | CompletableFuture / reactive | `asyncio.gather()` | `09_asyncio/solution.py` — async health polls |

**Java trap:** In Java, more threads often means more CPU throughput. In Python, the GIL limits CPU work in threads — use threads/async for **I/O waits** (HTTP, disk), not heavy parsing.

### Steps 16–19 — Observability chain (production core)

These four steps connect like a real on-call pipeline:

```text
Step 16 health_checker  →  probe URLs/TCP, write health_report.json
Step 17 monitoring_agent →  collect host metrics to sample_data/metrics/
Step 18 log_parser       →  compute error_rate, latency_p95_ms from access.log
Step 19 alerting_engine  →  evaluate rules.yaml, dedupe alerts in SQLite
```

| Step | Concept | Java analogy | Python in this repo | Key files |
|------|---------|--------------|---------------------|-----------|
| 16 | Synthetic monitoring | Micrometer health indicators | `requests.get` + retries | `13_health_checker/solution.py` — `check_http()`, `run_health_checks()` |
| 17 | Metrics collection | JMX / agent polling | read CPU/mem, write JSON | `10_monitoring_agent/solution.py` — `collect_metrics()` |
| 18 | Log-based SLIs | log analysis job | regex parse access log | `11_log_parser/solution.py` — `analyze_access_log()` |
| 19 | Alerting + dedup | Alertmanager rules | YAML rules + SQLite `INSERT OR IGNORE` | `12_alerting_engine/solution.py` — `run_alerting()` |

### Steps 20–22 — Reliability patterns

| Step | Concept | Java / resilience libs | Python in this repo | Key files |
|------|---------|------------------------|---------------------|-----------|
| 20 | Rate limiting | Bucket4j, gateway filters | token bucket middleware | `16_rate_limiter/solution.py` — `TokenBucket` |
| 21 | Retry + circuit breaker | Resilience4j | exponential backoff + breaker state | `23_retry_circuit_breaker/solution.py` — `CircuitBreaker` |
| 22 | Background jobs | JMS / SQS worker | file queue + worker + DLQ | `24_queue_worker/solution.py` — `FileJobQueue`, `run_worker()` |

### Steps 23–31 — Platform simulations

| Step | Topic | What you learn | Key file |
|------|-------|----------------|----------|
| 23 | Reverse proxy | forward HTTP, strip hop-by-hop headers | `14_reverse_proxy_sim/solution.py` |
| 24 | Load balancer | round-robin across backends | `15_load_balancer_sim/solution.py` |
| 25 | Scheduler | cron-like job runner | `17_scheduler_cron/solution.py` |
| 26 | Config drift | compare YAML snapshots | `18_config_management/solution.py` |
| 27 | K8s scheduler sim | pod → node placement | `19_kubernetes_sim/solution.py` |
| 28 | Incident timeline | SQLite incident store | `20_incident_simulator/solution.py` |
| 29 | Prometheus metrics | `/metrics` endpoint | `21_metrics_exporter/solution.py` |
| 30 | Distributed basics | leader election sim | `22_distributed_system_basics/solution.py` |
| 31 | Capstone | lint → test → deploy pipeline | `25_mini_platform_engineering/solution.py` |

---

## What each block teaches

| Steps | You build | Python concepts | Java bridge |
|-------|-----------|-----------------|-------------|
| 1–6 | Host parsing, inventory | variables, loops, functions, classes, exceptions, typing | POJOs → `@dataclass`, `Optional` → `\| None` |
| 7–9 | Log and config files | `with open`, JSON/YAML, structured logging | try-with-resources → `with`, SLF4J → `logging` |
| 10 | Shell automation | `subprocess`, timeouts, exit codes | `ProcessBuilder` → `subprocess.run` |
| 11–12 | HTTP client and server | `requests`, FastAPI, uvicorn | RestTemplate → `requests`, Spring → FastAPI |
| 13–15 | Parallel checks | GIL, threads, asyncio | `ExecutorService` → thread pool / async |
| 16–19 | Health → metrics → logs → alerts | SQLite, retries, rule engine | mini observability pipeline |
| 20–22 | Rate limit, circuit breaker, queue | middleware, backoff, worker pool | resilience patterns |
| 23–31 | Proxy, LB, scheduler, K8s sim, capstone | platform simulations | how pieces fit together |
| 32–36 | Go tools | goroutines, channels, HTTP, workers | when Go beats Python for infra |
| 37–41 | Go production services | middleware, backoff + breaker, DLQ, burn rates, hash rings | how real gateways, clients, queues, and LBs fail and recover |

### Major Python concepts by the end

| Concept | Where you used it |
|---------|-------------------|
| Virtual env and imports | Step 0, every module |
| Type hints | Steps 1, 6, all solutions |
| Context managers | Step 7 file I/O |
| Config from env and YAML | Steps 8, 26 (`LAB_*` prefix) |
| Structured JSON logs | Step 9+ (`trace_id`) |
| Subprocess safety | Step 10 |
| HTTP client/server | Steps 11–12 |
| Concurrency choice | Steps 13–15 (CPU vs I/O) |
| Production mini-systems | Steps 16–31 |

---

## Java to Python cheat sheet

| Java | Python | Notes |
|------|--------|-------|
| `public static void main` | `if __name__ == "__main__":` | Script entry point |
| `String s = "x"` | `s: str = "x"` | Type hints optional at runtime |
| `null` | `None` | Use `Optional[T]` or `T \| None` |
| `try/catch` | `try/except` | Python prefers EAFP over LBYL |
| `try-with-resources` | `with open(...) as f:` | Context managers |
| `List<String>` | `list[str]` | Lowercase generics (3.9+) |
| `Map<K,V>` | `dict[K, V]` | |
| `interface` | duck typing / `Protocol` | No formal interface required |
| `ExecutorService` | `ThreadPoolExecutor`, `asyncio` | GIL limits CPU threading |
| Maven/Gradle deps | `venv` + `pip install -r requirements.txt` | One venv per project |
| SLF4J + Logback | `logging` + JSON formatter | Step 9 |
| Spring `@RestController` | FastAPI `@app.get` | Lighter, async-native |
| `String.format` | f-strings `f"{x}"` | Preferred in modern Python |
| checked exceptions | none | Document in docstrings instead |

### Production engineering mindset shift

- **Automation:** Python replaces bash for anything with logic branches or JSON output.
- **Observability:** Always log with `trace_id`; avoid bare `print()` in tools.
- **Reliability:** Timeouts on every network/subprocess call; retries with backoff.
- **Config:** 12-factor — env vars override YAML files.

---

## Concurrency: threads vs asyncio vs Go

```text
CPU-bound work (parse huge logs, crypto, compression)
  → multiprocessing (bypass GIL) OR external worker service

I/O-bound sync (requests, subprocess, file reads)
  → threading OR asyncio (asyncio scales better at high concurrency)

Simple parallel host checks (few targets)
  → ThreadPoolExecutor (Step 14) — easy to reason about

Many concurrent HTTP probes (100+ endpoints)
  → asyncio pattern (Step 15)

Go infrastructure tools (K8s, Docker, Prometheus)
  → native goroutines — Steps 32–36
```

**Java developer trap:** Java threads help CPU parallelism. Python threads **do not** for CPU-heavy work due to the GIL. Use processes or Go for CPU-heavy pipelines.

---

## SLI, SLO, and error budgets

| Term | Meaning | In this repo |
|------|---------|--------------|
| **SLI** | Service Level Indicator — a measurable signal | `error_rate`, `latency_p95_ms` from Step 18 |
| **SLO** | Service Level Objective — target for an SLI | Alert thresholds in `sample_data/alerts/rules.yaml` |
| **SLA** | Contract with customers (often 99.9% uptime) | Interview and work discussions |
| **Error budget** | Allowed unreliability before feature freeze | If error_rate > 0.05, budget burning (Step 19) |
| **Golden signals** | Latency, traffic, errors, saturation | Steps 17–19 simulate these |

**Production notes:**
- SLOs should be user-journey based (checkout success), not server CPU alone.
- Multi-window burn alerts catch fast and slow budget consumption.
- Error budgets align product and engineering: when budget is gone, stop risky releases.

---

## Go steps (Java → Go → files)

Run in **WSL**: `./run.sh 32` … `./run.sh 36`. Each folder has `main.go`, `main_test.go`, `go.mod`.

| Step | Concept | Java way | Go in this repo | Key files |
|------|---------|----------|-----------------|-------------|
| 32 | Syntax, structs, errors | classes + exceptions | struct + `(value, error)` return | `go/01_go_basics/main.go` — `User`, `Divide()` |
| 33 | Goroutines | `ExecutorService`, `synchronized` | goroutines + `sync.Mutex` / channels | `go/02_concurrency/main.go` — `SumConcurrent()`, `SquareAll()` |
| 34 | HTTP server | Spring Boot embedded Tomcat | `net/http` + `ServeMux` | `go/03_http_server/main.go` — `HealthHandler`, `GET /health` |
| 35 | Worker pool | fixed thread pool + queue | goroutines + buffered channels | `go/04_worker_pool/main.go` — `ParseLogLine()`, worker pool |
| 36 | Log processor CLI | batch log analysis tool | file scan + concurrent parse | `go/05_log_processor/main.go` — `ParseAccessLog()` |
| 37 | API gateway | Spring Cloud Gateway + Bucket4j | middleware chain, per-client token bucket, `http.TimeoutHandler`, `MaxBytesReader`, `slog` | `go/06_api_gateway/main.go` — `NewGateway()`, `RateLimit()` |
| 38 | Resilient client | Resilience4j `@Retry` + `@CircuitBreaker` | full-jitter backoff, breaker state machine, permanent vs retryable errors | `go/07_resilient_client/main.go` — `Retry()`, `CircuitBreaker` |
| 39 | Job queue | SQS consumer + DLQ | bounded channel, idempotency keys, retries, panic isolation, `Shutdown(ctx)` | `go/08_job_queue/main.go` — `Queue` |
| 40 | Release safety | Kayenta canary judge | multi-window burn-rate alerts, nearest-rank p99, two-proportion z-test | `go/09_canary_analysis/main.go` — `EvaluateBurn()`, `AnalyzeCanary()` |
| 41 | Sticky load balancer | Envoy ring-hash / HAProxy | consistent hashing + virtual nodes, health-check hysteresis, `httputil.ReverseProxy` | `go/10_consistent_hash_lb/main.go` — `Ring`, `HealthChecker`, `Router` |

### Go vs Java — error handling

```java
// Java
try {
    double r = divide(10, 0);
} catch (ArithmeticException e) { ... }
```

```go
// Go — errors are values, not exceptions
result, err := Divide(10, 4)
if err != nil {
    log.Fatal(err)
}
```

See `go/01_go_basics/main.go` — every function that can fail returns `(T, error)`.

### Go vs Java — HTTP handler

```java
// Spring
@GetMapping("/health")
public Map<String, String> health() { return Map.of("status", "ok"); }
```

```go
// Go — explicit handler function
func HealthHandler(w http.ResponseWriter, r *http.Request) {
    json.NewEncoder(w).Encode(HealthResponse{Status: "ok"})
}
```

See `go/03_http_server/main.go` — same JSON health endpoint as Python Step 12, minimal boilerplate.

### Go vs Python Step 22 — worker pool

Python Step 22 uses a **file-based queue** (`pending/` → `processing/` → `completed/`).  
Go Step 35 uses **in-memory channels** — same worker pattern, different storage. Both teach: bounded concurrency, handle failures, don't lose jobs.

### When to pick Go over Python

| Use Go | Use Python |
|--------|------------|
| Single binary CLI/agent | Quick scripts and glue |
| High goroutine concurrency | FastAPI prototypes |
| K8s/Docker-style tools | Log parsing, YAML glue |
| CPU-heavy concurrent pipelines | Rich ecosystem (pytest, FastAPI) |

---

## Java → Python → Go comparison

| Idea | Java | Python (this lab) | Go (Steps 32–36) |
|------|------|-------------------|------------------|
| Entry point | `main()` | `if __name__ == "__main__"` | `func main()` |
| Types | compile-time | hints + runtime | compile-time |
| Null | `null` | `None` | `nil` |
| Errors | exceptions | `try/except` | `(value, error)` |
| Modules | JAR/Maven | venv + pip | go.mod |
| Web API | Spring | FastAPI | net/http |
| Parallelism | threads | threads/async (GIL!) | goroutines |

---

## Real-world use cases

After completing the lab you can explain and build:

1. **Synthetic health checks** — HTTP/TCP probes, retries, JSON reports (Step 16)
2. **Structured logging** — JSON lines with correlation IDs for search (Step 9)
3. **Log SLIs** — error rate and p95 latency from access logs (Step 18)
4. **Alert deduplication** — rules + SQLite so pages do not storm (Step 19)
5. **Rate limiting** — token bucket protecting APIs (Step 20)
6. **Circuit breaker** — stop calling a failing dependency (Step 21)
7. **Background jobs** — file queue + workers + dead-letter queue (Step 22)
8. **Metrics endpoint** — Prometheus-style `/metrics` on localhost (Step 29)
9. **Config drift** — compare YAML snapshots over time (Step 26)
10. **Mini deploy pipeline** — lint → test → deploy simulation (Step 31)

---

## Repository conventions

### Two numbering systems

1. **Step number (0–41)** — order you learn (`./run.sh N`, `./check.sh N`).
2. **Folder name** — topic group (`python/13_health_checker/`, `step_01_variables/`).

They differ on purpose: early steps use micro-folders under `01_python_basics/`; later steps use topic IDs.

### Path helpers (used in every step)

```python
from python.common.paths import sample_data_path, output_path

log = sample_data_path("logs", "access.log")   # version-controlled inputs
out = output_path("health_report.json")        # gitignored runtime output
```

Shared utilities live in `python/common/` — logging setup, config loader, path helpers.

### Sample data

| Path | Purpose |
|------|---------|
| `sample_data/logs/` | Access and app logs for parsing |
| `sample_data/configs/` | YAML service configs |
| `sample_data/metrics/` | Host metrics JSON |
| `sample_data/alerts/` | Alert rule definitions |
| `sample_data/output/` | Runtime output (gitignored) |

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Run setup.ps1 first` | Run `.\setup.ps1` once |
| `Go not found` (Steps 32–41) | `winget install GoLang.Go` then reopen terminal |
| `python3 not found` (WSL) | `sudo apt update && sudo apt install -y python3 python3-venv python3-pip` |
| `No module named pytest` | Run `./setup.sh` or `.\setup.ps1` again |
| Step 10 fails on Windows | Use WSL — subprocess/Linux modules need Linux |
| Step 12 blocks terminal | Normal — server runs until Ctrl+C; use 2nd terminal for `./run.sh 11` |
| WSL not responding | Optional for most steps; install with `wsl --install` for Step 10 |
| Tests fail after edits | Run `./check.sh N` for that step only first |
| Unknown step number | See [step index table](#full-step-index-041) |
| Verify full environment | `.\scripts\verify_setup.ps1` or `./scripts/verify_setup.sh` |

---

## Keep practicing

1. Re-do **exercise.py** files without looking at **solution.py**.
2. Change alert thresholds in `sample_data/alerts/rules.yaml` and re-run Step 19.
3. Add a new health endpoint in Step 12 and poll it from Step 11.
4. Complete Go Steps 32–41 after Python feels comfortable.

When `./check.sh all` passes in WSL, you have a complete local lab — zero to hero, on your machine, at your pace.

---

## License

MIT — see [LICENSE](LICENSE).
