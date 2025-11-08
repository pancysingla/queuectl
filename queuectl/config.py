import os, json
from .utils import load_json_or_default, write_json, safe_mkdir


CONFIG_FILE = "config.json"
DEFAULTS = {
    "backoff_base": 2,
    "default_max_retries": 3,
    "db_path": "queuectl.db",
    "worker_log_dir": "job_logs"
}


def ensure_config():
    cfg = load_json_or_default(CONFIG_FILE, {})
    changed = False
    for k,v in DEFAULTS.items():
        if k not in cfg:
            cfg[k] = v
            changed = True
    if changed:
        write_json(CONFIG_FILE, cfg)
    safe_mkdir(cfg["worker_log_dir"])
    return cfg


def set_config(key, value):
    cfg = ensure_config()
    cfg[key] = value
    write_json(CONFIG_FILE, cfg)


def get_config():
    return ensure_config()

