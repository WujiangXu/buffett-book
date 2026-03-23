"""Checkpoint/resume logic for the pipeline."""

import json
import os
from datetime import datetime, timezone

from .config import CHECKPOINT_FILE


def load_checkpoint() -> dict:
    if CHECKPOINT_FILE.exists():
        return json.loads(CHECKPOINT_FILE.read_text())
    return {
        "phases": {},
        "started_at": datetime.now(timezone.utc).isoformat(),
        "last_updated": None,
    }


def save_checkpoint(state: dict):
    state["last_updated"] = datetime.now(timezone.utc).isoformat()
    tmp = CHECKPOINT_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False))
    os.replace(tmp, CHECKPOINT_FILE)


def is_done(state: dict, key: str) -> bool:
    return state.get("phases", {}).get(key, {}).get("done", False)


def mark_done(state: dict, key: str) -> dict:
    state.setdefault("phases", {})[key] = {
        "done": True,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return state
