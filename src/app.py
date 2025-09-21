# src/app.py
import json, csv
import pandas as pd
import streamlit as st

from github_client import GitHubApiclient
from analyzer import commits_by_day, commits_by_week, contributor_rows, language_rows
from utils import DATA_RAW, DATA_PROCESSED, ensure_dirs, normalize_range

st.set_page_config(page_title="GitHub Repository Analyzer", layout="wide")
ensure_dirs()


st.sidebar.header("Inputs")
owner = st.sidebar.text_input("Owner/Org", "pallets")
repo  = st.sidebar.text_input("Repository", "flask")
since = st.sidebar.text_input("Since (YYYY-MM-DD)", "")
until = st.sidebar.text_input("Until (YYYY-MM-DD)", "")
token = st.sidebar.text_input("GitHub Token (optional)", type="password")
go = st.sidebar.button("Analyze")

client = GitHubApiclient(token=token or None)

def show_repo():
    try:
        info = client.get_repo(owner, repo)
    except Exception as e:
        st.error(f"Repo fetch failed: {e}")
        return None

    st.title("GitHub Repository Analyzer")
    st.subheader("Repository snapshot")
    c1, c2, c3 = st.columns(3)
    c1.metric("Stars", info.get("stargazers_count"))
    c2.metric("Forks", info.get("forks_count"))
    c3.metric("Open issues", info.get("open_issues_count"))


    DATA_RAW.mkdir(parents=True, exist_ok=True)
    out_file = DATA_RAW / f"{owner}_{repo}_repo.json"
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    st.caption(f"Saved raw JSON → {out_file}")
    return info

def show_commits():
    s_norm, u_norm = normalize_range(since or None, until or None)
    try:
        commits = client.get_commits(owner, repo, s_norm, u_norm, max_pages=10)
    except Exception as e:
        st.error(f"Commits fetch failed: {e}")
        return
    st.subheader("Commits")
    st.caption(f"Fetched {len(commits)} commits.")

    daily  = commits_by_day(commits)
    weekly = commits_by_week(commits)

    if daily:
        df_d = pd.DataFrame(daily).set_index("date")
        st.line_chart(df_d["commits"])
    else:
        st.info("No daily commits in selected range.")

    if weekly:
        df_w = pd.DataFrame(weekly).set_index("week")
        st.bar_chart(df_w["commits"])

    # save CSVs
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    with (DATA_PROCESSED / f"{owner}_{repo}_commits_by_day.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date","commits"]); w.writeheader(); w.writerows(daily)
    with (DATA_PROCESSED / f"{owner}_{repo}_commits_by_week.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["week","commits"]); w.writeheader(); w.writerows(weekly)
    st.caption(f"Saved commit CSVs → {DATA_PROCESSED}")

def show_contributors():
    try:
        contribs = client.get_contributors(owner, repo, max_pages=5)
    except Exception as e:
        st.error(f"Contributors fetch failed: {e}")
        return
    rows = contributor_rows(contribs)
    st.subheader("Contributors")
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
        with (DATA_PROCESSED / f"{owner}_{repo}_contributors.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["login","contributions","share_percent"])
            w.writeheader(); w.writerows(rows)
        st.caption(f"Saved contributors CSV → {DATA_PROCESSED}")
    else:
        st.info("No contributors data returned.")

def show_languages():
    try:
        langs = client.get_languages(owner, repo)
    except Exception as e:
        st.error(f"Languages fetch failed: {e}")
        return
    rows = language_rows(langs)
    st.subheader("Languages %")
    if rows:
        st.bar_chart(pd.DataFrame(rows).set_index("language")["percent"])
        with (DATA_PROCESSED / f"{owner}_{repo}_languages.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["language","bytes","percent"])
            w.writeheader(); w.writerows(rows)
        st.caption(f"Saved languages CSV → {DATA_PROCESSED}")
    else:
        st.info("No languages data.")

if go:
    info = show_repo()
    if info:
        show_commits()
        show_contributors()
        show_languages()
else:
    st.title("GitHub Repository Analyzer")
    st.write("Fill inputs in the sidebar and click **Analyze**.")
