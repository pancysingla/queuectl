import typer
import json
from typing import Optional
from .job import Job
from .store import enqueue_job, list_jobs, stats, get_job_by_id, retry_dlq
from .worker import start_workers, stop_workers
from .config import get_config, set_config
from .utils import safe_mkdir
from .version import get_version


app = typer.Typer(help="queuectl - CLI background job queue")


@app.command("enqueue")
def enqueue(payload: str):
    """
    Enqueue a job. Pass job JSON string with fields:
    id (required), command (required), max_retries (optional)
    Example:
    queuectl enqueue '{"id":"job1","command":"echo hello"}'
    """
    try:
        data = json.loads(payload)
    except Exception as e:
        typer.echo(f"Invalid JSON: {e}")
        raise typer.Exit(code=1)
    if "id" not in data or "command" not in data:
        typer.echo("job must have 'id' and 'command'")
        raise typer.Exit(code=1)
    job = Job(**data)
    enqueue_job(job.__dict__)
    typer.echo(f"Enqueued job {job.id}")


@app.command("worker")
def worker(action: str = typer.Argument(..., help="start/stop"), count: int = typer.Option(1, "--count", "-c")):
    """
    Manage workers:
    queuectl worker start --count 3
    queuectl worker stop
    """
    act = action.lower()
    if act == "start":
        start_workers(count)
    elif act == "stop":
        stop_workers()
    else:
        typer.echo("Unknown action. Use start or stop.")
        raise typer.Exit(code=1)


@app.command("status")
def status():
    """
    Show summary of job states & active workers
    """
    s = stats()
    # Format output nicely
    typer.echo("Job Status Summary:")
    typer.echo("-" * 30)
    for k, v in s.items():
        typer.echo(f"  {k}: {v}")


@app.command("list")
def list_cmd(state: str = typer.Option(None, "--state", "-s")):
    """
    List jobs. Optionally filter by state:
    queuectl list --state pending
    """
    rows = list_jobs(state)
    for r in rows:
        typer.echo(json.dumps(r))


@app.command("dlq")
def dlq(action: Optional[str] = typer.Argument(None, help="list/retry"), job_id: Optional[str] = typer.Argument(None)):
    """
    DLQ management.
    queuectl dlq list
    queuectl dlq retry <job_id>
    """
    # Default to "list" if no action provided
    if action is None:
        action = "list"
    if action == "list":
        rows = list_jobs("dead")
        if not rows:
            typer.echo("DLQ is empty")
            return
        for r in rows:
            typer.echo(json.dumps(r))
    elif action == "retry":
        if not job_id:
            typer.echo("Provide job id to retry")
            raise typer.Exit(code=1)
        retry_dlq(job_id)
        typer.echo(f"Queued job {job_id} from DLQ back to pending")
    else:
        typer.echo("Unknown dlq action. Use list or retry.")
        raise typer.Exit(code=1)


@app.command("config")
def config_cmd(action: str = typer.Argument(..., help="set/get"), key: str = typer.Argument(None), value: str = typer.Argument(None)):
    """
    Manage config:
    queuectl config set backoff_base 3
    queuectl config set default_max_retries 5
    queuectl config get
    """
    act = action.lower()
    if act == "set":
        if not key or value is None:
            typer.echo("Provide key and value")
            raise typer.Exit(code=1)
        # Map CLI-friendly names to internal config keys
        key_mapping = {
            "max-retries": "default_max_retries",
            "max_retries": "default_max_retries",
        }
        internal_key = key_mapping.get(key, key)
        # try cast to int if possible
        try:
            v = int(value)
        except:
            v = value
        set_config(internal_key, v)
        typer.echo(f"Set {key} = {v}")
    elif act == "get":
        cfg = get_config()
        typer.echo(json.dumps(cfg, indent=2))
    else:
        typer.echo("Unknown action. Use set/get.")
        raise typer.Exit(code=1)


@app.command("version")
def version():
    typer.echo(get_version())

