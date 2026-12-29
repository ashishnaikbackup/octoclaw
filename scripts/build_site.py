import html
import json
import os
import re
import shutil
import urllib.request

SRC = "site"
OUT = "_site"
PRODUCTS = "revenue/products"
DRAFTS = "content/drafts"
SKILLS = "skills"

try:
    import markdown as md_lib
except ImportError:
    md_lib = None


def esc(x):
    return html.escape(str(x or ""))


def md_to_html(text):
    if md_lib is not None:
        return md_lib.markdown(text, extensions=["extra"])
    return "<pre>" + html.escape(text) + "</pre>"


def read(path, default=""):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def parse_front_matter(text):
    meta, body = {}, text.strip()
    if body.startswith("---"):
        parts = body.split("---", 2)
        if len(parts) == 3:
            _, fm, body = parts
            for line in fm.strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            body = body.strip()
    return meta, body


FAVICON = """<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 32 32\"><rect width=\"32\" height=\"32\" rx=\"7\" fill=\"#ffffff\"/><path d=\"M8 21c0-7 3.6-11 8-11s8 4 8 11\" stroke=\"#15803d\" stroke-width=\"3\" fill=\"none\" stroke-linecap=\"round\"/><circle cx=\"12\" cy=\"23\" r=\"2\" fill=\"#15803d\"/><circle cx=\"20\" cy=\"23\" r=\"2\" fill=\"#15803d\"/></svg>
"""

CSS = """
:root { --bg:#ffffff; --panel:#fafafa; --line:#e5e7eb; --text:#111827; --muted:#6b7280; --accent:#15803d; --link:#2563eb; }
* { box-sizing:border-box; }
html { -webkit-text-size-adjust:100%; }
body { margin:0; background:var(--bg); color:var(--text); font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
a { color:var(--link); text-decoration:none; }
a:hover { text-decoration:underline; }
.wrap { max-width:820px; margin:0 auto; padding:48px 24px 80px; }
nav { display:flex; flex-wrap:wrap; gap:16px; align-items:center; padding:14px 24px; border-bottom:1px solid var(--line); background:#fff; position:sticky; top:0; z-index:5; }
nav .brand { font-weight:600; color:var(--text); text-decoration:none; margin-right:8px; }
nav .brand::before { content:""; display:inline-block; width:8px; height:8px; border-radius:2px; background:var(--accent); margin-right:8px; }
nav a { text-decoration:none; color:var(--muted); font-size:14px; }
nav a:hover { color:var(--text); text-decoration:none; }
nav a.on { color:var(--text); font-weight:600; }
h1 { font-size:clamp(26px,5vw,38px); line-height:1.15; margin:8px 0 12px; letter-spacing:-.02em; font-weight:650; }
h2 { font-size:19px; margin:40px 0 12px; letter-spacing:-.01em; font-weight:600; }
h3 { font-size:16px; margin:0 0 6px; font-weight:600; }
p { margin:0 0 12px; }
.eyebrow { color:var(--muted); text-transform:uppercase; letter-spacing:.08em; font-size:11px; font-weight:600; margin:0; }
.lede { color:var(--muted); font-size:18px; max-width:620px; }
.muted { color:var(--muted); }
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; padding:0; list-style:none; margin:0; }
.card { background:#fff; border:1px solid var(--line); border-radius:10px; padding:16px; }
.card p { color:var(--muted); font-size:14px; margin:0 0 10px; }
.stat { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:16px; }
.stat .label { color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.08em; }
.stat .value { font-size:28px; font-weight:650; margin-top:4px; }
.stat .note { color:var(--muted); font-size:13px; }
.bar { height:6px; background:#eef0f3; border-radius:99px; overflow:hidden; margin:10px 0 4px; }
.bar > span { display:block; height:100%; background:var(--accent); }
.btn, .buy { display:inline-block; margin-top:14px; padding:9px 16px; border-radius:8px; background:var(--text); color:#fff; font-weight:600; font-size:15px; text-decoration:none; }
.btn:hover, .buy:hover { text-decoration:none; opacity:.85; }
.card .buy { font-size:14px; padding:6px 12px; margin:0; }
.soon { color:var(--muted); font-size:14px; }
ul.list { list-style:none; padding:0; margin:0; }
ul.list li { border-bottom:1px solid var(--line); padding:10px 0; font-size:15px; }
ul.list li:last-child { border-bottom:0; }
.mono { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:13px; color:var(--muted); }
.chart { display:flex; align-items:flex-end; gap:6px; height:110px; margin:14px 0 4px; }
.chart .b { flex:1; display:flex; flex-direction:column; justify-content:flex-end; align-items:center; gap:4px; height:100%; }
.chart .b span { display:block; width:100%; background:var(--accent); border-radius:3px 3px 0 0; min-height:3px; }
.chart .b em { font-style:normal; font-size:10px; color:var(--muted); }
.streaks { display:flex; gap:5px; flex-wrap:wrap; margin:10px 0 6px; }
.streaks i { width:16px; height:16px; border-radius:4px; background:#eef0f3; display:block; }
.streaks i.on { background:var(--accent); }
.mini { display:flex; align-items:center; gap:12px; font-size:14px; margin:8px 0; }
.mini .label { flex:0 0 150px; color:var(--muted); }
.mini .bar { flex:1; margin:0; }
.mini b { flex:0 0 70px; text-align:right; font-weight:600; }
.next { font-size:14px; color:var(--muted); }
.ask { display:flex; gap:8px; max-width:820px; margin:0 auto; padding:12px 24px 0; }
.ask input { margin:0; flex:1; min-width:0; }
.ask button { border:0; border-radius:8px; background:var(--text); color:#fff; font:inherit; font-weight:600; font-size:14px; padding:0 16px; cursor:pointer; }
.ask button:hover { opacity:.85; }
.thread { display:flex; flex-direction:column; gap:10px; margin:14px 0; }
.turn { border:1px solid var(--line); border-radius:10px; padding:12px 14px; font-size:15px; }
.turn.you { background:var(--panel); }
.turn.bot { background:#f6fbf7; border-color:#d7ecd9; }
.turn .who { font-size:11px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); margin-bottom:4px; }
.turn p { margin:0 0 8px; }
.turn p:last-child { margin-bottom:0; }
.pill { display:inline-block; padding:3px 10px; border-radius:99px; background:#f1f5f9; color:var(--muted); font-size:13px; margin:0 0 10px; }
.move { background:#f6fbf7; border:1px solid #d7ecd9; border-radius:10px; padding:18px 20px; margin:14px 0; }
.move p:last-child { margin-bottom:0; }
input, textarea { width:100%; background:#fff; border:1px solid var(--line); color:var(--text); border-radius:8px; padding:10px 12px; font:inherit; font-size:15px; margin:0 0 10px; }
textarea { resize:vertical; min-height:88px; }
input:focus, textarea:focus { outline:2px solid #bfdbfe; outline-offset:1px; border-color:#93c5fd; }
button.btn { border:0; cursor:pointer; font:inherit; font-weight:600; }
.card .btn { margin:0; padding:8px 14px; font-size:14px; }
article.doc { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:24px; margin:18px 0; }
article.doc h1 { font-size:26px; }
article.doc pre { background:#fff; border:1px solid var(--line); padding:14px; border-radius:8px; overflow:auto; }
article.doc code { background:#fff; border:1px solid var(--line); padding:1px 5px; border-radius:4px; font-size:14px; }
article.doc table { border-collapse:collapse; width:100%; font-size:14px; }
article.doc th, article.doc td { border:1px solid var(--line); padding:6px 10px; text-align:left; }
footer { margin-top:80px; padding-top:22px; border-top:1px solid var(--line); color:var(--muted); font-size:14px; }
@media (hover:hover) {
  .card { transition:border-color .15s ease; }
  .card:hover { border-color:#cbd5e1; }
}
@media (prefers-reduced-motion:reduce) { * { transition:none !important; } }
@media (max-width:640px) {
  .wrap { padding:20px 16px 56px; }
  .ask { padding:8px 16px 0; }
  h1 { font-size:26px; }
  h2 { font-size:18px; margin:30px 0 10px; }
  .lede { font-size:16px; }
  nav { flex-wrap:nowrap; overflow-x:auto; gap:16px; padding:10px 16px; -webkit-overflow-scrolling:touch; scrollbar-width:none; }
  nav::-webkit-scrollbar { display:none; }
  nav a { white-space:nowrap; flex:0 0 auto; }
  .grid { grid-template-columns:1fr; gap:10px; }
  .stat .value { font-size:24px; }
  .card { padding:14px; }
  article.doc { padding:16px; }
  .chart { height:84px; }
  input, textarea { font-size:16px; }
}
"""

ASK_SCRIPT = """
<script>
function askOctoClaw() {
  var el = document.getElementById("ask");
  var t = (el && el.value || "").trim();
  if (!t) return false;
  var url = "__REPO__" + "/issues/new?title=" + encodeURIComponent(t.split("\\n")[0].slice(0, 80))
    + "&body=" + encodeURIComponent(t) + "&labels=task";
  window.open(url, "_blank");
  el.value = "";
  return false;
}
</script>
"""

NAV = [
    ("index.html", "Home"),
    ("dashboard.html", "Dashboard"),
    ("content.html", "Content"),
    ("revenue.html", "Revenue"),
    ("brain.html", "Brain"),
    ("products.html", "Products"),
    ("chat.html", "Chat"),
    ("control.html", "Control"),
]


def page(title, body, active="", repo_url="#", base=""):
    links = "".join(
        f'<a class="{"on" if name == active else ""}" href="{base}{name}">{label}</a>'
        for name, label in NAV
    )
    ask_script = ASK_SCRIPT.replace("__REPO__", esc(repo_url))
    inline_css = " ".join(CSS.split())
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#ffffff">
<meta name="description" content="OctoClaw — a personal AI agent that lives in GitHub: daily brief, content drafts, lead radar, self-improvement and a revenue ledger.">
<title>{esc(title)} — OctoClaw</title>
<link rel="icon" href="{base}assets/favicon.svg">
<style>{inline_css}</style>
</head>
<body>
<nav><a class="brand" href="{base}index.html">OctoClaw</a>{links}<a href="{esc(repo_url)}">GitHub</a></nav>
<form class="ask" onsubmit="return askOctoClaw()">
<input id="ask" placeholder="Ask OctoClaw — a task, or /income 499 gumroad, or /topic ..." aria-label="Ask OctoClaw">
<button type="submit">Send</button>
</form>
<main class="wrap">
{body}
<footer><p>Running on <a href="{esc(repo_url)}">OctoClaw</a>. Free tiers only. Built {esc(now())}.</p></footer>
</main>
{ask_script}
</body>
</html>
"""


def now():
    from datetime import datetime, timezone, timedelta

    return datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y, %H:%M IST")


def ist_today():
    from datetime import datetime, timezone, timedelta

    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


def money(x, cur="INR"):
    return f"{cur} {float(x):,.0f}"


def stat(label, value, note=""):
    return (
        '<div class="stat">'
        f'<div class="label">{esc(label)}</div>'
        f'<div class="value">{esc(value)}</div>'
        f'<div class="note">{esc(note)}</div>'
        "</div>"
    )


# ---------------------------------------------------------------- data


def load_products():
    out = []
    if not os.path.isdir(PRODUCTS):
        return out
    for name in sorted(os.listdir(PRODUCTS)):
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        meta, body = parse_front_matter(read(os.path.join(PRODUCTS, name)))
        out.append({"slug": name[:-3], "meta": meta, "body": body})
    return out


def load_drafts():
    out = []
    if not os.path.isdir(DRAFTS):
        return out
    for name in sorted(os.listdir(DRAFTS), reverse=True):
        if not name.endswith(".md"):
            continue
        meta, body = parse_front_matter(read(os.path.join(DRAFTS, name)))
        out.append({"slug": name[:-3], "meta": meta, "body": body})
    return out


def load_skills():
    out = []
    if not os.path.isdir(SKILLS):
        return out
    for name in sorted(os.listdir(SKILLS)):
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        text = read(os.path.join(SKILLS, name)).strip()
        first = next((l.strip().lstrip("#").strip() for l in text.splitlines() if l.strip()), name)
        out.append({"slug": name[:-3], "title": first, "body": text})
    return out


def load_log():
    lines = [l[2:].strip() for l in read("brain/LOG.md").splitlines() if l.startswith("- ")]
    return list(reversed(lines))


def fetch_issues():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return []
    try:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/issues?state=open&per_page=12",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "octoclaw",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            items = json.loads(r.read().decode())
        return [i for i in items if "pull_request" not in i]
    except Exception:
        return []


def fetch_latest_issue(label):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return None
    try:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/issues?state=all&labels={label}&per_page=1",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "octoclaw",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            items = json.loads(r.read().decode())
        return items[0] if items else None
    except Exception:
        return None


def fetch_latest_comment(number):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo or not number:
        return ""
    try:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/issues/{number}/comments?per_page=100",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "octoclaw",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            items = json.loads(r.read().decode())
        return items[-1]["body"] if items else ""
    except Exception:
        return ""


def section(text, heading):
    m = re.search(r"^## " + re.escape(heading) + r"\s*\n+(.*?)(?=\n## |\n---|\Z)", text or "", re.S | re.M)
    return m.group(1).strip() if m else ""


def bar_chart(rows, key):
    if not rows:
        return ""
    values = [float(r.get(key, 0) or 0) for r in rows]
    top = max(values) or 1
    bars = "".join(
        f'<div class="b" title="{esc(r.get("date", ""))}: {v:g}"><span style="height:{max(3, int(v / top * 100))}%"></span>'
        f'<em>{esc(str(r.get("date", ""))[5:])}</em></div>'
        for r, v in zip(rows, values)
    )
    return f'<div class="chart">{bars}</div>'


def load_state():
    state = read_json("brain/state.json", {})
    ledger = read_json("revenue/ledger.json", {"entries": [], "goal_monthly": 0, "currency": "INR"})
    entries = ledger.get("entries", [])
    month = now()[3:11]  # not used for maths; kept simple below
    from datetime import datetime, timezone, timedelta

    ym = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m")
    total = sum(float(e.get("amount", 0)) for e in entries)
    this_month = sum(float(e.get("amount", 0)) for e in entries if str(e.get("date", "")).startswith(ym))
    goal = float(ledger.get("goal_monthly", 0) or 0)
    return {
        "state": state,
        "entries": entries,
        "total": total,
        "this_month": this_month,
        "goal": goal,
        "currency": ledger.get("currency", "INR"),
    }


# ---------------------------------------------------------------- pages


def build_home(repo_url):
    return page(
        "an AI agent that lives in GitHub",
        """
<header>
<p class="eyebrow">A personal AI agent that lives in GitHub</p>
<h1>It shows up at 8am, every day, without a laptop.</h1>
<p class="lede">No installs. No server. No subscription. GitHub Actions is the machine, Issues is the chat, the repo is the brain.</p>
<p><a class="btn" href="dashboard.html">Open the live dashboard</a></p>
</header>

<section>
<h2>What it does on its own</h2>
<ul class="grid">
<li class="card"><h3>Morning brief</h3><p>08:00 IST every day: money so far, open loops, today's one move.</p></li>
<li class="card"><h3>Content drafts</h3><p>One piece a day — article, three short posts, a LinkedIn post — in your voice.</p></li>
<li class="card"><h3>Lead radar</h3><p>Scans Hacker News for fresh paid work that fits your skills, and drafts the reply.</p></li>
<li class="card"><h3>Self-improvement</h3><p>Every Sunday it reads its own log and writes new rules for next week.</p></li>
</ul>
</section>

<section>
<h2>Look inside</h2>
<ul class="grid">
<li class="card"><h3><a href="dashboard.html">Dashboard</a></h3><p>Day count, streak, money, open loops, recent activity.</p></li>
<li class="card"><h3><a href="content.html">Content</a></h3><p>Every draft it has written, rendered.</p></li>
<li class="card"><h3><a href="revenue.html">Revenue</a></h3><p>Ledger, goal progress, the playbook.</p></li>
<li class="card"><h3><a href="brain.html">Brain</a></h3><p>SOUL, USER, RULES, MEMORY, GOALS — what it knows and has learned.</p></li>
<li class="card"><h3><a href="control.html">Control</a></h3><p>Send a command, log a sale, add a topic, edit the brain — from the page.</p></li>
</ul>
</section>
""",
        "index.html",
        repo_url,
    )


def build_dashboard(repo_url, products):
    d = load_state()
    st = d["state"]
    day = int(st.get("runs", 0)) or 0
    streak = int(st.get("streak", 0)) or 0
    pct = int(round(d["this_month"] / d["goal"] * 100)) if d["goal"] else 0
    pct = max(0, min(100, pct))

    metrics = read_json("brain/metrics.json", [])
    if not isinstance(metrics, list):
        metrics = []
    metrics = metrics[-7:]

    brief = fetch_latest_issue("brief")
    brief_text = ""
    if brief:
        brief_text = fetch_latest_comment(brief.get("number")) or brief.get("body", "")
    move = section(brief_text, "Today's one move")
    move_html = (
        f'<div class="move"><p class="eyebrow">Today\'s one move</p>{md_to_html(move)}'
        f'<p class="mono">from <a href="{esc(brief.get("html_url", "#"))}">issue #{brief.get("number")}</a></p></div>'
        if move
        else ""
    )

    chart_html = ""
    if metrics:
        chart_html = (
            "<h2>Drafts per day</h2>"
            + bar_chart(metrics, "drafts")
            + "<p class=\"muted\">One bar per day the agent ran. Taller means more drafts in the folder.</p>"
            + "<h2>Revenue per day</h2>"
            + bar_chart(metrics, "revenue_total")
            + "<p class=\"muted\">All-time ledger total at the end of each day.</p>"
        )

    from datetime import timedelta

    dates = {str(r.get("date")) for r in metrics}
    today = ist_today()
    cells = "".join(
        f'<i class="{"on" if (today - timedelta(days=n)).isoformat() in dates else ""}" '
        f'title="{(today - timedelta(days=n)).isoformat()}"></i>'
        for n in range(13, -1, -1)
    )
    streak_html = f'<div class="streaks">{cells}</div><p class="muted">Last 14 days — a green square is a day the agent ran.</p>'

    queue_text = read("content/queue.md")
    q_done = queue_text.count("- [x]")
    q_todo = queue_text.count("- [ ]")
    q_total = q_done + q_todo
    q_pct = int(round(q_done / q_total * 100)) if q_total else 0
    rules_count = sum(1 for l in read("brain/RULES.md").splitlines() if l.strip().startswith("- "))
    skills_count = len(load_skills())
    drafts_count = len(load_drafts())
    ledger_entries = len(d["entries"])

    mini_html = (
        f'<div class="mini"><span class="label">Content queue</span><div class="bar"><span style="width:{q_pct}%"></span></div>'
        f'<b>{q_done}/{q_total}</b></div>'
        f'<div class="mini"><span class="label">Goal this month</span><div class="bar"><span style="width:{pct}%"></span></div>'
        f'<b>{pct}%</b></div>'
        f'<div class="mini"><span class="label">Drafts written</span><b>{drafts_count}</b></div>'
        f'<div class="mini"><span class="label">Rules it learned</span><b>{rules_count}</b></div>'
        f'<div class="mini"><span class="label">Skills it wrote</span><b>{skills_count}</b></div>'
        f'<div class="mini"><span class="label">Ledger entries</span><b>{ledger_entries}</b></div>'
    )

    thread = read("brain/THREAD.md").strip()
    thread_html = ""
    if thread:
        blocks = ["## " + b for b in thread.split("\n## ") if b.strip()]
        thread_html = "".join(
            f'<article class="doc">{md_to_html(b)}</article>' for b in blocks[-4:][::-1]
        )
    else:
        thread_html = '<p class="muted">No conversations yet. Use the prompt bar above — it opens an issue, the agent replies there and the exchange is copied here.</p>'

    issues = fetch_issues()
    loops = "".join(
        f'<li><a href="{esc(i["html_url"])}">#{i["number"]} {esc(i["title"])}</a> '
        f'<span class="mono">{esc(str(i.get("created_at", ""))[:10])}</span></li>'
        for i in issues
    ) or '<li class="muted">No open issues.</li>'

    log = load_log()[:6]
    log_html = "".join(f'<li class="mono">{esc(l)}</li>' for l in log) or '<li class="muted">Nothing logged yet.</li>'

    drafts = load_drafts()[:4]
    drafts_html = "".join(
        f'<li><a href="content.html#{esc(p["slug"])}">{esc(p["meta"].get("title") or p["slug"])}</a> '
        f'<span class="mono">{esc(p["meta"].get("date", ""))}</span></li>'
        for p in drafts
    ) or '<li class="muted">No drafts yet.</li>'

    skills = load_skills()
    skills_html = "".join(f'<li><b>{esc(s["slug"])}</b> — <span class="muted">{esc(s["title"])}</span></li>' for s in skills)
    skills_html = skills_html or '<li class="muted">No skills yet. Comment <code>/skill name: how-to</code> on an issue.</li>'

    rules = read("brain/RULES.md").split("## Learned rules")[-1].strip()
    rules_html = md_to_html(rules) if rules else "<p class='muted'>Nothing learned yet.</p>"

    mem_lines = [l for l in read("brain/MEMORY.md").splitlines() if l.startswith("- ")][-6:]
    mem_html = "".join(f'<li class="mono">{esc(l[2:])}</li>' for l in mem_lines) or "<li class='muted'>Empty.</li>"

    body = f"""
<p class="eyebrow">Live from the repo</p>
<h1>Dashboard</h1>
<p><span class="pill">Day {day} · streak {streak}d · {money(d["this_month"], d["currency"])} this month</span></p>
<p class="lede">Every number here is read from the repository at build time — state.json, the ledger, the log, the brain files and the open issues.</p>

{move_html}

<div class="grid">
{stat("Day", str(day), "runs since the first one")}
{stat("Streak", f"{streak}d", "days in a row it showed up")}
{stat("This month", money(d["this_month"], d["currency"]), f"of a {money(d["goal"], d["currency"])} goal")}
{stat("All time", money(d["total"], d["currency"]), f"{len(d["entries"])} ledger entries")}
</div>

<h2>At a glance</h2>
{mini_html}

<h2>Did it show up?</h2>
{streak_html}

<h2>Next runs</h2>
<ul class="list next">
<li>Daily 08:00 IST — brief, content draft, lead radar, reflect</li>
<li>Sunday 08:30 IST — self-improvement rules and the revenue report</li>
<li>Any issue comment — a reply within a minute or two</li>
</ul>
<p class="muted"><a href="control.html">Open Control</a> to send a command, log a sale or edit the brain.</p>

{chart_html}

<h2>Last conversations</h2>
{thread_html}

<h2>Open loops</h2>
<ul class="list">{loops}</ul>

<h2>Recent activity</h2>
<ul class="list">{log_html}</ul>

<h2>Latest drafts</h2>
<ul class="list">{drafts_html}</ul>

<h2>Skills it wrote for itself</h2>
<ul class="list">{skills_html}</ul>

<h2>What it has learned</h2>
<article class="doc">{rules_html}</article>

<h2>Memory — the last 8 lines</h2>
<ul class="list">{mem_html}</ul>
"""
    return page("Dashboard", body, "dashboard.html", repo_url)


def build_content(repo_url):
    drafts = load_drafts()
    if not drafts:
        inner = '<p class="muted">No drafts yet. The daily run writes one every morning.</p>'
    else:
        inner = "".join(
            f'<article class="doc" id="{esc(p["slug"])}">'
            f'<p class="mono">{esc(p["meta"].get("date", ""))} · draft</p>'
            + md_to_html(p["body"])
            + "</article>"
            for p in drafts
        )
    body = f"""
<p class="eyebrow">Written by the agent</p>
<h1>Content</h1>
<p class="lede">{len(drafts)} drafts. Each one is an article plus three short posts and a LinkedIn post — copy it out, edit it, post it.</p>
{inner}
"""
    return page("Content", body, "content.html", repo_url)


CHANNELS = [
    ("A small paid product", "₹99–₹999", "You paste a checkout link into a file in revenue/products/. The agent writes the product page, the launch posts and the content that points at it."),
    ("Services", "₹1,000–₹10,000 a job", "Every morning the agent scans Hacker News for paid work that fits your skills and drafts the reply. You send it."),
    ("Affiliate", "a cut per sale", "You add your referral link to brain/USER.md. The agent weaves the tool into drafts where it genuinely fits."),
    ("Newsletter + sponsor", "one slot a month", "The agent turns the daily draft into an issue. A sponsor slot becomes real at 200+ subscribers."),
]


def build_revenue(repo_url):
    d = load_state()
    pct = int(round(d["this_month"] / d["goal"] * 100)) if d["goal"] else 0
    rows = "".join(
        f'<li><span class="mono">{esc(str(e.get("date", "")))}</span> — '
        f'<b>{money(e.get("amount", 0), d["currency"])}</b> — {esc(e.get("source", ""))}'
        f'{(" — " + esc(e.get("note"))) if e.get("note") else ""}</li>'
        for e in reversed(d["entries"])
    ) or '<li class="muted">No entries yet. When money lands, comment <code>/income 499 gumroad</code>.</li>'

    report = read("revenue/REPORT.md").strip()
    report_html = md_to_html(report) if report else "<p class='muted'>The first weekly report is written on Sunday.</p>"
    playbook = read("revenue/PLAYBOOK.md").strip()

    body = f"""
<p class="eyebrow">The ledger</p>
<h1>Revenue</h1>
<div class="grid">
{stat("This month", money(d["this_month"], d["currency"]), f"goal {money(d["goal"], d["currency"])}")}
{stat("All time", money(d["total"], d["currency"]), f"{len(d["entries"])} entries")}
{stat("Goal reached", f"{pct}%", "this month")}
</div>

<h2>How the money comes in</h2>
<div class="grid">
{"".join(f'<article class="card"><h3>{esc(t)}</h3><p class="pill">{esc(v)}</p><p>{esc(d)}</p></article>' for t, v, d in CHANNELS)}
</div>
<p class="muted">The agent drafts; you send, post or pay. Nothing goes out without you.</p>

<h2>Entries</h2>
<ul class="list">{rows}</ul>

<h2>Last weekly report</h2>
<article class="doc">{report_html}</article>

<h2>The playbook</h2>
<article class="doc">{md_to_html(playbook) if playbook else ""}</article>
"""
    return page("Revenue", body, "revenue.html", repo_url)


def build_brain(repo_url):
    parts = []
    for name, title in (
        ("SOUL.md", "SOUL — who it is"),
        ("USER.md", "USER — who it works for"),
        ("GOALS.md", "GOALS — the scoreboard"),
        ("RULES.md", "RULES — what it has learned"),
        ("MEMORY.md", "MEMORY — what happened"),
    ):
        text = read(os.path.join("brain", name)).strip()
        if text:
            parts.append(f'<h2>{esc(title)}</h2><article class="doc">{md_to_html(text)}</article>')

    skills = load_skills()
    if skills:
        parts.append("<h2>Skills</h2>")
        for s in skills:
            parts.append(f'<article class="doc"><h3>{esc(s["slug"])}</h3>{md_to_html(s["body"])}</article>')

    body = f"""
<p class="eyebrow">The files it reads every run</p>
<h1>Brain</h1>
<p class="lede">Plain markdown in the repo. Edit any of it — the agent reads these files before every task.</p>
{"".join(parts)}
"""
    return page("Brain", body, "brain.html", repo_url)


def product_card(p):
    meta = p["meta"]
    title = esc(meta.get("title") or p["slug"])
    summary = esc(meta.get("summary", ""))
    price = esc(meta.get("price", ""))
    url = meta.get("url", "")
    if url:
        action = f'<a class="buy" href="{esc(url)}">{price or "Buy"}</a>'
    else:
        action = '<span class="soon">Coming soon</span>'
    return (
        '<article class="card">'
        f'<h3><a href="products/{p["slug"]}.html">{title}</a></h3>'
        f"<p>{summary}</p>"
        f"{action}"
        "</article>"
    )


CONTROL_BODY = """
<p class="eyebrow">Do it from the page</p>
<h1>Control</h1>
<p class="lede">GitHub Pages is static, so every button here opens a prefilled GitHub issue on your repo. You press <b>Submit</b> and the agent answers within a minute. Nothing is stored anywhere else.</p>

<h2>Say something to OctoClaw</h2>
<div class="card">
<textarea id="say" rows="3" placeholder="Ask anything, or give it a job..."></textarea>
<button class="btn" onclick="say()">Send as an issue</button>
</div>

<h2>Quick commands</h2>
<div class="grid">
<div class="card"><h3>/income</h3><p>Log a sale into the ledger.</p><input id="inc-amt" type="number" placeholder="499"><input id="inc-src" placeholder="gumroad starter kit"><button class="btn" onclick="income()">Log it</button></div>
<div class="card"><h3>/goal</h3><p>Set this month's target.</p><input id="goal-amt" type="number" placeholder="20000"><button class="btn" onclick="goal()">Set goal</button></div>
<div class="card"><h3>/rule</h3><p>A lesson it must never forget.</p><input id="rule-txt" placeholder="Never pitch before 9am IST"><button class="btn" onclick="rule()">Save rule</button></div>
<div class="card"><h3>/remember</h3><p>A fact about you or the work.</p><input id="mem-txt" placeholder="I shipped the kit on Gumroad"><button class="btn" onclick="remember()">Remember</button></div>
<div class="card"><h3>/skill</h3><p>A procedure it can reuse.</p><input id="skill-name" placeholder="cold-outreach"><input id="skill-txt" placeholder="Three sentences, one question"><button class="btn" onclick="skill()">Save skill</button></div>
<div class="card"><h3>/topic</h3><p>Add to the content queue.</p><input id="topic-txt" placeholder="What I learned this week"><button class="btn" onclick="topic()">Queue it</button></div>
</div>

<h2>Edit the files it reads</h2>
<ul class="list">
<li><a href="__REPO__/edit/main/brain/USER.md">brain/USER.md</a> — who it works for</li>
<li><a href="__REPO__/edit/main/brain/GOALS.md">brain/GOALS.md</a> — the scoreboard</li>
<li><a href="__REPO__/edit/main/brain/RULES.md">brain/RULES.md</a> — what it has learned</li>
<li><a href="__REPO__/edit/main/revenue/ledger.json">revenue/ledger.json</a> — the ledger and the goal</li>
<li><a href="__REPO__/edit/main/revenue/products/agent-starter-kit.md">revenue/products/agent-starter-kit.md</a> — the product and its checkout link</li>
<li><a href="__REPO__/edit/main/content/queue.md">content/queue.md</a> — the content queue</li>
</ul>

<h2>Run something now</h2>
<ul class="list">
<li><a href="__REPO__/actions/workflows/daily.yml">daily</a> — brief, content, lead radar, reflect</li>
<li><a href="__REPO__/actions/workflows/improve.yml">self-improve</a> — read its log, write rules, revenue report</li>
<li><a href="__REPO__/actions/workflows/publish.yml">publish</a> — rebuild this site</li>
<li><a href="__REPO__/actions">all runs</a></li>
</ul>

<script>
const REPO = "__REPO__";
function openIssue(title, body, labels) {
  const url = REPO + "/issues/new?title=" + encodeURIComponent(title.slice(0, 90))
    + "&body=" + encodeURIComponent(body)
    + "&labels=" + encodeURIComponent(labels || "task");
  window.open(url, "_blank");
}
function v(id) { const e = document.getElementById(id); return e ? (e.value || "").trim() : ""; }
function say() { const t = v("say"); if (t) openIssue(t.split("\\n")[0].slice(0, 70), t, "task"); }
function cmd(text) { if (text) openIssue(text, text, "task"); }
function income() { const a = v("inc-amt"); if (a) cmd("/income " + a + " " + (v("inc-src") || "unspecified")); }
function goal() { const a = v("goal-amt"); if (a) cmd("/goal " + a); }
function rule() { const t = v("rule-txt"); if (t) cmd("/rule " + t); }
function remember() { const t = v("mem-txt"); if (t) cmd("/remember " + t); }
function skill() { const n = v("skill-name"); const t = v("skill-txt"); if (n && t) cmd("/skill " + n + ": " + t); }
function topic() { const t = v("topic-txt"); if (t) cmd("/topic " + t); }
</script>
"""


def build_control(repo_url):
    return page("Control", CONTROL_BODY.replace("__REPO__", repo_url), "control.html", repo_url)


CHAT_BODY = r"""
<p class="eyebrow">Talk to it here</p>
<h1>Chat</h1>
<p class="lede">Type, send, read the reply on this page. The page writes to your repo's Issues with a token that lives only in this browser.</p>

<div id="connect" class="card" style="display:none">
<h3>Connect this browser once</h3>
<p>GitHub Pages is static, so the page needs a key of yours to post for you. Make a fine-grained token: open <a href="https://github.com/settings/personal-access-tokens/new" target="_blank">github.com/settings/personal-access-tokens/new</a>, pick <b>Only select repositories</b> → <b>__SLUG__</b>, set <b>Permissions → Issues → Read and write</b>, Generate, paste it here. It stays in this browser's localStorage — never in the repo.</p>
<input id="tok" type="password" placeholder="github_pat_..." autocomplete="off">
<button class="btn" onclick="saveToken()">Save token</button>
</div>

<div id="composer">
<textarea id="msg" rows="3" placeholder="Ask anything, or /income 499 gumroad"></textarea>
<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
<button class="btn" style="margin:0" onclick="send()">Send</button>
<span id="state" class="muted"></span>
</div>
</div>

<h2>Thread</h2>
<div id="thread" class="thread"></div>
<p class="muted"><a href="#" onclick="forget();return false">Forget the token</a> · <a href="control.html">Control page</a> · <a href="__REPO__/issues">issues on GitHub</a></p>

<script>
const API = "https://api.github.com/repos/__SLUG__";
const KEY = "octoclaw_token";
const LOGKEY = "octoclaw_chat";
let history = [];

function el(id) { return document.getElementById(id); }
function getToken() { return localStorage.getItem(KEY) || ""; }
function hdr() { return {"Authorization": "Bearer " + getToken(), "Accept": "application/vnd.github+json", "Content-Type": "application/json"}; }
function save() { try { localStorage.setItem(LOGKEY, JSON.stringify(history.slice(-20))); } catch (e) {} }
function load() { try { history = JSON.parse(localStorage.getItem(LOGKEY) || "[]"); } catch (e) { history = []; } }

function md(s) {
  return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/^### (.*)$/gm, "<h3>$1</h3>")
    .replace(/^## (.*)$/gm, "<h2>$1</h2>")
    .replace(/\n/g, "<br>");
}

function render() {
  var t = el("thread");
  if (!history.length) { t.innerHTML = '<p class="muted">Nothing yet. Ask something above.</p>'; return; }
  t.innerHTML = history.map(function (turn) {
    var bot = turn.a
      ? '<div class="turn bot"><div class="who">OctoClaw' + (turn.n ? ' · issue #' + turn.n : '') + '</div><p>' + md(turn.a) + '</p></div>'
      : '<div class="turn bot"><div class="who">OctoClaw</div><p class="muted">' + (turn.n ? 'issue #' + turn.n + ' — waiting for the reply…' : 'sending…') + '</p></div>';
    return '<div class="turn you"><div class="who">You</div><p>' + md(turn.q) + '</p></div>' + bot;
  }).join("");
}

function refresh() {
  var has = !!getToken();
  el("connect").style.display = has ? "none" : "block";
  el("state").textContent = has ? "" : "Not connected yet — add a token above.";
}

function saveToken() {
  var t = (el("tok").value || "").trim();
  if (!t) return;
  localStorage.setItem(KEY, t);
  el("tok").value = "";
  refresh();
  el("state").textContent = "Connected.";
}

function forget() { localStorage.removeItem(KEY); refresh(); }

async function send() {
  var box = el("msg");
  var text = (box.value || "").trim();
  if (!text) return;
  if (!getToken()) { el("state").textContent = "Connect this browser first — see the box above."; return; }
  box.value = "";
  var turn = {q: text, a: null, n: null};
  history.push(turn); save(); render();
  el("state").textContent = "Sending…";
  try {
    var r = await fetch(API + "/issues", {method: "POST", headers: hdr(), body: JSON.stringify({title: text.split("\n")[0].slice(0, 80), body: text, labels: ["task"]})});
    if (!r.ok) throw new Error("GitHub " + r.status + (r.status === 403 ? " — the token needs Issues: read and write" : ""));
    var issue = await r.json();
    turn.n = issue.number; save(); render();
    el("state").textContent = "Sent as issue #" + issue.number + " — waiting for the reply…";
    for (var i = 0; i < 30; i++) {
      await new Promise(function (res) { setTimeout(res, 4000); });
      var c = await fetch(API + "/issues/" + issue.number + "/comments", {headers: hdr()});
      if (!c.ok) continue;
      var list = await c.json();
      if (list.length) {
        turn.a = list[list.length - 1].body; save(); render();
        el("state").textContent = "Replied — issue #" + issue.number;
        return;
      }
    }
    el("state").textContent = "Still waiting — the run may be queued. It is open as issue #" + issue.number + ".";
  } catch (e) {
    el("state").textContent = String(e.message || e);
  }
}

load(); render(); refresh();
(function () {
  var q = new URLSearchParams(location.search).get("q");
  if (q) { el("msg").value = q; if (getToken()) send(); else el("state").textContent = "Connect this browser, then press Send."; }
})();
</script>
"""


def build_chat(repo_url, slug):
    body = CHAT_BODY.replace("__SLUG__", slug).replace("__REPO__", repo_url)
    return page("Chat", body, "chat.html", repo_url)


def giscus_ids():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo or "/" not in repo:
        return None
    owner, name = repo.split("/", 1)
    hdrs = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "octoclaw"}
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}", headers=hdrs)
        with urllib.request.urlopen(req, timeout=20) as r:
            repo_id = json.loads(r.read().decode()).get("node_id")
        query = json.dumps({"query": '{repository(owner:"%s", name:"%s"){discussionCategories(first:20){nodes{id name}}}}' % (owner, name)})
        req = urllib.request.Request("https://api.github.com/graphql", data=query.encode(), headers=dict(hdrs, **{"Content-Type": "application/json"}))
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode())
        nodes = (((data.get("data") or {}).get("repository") or {}).get("discussionCategories") or {}).get("nodes") or []
        if not nodes:
            return None
        cat = next((n for n in nodes if n.get("name") == "General"), nodes[0])
        return {"repo": repo, "repo_id": repo_id, "category": cat.get("name", "General"), "category_id": cat.get("id")}
    except Exception:
        return None


def giscus_block(ids):
    if not ids:
        return """<div class="card"><h3>Two switches and this box goes live</h3>
<p>1. Settings → General → Features → tick <b>Discussions</b>.<br>
2. Install the giscus app: <a href="https://github.com/apps/giscus">github.com/apps/giscus</a> → Configure → add this repo.</p>
<p class="muted">No token is involved: giscus signs you in with GitHub. The next publish run picks the discussion category up on its own and the comment box appears right here.</p></div>"""
    return f"""<div class="giscus"></div>
<script src="https://giscus.app/client.js"
        data-repo="{esc(ids['repo'])}"
        data-repo-id="{esc(ids['repo_id'])}"
        data-category="{esc(ids['category'])}"
        data-category-id="{esc(ids['category_id'])}"
        data-mapping="specific"
        data-term="octoclaw-chat"
        data-strict="0"
        data-reactions-enabled="0"
        data-emit-metadata="0"
        data-input-position="top"
        data-theme="light"
        data-lang="en"
        data-loading="lazy"
        crossorigin="anonymous"
        async>
</script>"""


CHAT_BODY = """
<p class="eyebrow">Talk to it here</p>
<h1>Chat</h1>
<p class="lede">Type below and press Comment. GitHub signs you in — no token, nothing stored in this browser. The agent answers in the same thread, usually within a minute, and every exchange is copied to the dashboard under Last conversations.</p>
__GISCUS__
<p class="muted">Commands work here too: <code>/income 499 gumroad</code>, <code>/rule ...</code>, <code>/remember ...</code>, <code>/goal 20000</code>, <code>/skill name: how</code>, <code>/topic ...</code></p>
"""


def build_chat(repo_url, ids):
    body = CHAT_BODY.replace("__GISCUS__", giscus_block(ids))
    return page("Chat", body, "chat.html", repo_url)


def build_products(repo_url, products):
    cards = "\n".join(product_card(p) for p in products)
    if not cards:
        cards = '<p class="muted">No products yet. Add a markdown file to revenue/products/.</p>'
    body = f"""
<p class="eyebrow">Things built with OctoClaw</p>
<h1>Products</h1>
<p class="lede">Each file in <code>revenue/products/</code> becomes a card here. Links go straight to checkout.</p>
<div class="grid">{cards}</div>
"""
    return page("Products", body, "products.html", repo_url)


def product_page_html(p, repo_url="#"):
    meta = p["meta"]
    body = f"""
<p><a href="../products.html">← all products</a></p>
<p class="eyebrow">Product</p>
<h1>{esc(meta.get("title") or p["slug"])}</h1>
<p class="lede">{esc(meta.get("summary", ""))}</p>
<p><a class="buy" href="{esc(meta.get("url", "#"))}">{esc(meta.get("price", "Buy"))}</a></p>
<article class="doc">{md_to_html(p["body"])}</article>
"""
    return page(meta.get("title") or p["slug"], body, "products.html", repo_url, base="../")


# ---------------------------------------------------------------- main


def main():
    repo_url = os.environ.get("REPO_URL", "")
    if not repo_url and os.environ.get("GITHUB_REPOSITORY"):
        repo_url = "https://github.com/" + os.environ["GITHUB_REPOSITORY"]
    if not repo_url:
        repo_url = "#"

    slug = os.environ.get("GITHUB_REPOSITORY") or repo_url.replace("https://github.com/", "").strip("/")

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    os.makedirs(os.path.join(OUT, "products"))

    os.makedirs("assets", exist_ok=True)
    os.makedirs("products", exist_ok=True)

    products = load_products()

    pages = {
        "index.html": build_home(repo_url),
        "dashboard.html": build_dashboard(repo_url, products),
        "content.html": build_content(repo_url),
        "revenue.html": build_revenue(repo_url),
        "brain.html": build_brain(repo_url),
        "products.html": build_products(repo_url, products),
        "control.html": build_control(repo_url),
        "chat.html": build_chat(repo_url, giscus_ids()),
    }

    for name, html_text in pages.items():
        for base in (OUT, "."):
            with open(os.path.join(base, name), "w", encoding="utf-8") as f:
                f.write(html_text)

    for p in products:
        html_text = product_page_html(p, repo_url)
        for base in (os.path.join(OUT, "products"), "products"):
            with open(os.path.join(base, p["slug"] + ".html"), "w", encoding="utf-8") as f:
                f.write(html_text)

    for base in (os.path.join(OUT, "assets"), "assets"):
        with open(os.path.join(base, "style.css"), "w", encoding="utf-8") as f:
            f.write(CSS)
        with open(os.path.join(base, "favicon.svg"), "w", encoding="utf-8") as f:
            f.write(FAVICON)

    print(f"built {OUT}: {len(pages)} pages, {len(products)} product(s)")


if __name__ == "__main__":
    main()
