#StudentID:GH1048255

import os
import requests

class GitHubApiclient:


    BASE_URL = "https://api.github.com"
    DEFAULT_TIMEOUT = (5, 20)

    def __init__(self, token: str | None = None, timeout=DEFAULT_TIMEOUT):

        self.session = requests.Session() #
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "anamshaikh-gh-analyzer/1.0",
        })
        token = token or os.getenv("GITHUB_TOKEN")
        if token:
            self.session.headers.update({"Authorization": f"token {token}"})
        self.timeout = timeout

    def get_repo(self, owner: str, repo: str) -> dict:
        if not owner or not repo:
            raise ValueError("Please provides us owner and repository  both names.")

        url = f"{self.BASE_URL}/repos/{owner}/{repo}" #endpoint
        try:
            r = self.session.get(url, timeout=self.timeout)
            if r.status_code == 403 and "rate limit" in r.text.lower():
                raise RuntimeError("The rate limit of GitHub exceeded, please Add a token or try again later.")
            r.raise_for_status()
            return r.json() #JSON ->dict

        except requests.exceptions.Timeout as e:
            raise RuntimeError("Now Request timed out please make sure to check Your internet or increase timeout.") from e

        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "unknown"
            raise RuntimeError(f"HTTP error {status}: please check owner or repo names first.") from e

        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Network issue: {e}") from e
    def get_commits(
        self,
        owner: str,
        repo: str,
        since: str | None = None,
        until: str | None = None,
        per_page: int = 100,
        max_pages: int = 3
    ) -> list[dict]:

        if not owner or not repo:
            raise ValueError("Please provide owner and repository names first.")

        def _norm(dt: str | None) -> str | None:

            if not dt:
                return None
            return dt if "T" in dt else (dt + "T00:00:00Z")

        params = {"per_page": per_page}
        if _norm(since):
            params["since"] = _norm(since)
        if _norm(until):
            params["until"] = _norm(until)

        all_items: list[dict] = []
        base = f"{self.BASE_URL}/repos/{owner}/{repo}/commits"

        for page in range(1, max_pages + 1):
            params["page"] = page
            try:
                r = self.session.get(base, params=params, timeout=self.timeout)
                if r.status_code == 403 and "rate limit" in r.text.lower():
                    raise RuntimeError("during fetching commits, Rate limit exceeded, then  we should add token or try again later.")
                r.raise_for_status()
                items = r.json()
            except requests.exceptions.Timeout as e:
                raise RuntimeError("Timeout during fetch commits.") from e
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response is not None else "unknown"
                raise RuntimeError(f"HTTP error {status} while fetching commits.") from e
            except requests.exceptions.RequestException as e:
                raise RuntimeError(f"Network issue, during fetching commits: {e}") from e

            if not items:
                break
            all_items.extend(items)


            if len(items) < per_page:
                break

        return all_items

    def get_contributors(self, owner: str, repo: str, per_page: int = 100, max_pages: int = 3) -> list[dict]:

        if not owner or not repo:
            raise ValueError("owner and repo are required.")
        base = f"{self.BASE_URL}/repos/{owner}/{repo}/contributors"
        all_items: list[dict] = []
        for page in range(1, max_pages + 1):
            try:
                r = self.session.get(base, params={"per_page": per_page, "page": page}, timeout=self.timeout)
                if r.status_code == 403 and "rate limit" in r.text.lower():
                    raise RuntimeError("Rate limit during fetching contributors.")
                r.raise_for_status()
                items = r.json()
            except requests.exceptions.Timeout as e:
                raise RuntimeError("timeout during fetching contributors.") from e
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response else "unknown"
                raise RuntimeError(f"HTTP error {status} during fetching contributors.") from e
            except requests.exceptions.RequestException as e:
                raise RuntimeError(f"Network issue during fetching contributors: {e}") from e
            if not items:
                break
            all_items.extend(items)
            if len(items) < per_page:
                break
        return all_items

    def get_languages(self, owner: str, repo: str) -> dict:

        if not owner or not repo:
            raise ValueError("required owner and repo.")
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/languages"
        try:
            r = self.session.get(url, timeout=self.timeout)
            if r.status_code == 403 and "rate limit" in r.text.lower():
                raise RuntimeError("Rate limit during fetching languages.")
            r.raise_for_status()
            return r.json()
        except requests.exceptions.Timeout as e:
            raise RuntimeError("Timeout during  fetching languages.") from e
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response else "unknown"
            raise RuntimeError(f"HTTP error {status} during we are fetching languages.") from e
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Network issue during fetching languages: {e}") from e
