# queuectl

A minimal production-ish CLI background job queue system for the QueueCTL Backend Developer Internship assignment.

Features:

- CLI `queuectl` implemented with Typer
- Persistent job storage using SQLite
- Multiple worker processes
- Retry with exponential backoff
- Dead Letter Queue (DLQ)
- Configurable `backoff_base` and `default_max_retries`
- Job output logging to `job_logs/`
- Simple integration script and tests

---

## Quick setup (Linux / macOS)

```bash
git clone <your-repo-url>
cd queuectl-project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# first-run will create config.json and DB
python -m queuectl config get
```

## Usage examples

Enqueue a job:

```bash
python -m queuectl enqueue '{"id":"job1","command":"echo Hello World","max_retries":3}'
```

Start 3 workers:

```bash
python -m queuectl worker start --count 3
```

Stop workers:

```bash
python -m queuectl worker stop
```

Show status:

```bash
python -m queuectl status
```

List jobs (all):

```bash
python -m queuectl list
```

List pending:

```bash
python -m queuectl list --state pending
```

DLQ list:

```bash
python -m queuectl dlq list
```

Retry DLQ job:

```bash
python -m queuectl dlq retry job_fail_1
```

Config set/get:

```bash
python -m queuectl config set backoff_base 3
python -m queuectl config get
```

---

## Architecture overview

* **job storage**: SQLite `queuectl.db` with table `jobs`. Each job has `state`, `attempts`, `next_run_at`, `max_retries`.

* **claiming jobs**: atomic SELECT + UPDATE under a Python-level lock to prevent duplicate processing. Workers only claim jobs ready to run (`pending` or `failed` with `next_run_at <= now`).

* **worker processes**: spawned via `multiprocessing.Process`. Each worker loops and uses `subprocess.run()` to execute commands. Logs written to `job_logs/<jobid>.log`.

* **retry/backoff**: after failure, `attempts` increments. If `attempts <= max_retries`, `next_run_at = now + backoff_base ** attempts` seconds and state becomes `failed`. When `attempts > max_retries` job moved to `dead` (DLQ).

* **persistence**: All job state, attempts and `next_run_at` are in DB so workers and restarts honor retry schedule.

* **worker stop**: `queuectl worker stop` sends SIGTERM to tracked worker PIDs — workers perform a graceful shutdown finishing current job if possible.

* **config**: `config.json` contains `backoff_base` and `default_max_retries`.

---

## Assumptions & trade-offs

* Commands are executed with `shell=True`. This is simple for the assignment but **unsafe** for untrusted inputs — note in README and sanitize inputs if needed.

* SQLite chosen for simplicity and persistence. For high-throughput real production use, prefer Postgres or Redis-based queue.

* Locking uses both a DB transaction and a Python-level lock. For cross-process DB-only atomicity is used (UPDATE where state condition), Python lock prevents race inside same interpreter.

* Worker tracking uses a local `workers.json` storing PIDs — workable for demo, not for production orchestration.

* No authentication / sandboxing for executed commands.

---

## How to test

Run integration script:

```bash
chmod +x scripts/integration_test.sh
./scripts/integration_test.sh
```

Run pytest:

```bash
pytest -q
```


---

## Next improvements (bonus ideas)

* Job timeout handling
* Job priorities & multiple queues
* Scheduled/delayed jobs via `run_at`
* Job output and structured logs (store stdout/stderr in DB)
* Metrics endpoint or minimal dashboard (FastAPI)
* Containerize with Docker for reproducible demos

---

## Security warning

This tool executes shell commands. Do NOT run with untrusted input.

