from analyzer import commits_by_day, commits_by_week, contributor_rows, language_rows

# Fake commits (dates only)
COMMITS = [
    {"commit": {"author": {"date": "2023-09-10T10:00:00Z"}}},
    {"commit": {"author": {"date": "2023-09-10T12:00:00Z"}}},
    {"commit": {"author": {"date": "2023-09-11T00:00:00Z"}}},
]

def test_commits_by_day_groups_and_sorts():
    rows = commits_by_day(COMMITS)
    assert rows == [
        {"date": "2023-09-10", "commits": 2},
        {"date": "2023-09-11", "commits": 1},
    ]

def test_commits_by_week_sums_to_total():
    rows = commits_by_week(COMMITS)
    assert sum(r["commits"] for r in rows) == len(COMMITS)

def test_contributor_rows_percentages():
    rows = contributor_rows([
        {"login": "a", "contributions": 3},
        {"login": "b", "contributions": 1},
    ])
    assert rows[0]["login"] == "a"
    assert round(rows[0]["share_percent"], 2) == 75.00

def test_language_rows_percentages_sorted():
    rows = language_rows({"Python": 90, "HTML": 10})
    assert rows[0]["language"] == "Python"
    assert round(rows[0]["percent"], 2) == 90.00
