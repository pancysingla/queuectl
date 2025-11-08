import multiprocessing
import signal
import time
import os
import uuid
import subprocess
from datetime import datetime
from .store import claim_next_job, update_job, move_to_dead
from .config import get_config
from .utils import dt_plus_seconds_iso, now_iso, safe_mkdir, write_json, load_json_or_default
import json


WORKERS_TRACK_FILE = "workers.json"


class WorkerProcess:
    def __init__(self, name=None):
        self.id = name or str(uuid.uuid4())[:8]
        self._stop = False
        cfg = get_config()
        self.backoff_base = cfg.get("backoff_base", 2)
        self.log_dir = cfg.get("worker_log_dir", "job_logs")
        safe_mkdir(self.log_dir)

    def _handle_signal(self, signum, frame):
        print(f"[worker {self.id}] received signal {signum}, will stop after current job.")
        self._stop = True

    def run_loop(self):
        # Register signal handlers (Unix only - will fail gracefully on Windows)
        if hasattr(signal, 'SIGINT'):
            signal.signal(signal.SIGINT, self._handle_signal)
        if hasattr(signal, 'SIGTERM'):
            signal.signal(signal.SIGTERM, self._handle_signal)
        print(f"[worker {self.id}] starting loop")
        while not self._stop:
            job = claim_next_job(self.id)
            if not job:
                time.sleep(1)
                continue
            jid = job["id"]
            print(f"[worker {self.id}] claimed job {jid}: {job['command']}")
            # Execute command
            try:
                p = subprocess.run(job["command"], shell=True, capture_output=True, text=True)
                stdout = p.stdout or ""
                stderr = p.stderr or ""
                exit_code = p.returncode
                # write logs
                log_path = os.path.join(self.log_dir, f"{jid}.log")
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(f"--- {now_iso()} ---\n")
                    f.write(f"worker: {self.id}\n")
                    f.write(f"cmd: {job['command']}\n")
                    f.write(f"exit_code: {exit_code}\n")
                    if stdout:
                        f.write("STDOUT:\n")
                        f.write(stdout + "\n")
                    if stderr:
                        f.write("STDERR:\n")
                        f.write(stderr + "\n")
                if exit_code == 0:
                    update_job(jid, state="completed", attempts=job["attempts"], worker_id=None)
                    print(f"[worker {self.id}] job {jid} completed")
                else:
                    self._handle_failure(job, stderr or f"exit {exit_code}")
            except Exception as e:
                self._handle_failure(job, str(e))

        print(f"[worker {self.id}] exiting loop")

    def _handle_failure(self, job, last_error):
        jid = job["id"]
        attempts = (job.get("attempts") or 0) + 1
        max_r = job.get("max_retries", get_config().get("default_max_retries",3))
        if attempts <= max_r:
            delay = self.backoff_base ** attempts
            next_run = dt_plus_seconds_iso(delay)
            update_job(jid, state="failed", attempts=attempts, next_run_at=next_run, last_error=last_error, worker_id=None)
            print(f"[worker {self.id}] job {jid} failed (attempt {attempts}/{max_r}), next run at {next_run}")
        else:
            move_to_dead(jid, last_error=last_error)
            print(f"[worker {self.id}] job {jid} moved to DLQ after {attempts} attempts")


def _save_worker_pids(pids):
    data = {"pids": pids}
    with open(WORKERS_TRACK_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)


def _load_worker_pids():
    if not os.path.exists(WORKERS_TRACK_FILE):
        return []
    with open(WORKERS_TRACK_FILE, "r", encoding="utf-8") as f:
        return json.load(f).get("pids", [])


def start_workers(count):
    procs = []
    for i in range(count):
        p = multiprocessing.Process(target=_start_worker_proc, args=())
        p.start()
        procs.append(p.pid)
    _save_worker_pids(procs)
    print(f"Started {len(procs)} worker processes: {procs}")
    return procs


def _start_worker_proc():
    w = WorkerProcess()
    w.run_loop()


def stop_workers():
    pids = _load_worker_pids()
    if not pids:
        print("No workers recorded.")
        return
    for pid in pids:
        try:
            if hasattr(signal, 'SIGTERM'):
                # Unix/Linux/Mac
                os.kill(pid, signal.SIGTERM)
                print(f"Sent SIGTERM to {pid}")
            else:
                # Windows - use taskkill or terminate
                import subprocess
                subprocess.run(['taskkill', '/F', '/PID', str(pid)], 
                             capture_output=True, check=False)
                print(f"Terminated process {pid}")
        except ProcessLookupError:
            print(f"Process {pid} not found")
        except Exception as e:
            print(f"Error stopping process {pid}: {e}")
    # remove tracking
    if os.path.exists(WORKERS_TRACK_FILE):
        os.remove(WORKERS_TRACK_FILE)

