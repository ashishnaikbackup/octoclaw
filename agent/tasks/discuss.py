import json
import os

from agent import gh
from agent.config import stamp_ist
from agent.tasks.chat import handle

MUTATION = (
    "mutation($id: ID!, $body: String!) {"
    " addDiscussionComment(input: {discussionId: $id, body: $body}) { comment { url } }"
    "}"
)

LOOKUP = (
    'query($owner: String!, $name: String!, $number: Int!) {'
    " repository(owner: $owner, name: $name) { discussion(number: $number) { id } }"
    "}"
)


def _discussion_node(ev):
    d = ev.get("discussion") or {}
    node = d.get("node_id") or d.get("id")
    if node:
        return node
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    owner, name = repo.split("/", 1)
    data = gh.graphql(LOOKUP, {"owner": owner, "name": name, "number": d.get("number")})
    return (((data.get("repository") or {}).get("discussion") or {}).get("id"))


def run():
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        ev = json.load(f)

    if "comment" in ev:
        if (ev["comment"].get("user") or {}).get("type") == "Bot":
            print("skip: bot comment")
            return
        text = (ev["comment"].get("body") or "").strip()
    else:
        text = ((ev.get("discussion") or {}).get("body") or "").strip()

    if not text:
        print("nothing to answer")
        return

    reply = handle(text)
    node = _discussion_node(ev)
    if not node:
        raise RuntimeError("no discussion node id in the event")

    gh.graphql(MUTATION, {"id": node, "body": reply})

    from agent import brain, gitops

    brain.append(
        "THREAD.md",
        f"\n## {stamp_ist()} — discussion\n\n**You:** {text[:1200]}\n\n**OctoClaw:** {reply[:2000]}\n",
    )
    brain.log(f"discuss: replied ({text.splitlines()[0][:60]})")
    gitops.commit(["brain/LOG.md", "brain/THREAD.md"], "discuss: reply")
