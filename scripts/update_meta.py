#!/usr/bin/env python3
"""Write meta.json (stars + latest release of every project in index.html) so visitors don't each call the GitHub API.
Run by .github/workflows/meta.yml; set GITHUB_TOKEN for a higher rate limit."""
import json, os, re, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, "meta.json")


def gh(path):
    head = {"Accept": "application/vnd.github+json", "User-Agent": "site-meta"}
    if os.environ.get("GITHUB_TOKEN"):
        head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.github.com/repos/aningako/" + path, headers=head), timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:      # no release yet
            return None
        raise                  # rate limit / outage: keep the old file


repos = re.findall(r'\{repo:"([\w.-]+)"', open(os.path.join(ROOT, "index.html"), encoding="utf-8").read())
data = {}
for r in repos:
    info, rel = gh(r), gh(r + "/releases/latest")
    if not info:
        continue
    data[r] = {"stars": info["stargazers_count"]}
    if rel:
        data[r].update(tag=rel["tag_name"], url=rel["html_url"])
try:
    old = json.load(open(FILE))
except (OSError, ValueError):
    old = {}
now = int(time.time() * 1000)
# rewrite when something changed, or every 2 days so the page knows the file is still maintained
if old.get("data") != data or now - old.get("t", 0) > 2 * 864e5:
    json.dump({"t": now, "data": data}, open(FILE, "w"), indent=1)
    print("updated", len(data), "projects")
else:
    print("no change")
