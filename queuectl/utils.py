import json
import os
from datetime import datetime, timedelta, timezone


ISO = "%Y-%m-%dT%H:%M:%SZ"


def now_iso():
    return datetime.utcnow().strftime(ISO)


def iso_to_dt(s):
    from datetime import datetime
    return datetime.strptime(s, ISO).replace(tzinfo=timezone.utc)


def dt_plus_seconds_iso(seconds):
    return (datetime.utcnow() + timedelta(seconds=seconds)).strftime(ISO)


def safe_mkdir(path):
    os.makedirs(path, exist_ok=True)


def load_json_or_default(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

