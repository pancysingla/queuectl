import os
from queuectl.store import enqueue_job, get_job_by_id, list_jobs, get_conn
from queuectl.job import Job


def test_enqueue_and_get(tmp_path, monkeypatch):
    # use a temp db path
    dbfile = str(tmp_path / "test.db")
    monkeypatch.setenv("DBPATH", dbfile)  # not used directly but left for extension
    job = Job(id="tjob1", command="echo hi")
    enqueue_job(job.__dict__)
    j = get_job_by_id("tjob1")
    assert j is not None
    assert j["id"] == "tjob1"

