# --- src/main.py ---
import os
import json
import csv
from pathlib import Path
from typing import Optional
from datetime import datetime, timedelta

from github_client import GitHubApiclient
from analyzer import (
    commits_by_day,
    commits_by_week,
    contributor_rows,
    language_rows,
)


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR  = BASE_DIR / "data" / "raw"
PROC_DIR = BASE_DIR / "data" / "processed"


def ask_nonempty(prompt: str) -> str:

    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("Please enter a Input")


def main() -> None:
    print("GitHub Analyzer , check repo")

    # Inputs
    owner: str = ask_nonempty("Owner/org (e.g. pallets): ")
    repo:  str = ask_nonempty("Repository (e.g. flask): ")


    token: Optional[str] = os.getenv("GITHUB_TOKEN")
    if not token:
        print(" there is no token but it will still work but the limits Rate May be lower ")

    client = GitHubApiclient(token=token)


    try:
        info = client.get_repo(owner, repo)
    except Exception as e:
        print("Sorry, The repo couldn't fetch:", e)
        return

    print("\n== repo info ==")
    print("Full Name   :", info.get("full_name"))
    print("Description :", info.get("description"))
    print("Stars       :", info.get("stargazers_count"))
    print("Forks       :", info.get("forks_count"))
    print("Open issues :", info.get("open_issues_count"))
    print("Created at  :", info.get("created_at"))
    print("Last updated:", info.get("updated_at"))


    try:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        out_file = RAW_DIR / f"{owner}_{repo}_repo.json"
        with out_file.open("w", encoding="utf-8") as f:
            json.dump(info, f, ensure_ascii=False, indent=2)
        print(f"\nSaved raw JSON to: {out_file.resolve()}")
    except OSError as e:
        print(f"Could not save JSON: {e}")


    choice = input("\nFetch commits and build daily/weekly counts? [y/N]: ").strip().lower()
    if choice == "y":
        since_in = input("Since (YYYY-MM-DD or blank): ").strip()
        until_in = input("Until (YYYY-MM-DD or blank): ").strip()

        def parse(d: str | None):
            if not d:
                return None
            try:
                return datetime.strptime(d, "%Y-%m-%d").date()
            except ValueError:
                print(f"Invalid date ignored: {d}")
                return None

        s = parse(since_in)
        u = parse(until_in)


        if s is None and u is None:
            u = datetime.utcnow().date()
            s = u - timedelta(days=90)


        if s and u and s > u:
            print(f"Note: since {s} is after until {u} — swapping.")
            s, u = u, s

        since_iso = s.isoformat() if s else None
        until_iso = u.isoformat() if u else None

        try:
            commits = client.get_commits(owner, repo, since=since_iso, until=until_iso, max_pages=10)
            print(f"Fetched {len(commits)} commits.")
        except Exception as e:
            print("Failed to fetch commits:", e)
            commits = []

        daily_rows  = commits_by_day(commits)
        weekly_rows = commits_by_week(commits)

        PROC_DIR.mkdir(parents=True, exist_ok=True)
        daily_csv  = PROC_DIR / f"{owner}_{repo}_commits_by_day.csv"
        weekly_csv = PROC_DIR / f"{owner}_{repo}_commits_by_week.csv"

        try:
            with daily_csv.open("w", newline="", encoding="utf-8") as f:
                if daily_rows:
                    w = csv.DictWriter(f, fieldnames=list(daily_rows[0].keys()))
                    w.writeheader(); w.writerows(daily_rows)
                else:
                    w = csv.writer(f); w.writerow(["date", "commits"])
            print(f"Saved daily commit counts CSV: {daily_csv.resolve()}")

            with weekly_csv.open("w", newline="", encoding="utf-8") as f:
                if weekly_rows:
                    w = csv.DictWriter(f, fieldnames=list(weekly_rows[0].keys()))
                    w.writeheader(); w.writerows(weekly_rows)
                else:
                    w = csv.writer(f); w.writerow(["week", "commits"])
            print(f"Saved weekly commit counts CSV: {weekly_csv.resolve()}")

            print("Samples:", daily_rows[:2], weekly_rows[:2])
        except OSError as e:
            print(f"Could not write commits CSV: {e}")


    choice = input("\nFetch contributors? [y/N]: ").strip().lower()
    if choice == "y":
        try:
            contribs = client.get_contributors(owner, repo, max_pages=3)
            rows = contributor_rows(contribs)
            PROC_DIR.mkdir(parents=True, exist_ok=True)
            path = PROC_DIR / f"{owner}_{repo}_contributors.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["login", "contributions", "share_percent"])
                writer.writeheader(); writer.writerows(rows)
            print(f"Saved contributors CSV: {path.resolve()}")
            print("Top 3:", rows[:3])
        except Exception as e:
            print("Contributors failed:", e)


    choice = input("\nFetch languages? [y/N]: ").strip().lower()
    if choice == "y":
        try:
            langs = client.get_languages(owner, repo)
            rows = language_rows(langs)
            PROC_DIR.mkdir(parents=True, exist_ok=True)
            path = PROC_DIR / f"{owner}_{repo}_languages.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["language", "bytes", "percent"])
                writer.writeheader(); writer.writerows(rows)
            print(f"Saved languages CSV: {path.resolve()}")
            print("Sample:", rows[:3])
        except Exception as e:
            print("Languages failed:", e)


if __name__ == "__main__":
    main()
