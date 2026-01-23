# common/utils.py
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def json_dumps(data: Dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False)


def json_loads(s: str) -> Dict[str, Any]:
    return json.loads(s)
