import types
import requests
from  github_client import GitHubApiclient

def _fake_resp(status=200, data=None, text=""):
   
    class R:
        def __init__(self):
            self.status_code = status
            self._data = data or {}
            self.text = text
            self.headers = {}
        def json(self):
            return self._data
        def raise_for_status(self):
            if self.status_code >= 400:
                err = requests.exceptions.HTTPError(f"{self.status_code} error")
               
                err.response = types.SimpleNamespace(status_code=self.status_code, text=self.text)
                raise err
    return R()

def test_get_repo_success(monkeypatch):
    client = GitHubApiclient()
    def fake_get(url, timeout):
        assert "/repos/pallets/flask" in url
        return _fake_resp(200, {"full_name": "pallets/flask", "stargazers_count": 1})
    monkeypatch.setattr(client.session, "get", fake_get)
    data = client.get_repo("pallets", "flask")
    assert data["full_name"] == "pallets/flask"

def test_get_repo_404_raises_runtime(monkeypatch):
    client = GitHubApiclient()
    def fake_get(url, timeout):
        return _fake_resp(404, {}, "Not Found")
    monkeypatch.setattr(client.session, "get", fake_get)
    try:
        client.get_repo("nope", "nope")
        assert False, "Expected RuntimeError for HTTP 404"
    except RuntimeError as e:
        assert "HTTP error 404" in str(e)

def test_get_repo_timeout_converted(monkeypatch):
    client = GitHubApiclient()
    def fake_get(url, timeout):
        raise requests.exceptions.Timeout("too slow")
    monkeypatch.setattr(client.session, "get", fake_get)
    try:
        client.get_repo("p", "r")
        assert False, "Expected RuntimeError on timeout"
    except RuntimeError as e:
        assert "timed out" in str(e).lower()
