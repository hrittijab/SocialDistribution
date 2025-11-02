import requests
from django.utils import timezone
from .models import Post, GitHubEvent

github_API = "https://api.github.com"

def _create_event_title(event):
    event_type = event.get("type")
    repo_name = event.get("repo", {}).get("name", "")
    
    if event_type == "PushEvent":
        commits = event.get("payload", {}).get("commits", []) or []
        return f"Pushed {len(commits)} commit(s) to {repo_name}"
    
    if event_type == "PullRequestEvent":
        action = event.get("payload", {}).get("action", "")
        pull_request = event.get("payload", {}).get("pull_request", {})
        pr_number = pull_request.get("number")
        return f"PR {action}: #{pr_number} in {repo_name}"
    
    if event_type == "IssuesEvent":
        action = event.get("payload", {}).get("action", "")
        issue = event.get("payload", {}).get("issue", {})
        issue_number = issue.get("number")
        return f"Issue {action}: #{issue_number} in {repo_name}"
    
    if event_type == "IssueCommentEvent":
        issue = event.get("payload", {}).get("issue", {})
        issue_number = issue.get("number")
        return f"Commented on issue #{issue_number} in {repo_name}"
    
    if event_type == "CreateEvent":
        ref_type = event.get("payload", {}).get("ref_type", "")
        ref_name = event.get("payload", {}).get("ref", "")
        return f"Created {ref_type} {ref_name} in {repo_name}"
    
    if event_type == "ReleaseEvent":
        action = event.get("payload", {}).get("action", "")
        tag_name = event.get("payload", {}).get("release", {}).get("tag_name", "")
        return f"Release {action}: {tag_name} in {repo_name}"
    
    if event_type == "ForkEvent":
        return f"Forked {repo_name}"
    
    if event_type == "WatchEvent":
        return f"Starred {repo_name}"
    
    return f"{event_type} on {repo_name}".strip()

def _create_event_markdown(event):
    event_type = event.get("type")
    repo_name = event.get("repo", {}).get("name", "")
    repo_url = f"https://github.com/{repo_name}"
    created_time = event.get("created_at", "")
    
    details = [f"**Event:** {event_type}", f"**When:** {created_time}", f"**Repo:** {repo_url}"]

    if event_type == "PushEvent":
        commits = event.get("payload", {}).get("commits", []) or []
        if commits:
            details.append("\n**Commits:**")
            for commit in commits[:5]:  
                message = (commit.get("message") or "").strip().replace("\n", " ")
                web_url = commit.get("url", "").replace("api.github.com/repos", "github.com").replace("commits/", "commit/")
                details.append(f"- {message}  \n  {web_url}")
                
    elif event_type == "PullRequestEvent":
        pull_request = event.get("payload", {}).get("pull_request", {})
        if pull_request:
            details.append(f"PR: {pull_request.get('title','')}")
            if pull_request.get("html_url"):
                details.append(pull_request["html_url"])
                
    elif event_type == "IssuesEvent":
        issue = event.get("payload", {}).get("issue", {})
        if issue:
            details.append(f"Issue: {issue.get('title','')}")
            if issue.get("html_url"):
                details.append(issue["html_url"])
                
    elif event_type == "IssueCommentEvent":
        comment = event.get("payload", {}).get("comment", {})
        if comment:
            comment_body = comment.get('body','')[:300]
            if len(comment.get('body','')) > 300:
                comment_body += '…'
            details.append(f"Comment: {comment_body}")
            if comment.get("html_url"):
                details.append(comment["html_url"])
    
    elif event_type == "ReleaseEvent":
        release = event.get("payload", {}).get("release", {})
        if release.get("html_url"):
            details.append(release["html_url"])

    return "\n\n".join(details)

def sync_github_events_for_author(author, token=None, max_events=10):

    if not author.github_username:
        return {"count_created": 0, "count_skipped": 0, "reason": "no_github_username"}
        
    api_url = f"{github_API}/users/{author.github_username}/events/public"
    request_headers = {"Accept": "application/vnd.github+json"}
    
    if token:
        request_headers["Authorization"] = f"Bearer {token}"
        
    if author.github_events_etag:
        request_headers["If-None-Match"] = author.github_events_etag

    response = requests.get(api_url, headers=request_headers, timeout=10)
    
    if response.status_code == 304:
        author.last_github_sync = timezone.now()
        author.save(update_fields=["last_github_sync"])
        return {
            "count_created": 0, 
            "count_skipped": 0, 
            "reason": "not_modified"
        }
        
    response.raise_for_status()

    if response.headers.get("ETag"):
        author.github_events_etag = response.headers["ETag"]

    events_data = response.json() or []

    created_posts = 0
    skipped_events = 0
    
    for event in events_data[:max_events]:
        event_id = str(event.get("id"))
        if not event_id:
            continue
            
        if GitHubEvent.objects.filter(author=author, event_id=event_id).exists():
            skipped_events += 1
            continue

        post_title = _create_event_title(event)
        post_content = _create_event_markdown(event)

        Post.objects.create(
            author=author,
            title=post_title,
            description="GitHub activity",
            content=post_content,
            content_type="text/markdown",
            visibility="PUBLIC",
        )

        GitHubEvent.objects.create(author=author, event_id=event_id)
        created_posts += 1

    author.last_github_sync = timezone.now()
    author.save(update_fields=["github_events_etag", "last_github_sync"])

    return {
        "count_created": created_posts, 
        "count_skipped": skipped_events
    }
