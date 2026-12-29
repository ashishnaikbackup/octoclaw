import os
import requests

API = "https://api.github.com"
REPO = os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def _headers():
    return {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _request(method, path, **kwargs):
    url = path if path.startswith("http") else API + path
    r = requests.request(method, url, headers=_headers(), timeout=60, **kwargs)
    if r.status_code >= 400:
        raise RuntimeError(f"GitHub API {method} {path} -> {r.status_code}: {r.text[:400]}")
    return r.json() if r.text.strip() else {}


def create_issue(title, body, labels=None):
    return _request(
        "POST",
        f"/repos/{REPO}/issues",
        json={"title": title, "body": body, "labels": labels or []},
    )


def comment(number, body):
    return _request("POST", f"/repos/{REPO}/issues/{number}/comments", json={"body": body})


def list_issues(state="open"):
    items = _request("GET", f"/repos/{REPO}/issues", params={"state": state, "per_page": 30})
    return [i for i in items if "pull_request" not in i]


def search_issues(q):
    data = _request("GET", "/search/issues", params={"q": f"repo:{REPO} {q}", "per_page": 10})
    return data.get("items", [])


def find_issue(title):
    for item in search_issues(f'is:issue in:title "{title}"'):
        if item.get("title") == title:
            return item
    return None


def graphql(query, variables=None):
    r = requests.post(
        API + "/graphql",
        headers=_headers(),
        json={"query": query, "variables": variables or {}},
        timeout=60,
    )
    if r.status_code >= 400:
        raise RuntimeError(f"GraphQL {r.status_code}: {r.text[:300]}")
    data = r.json()
    if data.get("errors"):
        raise RuntimeError("GraphQL errors: " + str(data["errors"])[:300])
    return data.get("data") or {}
