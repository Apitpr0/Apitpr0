import json, os, re, urllib.request
import xml.etree.ElementTree as ET

USER = "Apitpr0"
FEED = os.environ.get("FEED_URL", "")  # RSS blog kau (pilihan)

def get(url):
    headers = {"User-Agent": USER}
    token = os.environ.get("GH_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read()

def api(path):
    return json.loads(get("https://api.github.com" + path))

def repo_line(r):
    desc = f" - {r['description']}" if r.get("description") else ""
    return f"- [{r['full_name']}]({r['html_url']}){desc}"

def fill(text, name, lines):
    body = "\n".join(lines) or "_Belum ada lagi._"
    block = f"<!--{name}:START-->\n{body}\n<!--{name}:END-->"
    return re.sub(f"<!--{name}:START-->.*?<!--{name}:END-->", lambda m: block, text, flags=re.S)

text = open("README.md", encoding="utf-8").read()

repos = [r for r in api(f"/users/{USER}/repos?sort=pushed&per_page=30")
         if not r["fork"] and r["name"].lower() != USER.lower()]
text = fill(text, "REPOS", [repo_line(r) for r in repos[:5]])

prs = api(f"/search/issues?q=type:pr+author:{USER}+is:public&sort=created&per_page=5")["items"]
text = fill(text, "PRS", [f"- [{p['title'].replace('[', '(').replace(']', ')')}]({p['html_url']})" for p in prs])

text = fill(text, "STARS", [repo_line(r) for r in api(f"/users/{USER}/starred?per_page=5")])

if FEED:
    items = ET.fromstring(get(FEED)).findall("./channel/item")[:5]
    text = fill(text, "BLOG", [f"- [{i.findtext('title')}]({i.findtext('link')})" for i in items])

open("README.md", "w", encoding="utf-8").write(text)
