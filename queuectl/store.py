import sqlite3
import threading
from datetime import datetime
from .utils import now_iso, iso_to_dt
from .config import get_config
import os


def _get_db_path():
    """Get DB path from config, ensuring config exists."""
    return get_config()["db_path"]


SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY,
  command TEXT NOT NULL,
  state TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  max_retries INTEGER NOT NULL DEFAULT 3,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  next_run_at TEXT,
  last_error TEXT,
  worker_id TEXT
);
CREATE INDEX IF NOT EXISTS idx_state_next_run ON jobs(state, next_run_at);
"""


_db_lock = threading.Lock()


def get_conn():
    db_path = _get_db_path()
    first_time = not os.path.exists(db_path)
    conn = sqlite3.connect(db_path, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    if first_time:
        conn.executescript(SCHEMA)
        conn.commit()
    return conn


def enqueue_job(job):
    conn = get_conn()
    with _db_lock:
        conn.execute(
            "INSERT INTO jobs (id, command, state, attempts, max_retries, created_at, updated_at, next_run_at, last_error, worker_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (job["id"], job["command"], job.get("state","pending"), job.get("attempts",0), job.get("max_retries", get_config()["default_max_retries"]),
             job.get("created_at"), job.get("updated_at"), job.get("next_run_at"), job.get("last_error"), job.get("worker_id"))
        )
        conn.commit()
    conn.close()


def get_job_by_id(job_id):
    conn = get_conn()
    cur = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def list_jobs(state=None):
    conn = get_conn()
    if state:
        cur = conn.execute("SELECT * FROM jobs WHERE state = ? ORDER BY created_at", (state,))
    else:
        cur = conn.execute("SELECT * FROM jobs ORDER BY created_at")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def stats():
    conn = get_conn()
    cur = conn.execute("SELECT state, COUNT(*) cnt FROM jobs GROUP BY state")
    out = {r["state"]: r["cnt"] for r in cur.fetchall()}
    cur2 = conn.execute("SELECT COUNT(*) as workers FROM (SELECT DISTINCT worker_id FROM jobs WHERE worker_id IS NOT NULL)")
    workers = cur2.fetchone()["workers"] or 0
    conn.close()
    out["workers_tracked"] = workers
    return out


def claim_next_job(worker_id):
    """
    Atomically select one eligible job and mark as processing.
    Eligible: state='pending' or state='failed' with next_run_at <= now
    """
    conn = get_conn()
    with _db_lock:
        now = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        # pick candidate
        cur = conn.execute(
            "SELECT id FROM jobs WHERE (state = 'pending' OR (state = 'failed' AND (next_run_at IS NULL OR next_run_at <= ?))) AND (next_run_at IS NULL OR next_run_at <= ?) ORDER BY created_at LIMIT 1",
            (now, now)
        )
        row = cur.fetchone()
        if not row:
            conn.close()
            return None
        jid = row["id"]
        # attempt to claim
        res = conn.execute(
            "UPDATE jobs SET state = 'processing', worker_id = ?, updated_at = ? WHERE id = ? AND (state = 'pending' OR state = 'failed')",
            (worker_id, now, jid)
        )
        conn.commit()
        # check if we successfully claimed
        if res.rowcount == 1:
            cur2 = conn.execute("SELECT * FROM jobs WHERE id = ?", (jid,))
            job = dict(cur2.fetchone())
            conn.close()
            return job
    conn.close()
    return None


def update_job(job_id, **fields):
    conn = get_conn()
    with _db_lock:
        parts = []
        vals = []
        for k,v in fields.items():
            parts.append(f"{k} = ?")
            vals.append(v)
        vals.append(job_id)
        sql = f"UPDATE jobs SET {', '.join(parts)}, updated_at = ? WHERE id = ?"
        vals.insert(-1, datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))
        conn.execute(sql, tuple(vals))
        conn.commit()
    conn.close()


def move_to_dead(job_id, last_error=None):
    update_job(job_id, state="dead", last_error=last_error, worker_id=None)


def retry_dlq(job_id):
    conn = get_conn()
    with _db_lock:
        conn.execute("UPDATE jobs SET state='pending', attempts=0, next_run_at=NULL, worker_id=NULL, updated_at=? WHERE id = ?",
                     (datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), job_id))
        conn.commit()
    conn.close()

