# SocialDistribution/github_utils.py  (adjust path to your app)
import requests
from django.utils import timezone
from .models import Post, GitHubEvent

GITHUB_API = "https://api.github.com"

def _title_for_event(e):
    t = e.get("type")
    repo = e.get("repo", {}).get("name", "")
    if t == "PushEvent":
        commits = e.get("payload", {}).get("commits", []) or []
        return f"Pushed {len(commits)} commit(s) to {repo}"
    if t == "PullRequestEvent":
        action = e.get("payload", {}).get("action", "")
        pr = e.get("payload", {}).get("pull_request", {})
        num = pr.get("number")
        return f"PR {action}: #{num} in {repo}"
    if t == "IssuesEvent":
        action = e.get("payload", {}).get("action", "")
        issue = e.get("payload", {}).get("issue", {})
        num = issue.get("number")
        return f"Issue {action}: #{num} in {repo}"
    if t == "IssueCommentEvent":
        issue = e.get("payload", {}).get("issue", {})
        num = issue.get("number")
        return f"Commented on issue #{num} in {repo}"
    if t == "CreateEvent":
        ref_type = e.get("payload", {}).get("ref_type", "")
        ref = e.get("payload", {}).get("ref", "")
        return f"Created {ref_type} {ref} in {repo}"
    if t == "ReleaseEvent":
        action = e.get("payload", {}).get("action", "")
        tag = e.get("payload", {}).get("release", {}).get("tag_name", "")
        return f"Release {action}: {tag} in {repo}"
    if t == "ForkEvent":
        return f"Forked {repo}"
    if t == "WatchEvent":
        return f"Starred {repo}"
    # fallback
    return f"{t} on {repo}".strip()

def _markdown_for_event(e):
    t = e.get("type")
    repo_url = f"https://github.com/{e.get('repo', {}).get('name','')}"
    created = e.get("created_at", "")
    lines = [f"**Event:** {t}", f"**When:** {created}", f"**Repo:** {repo_url}"]

    if t == "PushEvent":
        commits = e.get("payload", {}).get("commits", []) or []
        if commits:
            lines.append("\n**Commits:**")
            for c in commits[:5]:  # show up to 5
                msg = (c.get("message") or "").strip().replace("\n", " ")
                url = c.get("url", "").replace("api.github.com/repos", "github.com").replace("commits/", "commit/")
                lines.append(f"- {msg}  \n  {url}")
    elif t == "PullRequestEvent":
        pr = e.get("payload", {}).get("pull_request", {})
        if pr:
            lines.append(f"PR: {pr.get('title','')}")
            if pr.get("html_url"):
                lines.append(pr["html_url"])
    elif t == "IssuesEvent":
        issue = e.get("payload", {}).get("issue", {})
        if issue:
            lines.append(f"Issue: {issue.get('title','')}")
            if issue.get("html_url"):
                lines.append(issue["html_url"])
    elif t == "IssueCommentEvent":
        c = e.get("payload", {}).get("comment", {})
        if c:
            lines.append(f"Comment: {c.get('body','')[:300]}{'…' if len(c.get('body',''))>300 else ''}")
            if c.get("html_url"):
                lines.append(c["html_url"])
    elif t == "ReleaseEvent":
        rel = e.get("payload", {}).get("release", {})
        if rel.get("html_url"):
            lines.append(rel["html_url"])

    return "\n\n".join(lines)

def sync_github_events_for_author(author, token=None, max_events=10):
    """
    Fetch recent GitHub events for this author's github_username and create PUBLIC posts.
    Avoid duplicates using GitHubEvent(event_id).
    Returns: dict(count_created, count_skipped, reason?)
    """
    if not author.github_username:
        return {"count_created": 0, "count_skipped": 0, "reason": "no_github_username"}

    url = f"{GITHUB_API}/users/{author.github_username}/events/public"
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if author.github_events_etag:
        headers["If-None-Match"] = author.github_events_etag

    r = requests.get(url, headers=headers, timeout=10)
    if r.status_code == 304:
        # Nothing new since last ETag
        author.last_github_sync = timezone.now()
        author.save(update_fields=["last_github_sync"])
        return {"count_created": 0, "count_skipped": 0, "reason": "not_modified"}
    r.raise_for_status()

    # Save new ETag if provided
    if (etag := r.headers.get("ETag")):
        author.github_events_etag = etag

    data = r.json() or []

    created = 0
    skipped = 0
    for e in data[:max_events]:
        eid = str(e.get("id"))
        if not eid:
            continue
        # skip if already imported
        if GitHubEvent.objects.filter(author=author, event_id=eid).exists():
            skipped += 1
            continue

        title = _title_for_event(e)
        content = _markdown_for_event(e)

        Post.objects.create(
            author=author,
            title=title,
            description="GitHub activity",
            content=content,
            content_type="text/markdown",
            visibility="PUBLIC",
        )
        GitHubEvent.objects.create(author=author, event_id=eid)
        created += 1

    author.last_github_sync = timezone.now()
    author.save(update_fields=["github_events_etag", "last_github_sync"])

    return {"count_created": created, "count_skipped": skipped}
