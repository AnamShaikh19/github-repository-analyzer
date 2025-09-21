import json, csv
from pathlib import Path

class FileStore:
    @staticmethod
    def save_json(data, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def save_csv(rows: list[dict], path: Path, headers: list[str] | None = None) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            if not rows:
                w = csv.writer(f); w.writerow(headers or ["col1","col2"]); return
            if headers is None: headers = list(rows[0].keys())
            w = csv.DictWriter(f, fieldnames=headers)
            w.writeheader(); w.writerows(rows)
