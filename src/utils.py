# src/utils.py
from __future__ import annotations
from datetime import datetime, timedelta
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_RAW = BASE_DIR / "data" / "raw"
DATA_PROCESSED = BASE_DIR / "data" / "processed"
def ensure_dirs():
    for p in (DATA_RAW, DATA_PROCESSED): p.mkdir(parents=True, exist_ok=True)


def parse_date(s: str | None):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None

def default_last_n_days(n: int = 90):
    to = datetime.utcnow().date()
    return (to - timedelta(days=n), to)

def normalize_range(since_s: str | None, until_s: str | None):
    s = parse_date(since_s)
    u = parse_date(until_s)
    if s is None and u is None:
        s, u = default_last_n_days(90)
    if s and u and s > u:
        s, u = u, s
    return (s.isoformat() if s else None, u.isoformat() if u else None)
