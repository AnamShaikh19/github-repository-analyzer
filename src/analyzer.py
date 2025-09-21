# src/analyzer.py
from __future__ import annotations
from datetime import datetime
from collections import Counter, defaultdict

def _to_date(iso_str: str):

    return datetime.fromisoformat(iso_str.replace("Z", "+00:00")).date()

def commits_by_day(commits: list[dict]) -> list[dict]:

    c = Counter()
    for item in commits:
        try:
            iso = item["commit"]["author"]["date"]
            c[_to_date(iso)] += 1
        except (KeyError, TypeError):

            pass
    rows = [{"date": d.isoformat(), "commits": c[d]} for d in sorted(c)]
    return rows

def commits_by_week(commits: list[dict]) -> list[dict]:

    c = defaultdict(int)
    for item in commits:
        try:
            d = _to_date(item["commit"]["author"]["date"])
            year, week, _ = d.isocalendar()
            key = f"{year}-W{week:02d}"
            c[key] += 1
        except (KeyError, TypeError, ValueError):
            pass
    rows = [{"week": k, "commits": c[k]} for k in sorted(c)]
    return rows
def contributor_rows(contribs: list[dict]) -> list[dict]:

    total = sum(int(c.get("contributions", 0)) for c in contribs) or 1
    rows = []
    for c in contribs:
        n = int(c.get("contributions", 0))
        rows.append({
            "login": c.get("login"),
            "contributions": n,
            "share_percent": round(n * 100 / total, 2),
        })

    rows.sort(key=lambda r: r["contributions"], reverse=True)
    return rows

def language_rows(lang_bytes: dict) -> list[dict]:

    total = sum(int(v) for v in lang_bytes.values()) or 1
    rows = [{"language": k, "bytes": int(v), "percent": round(int(v) * 100 / total, 2)}
            for k, v in lang_bytes.items()]
    rows.sort(key=lambda r: r["bytes"], reverse=True)
    return rows
