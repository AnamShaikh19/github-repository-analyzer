# GitHub Repository Analyzer (Python 3.x)

## Setup
1) py -3.11 -m venv .venv && .\.venv\Scripts\activate
2) pip install -r requirements.txt
3) (optional) set token: $env:GITHUB_TOKEN="YOUR_TOKEN"

## Run (CLI)
python src\main.py  # enter owner/repo

## Run (UI)
streamlit run src\app.py  # sidebar -> Analyze

## Outputs
- data/raw/<owner>_<repo>_repo.json
- data/processed/*_commits_by_day.csv, *_commits_by_week.csv, *_contributors.csv, *_languages.csv

## Tests
pytest -q  # (my last run: 7 passed)
