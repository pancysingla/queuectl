from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional
import json


ISO = "%Y-%m-%dT%H:%M:%SZ"


@dataclass
class Job:
    id: str
    command: str
    state: str = "pending"
    attempts: int = 0
    max_retries: int = 3
    created_at: str = None
    updated_at: str = None
    next_run_at: Optional[str] = None
    last_error: Optional[str] = None
    worker_id: Optional[str] = None

    def __post_init__(self):
        now = datetime.utcnow().strftime(ISO)
        if self.created_at is None:
            self.created_at = now
        if self.updated_at is None:
            self.updated_at = now

    def to_json(self):
        return json.dumps(asdict(self))

