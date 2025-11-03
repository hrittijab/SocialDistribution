# Inbox API Documentation

## Overview

The Inbox API is the core mechanism for node-to-node communication in the distributed social network. Remote nodes POST activities (entries, comments, likes, follow requests) to an author's inbox to notify them of new content.


---

## Table of Contents

1. [POST to Inbox](#post-to-inbox)
2. [Activity Types](#activity-types)
3. [Authentication](#authentication)
4. [Examples](#examples)
5. [Error Handling](#error-handling)

---

## POST to Inbox

### Endpoint Information
- **URL**: `/api/authors/{AUTHOR_ID}/inbox/`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Authentication**: Required (HTTP Basic Auth for remote nodes)
- **CSRF**: Exempt (for remote node access)

### When to Use This Endpoint

**Use when:**
- A remote node needs to notify an author about a new entry from someone they follow
- A remote node needs to send a like notification
- A remote node needs to send a comment notification
- A remote node needs to send a follow request

**Do NOT use when:**
- Local users want to create comments/likes (use the local comment/like APIs instead)
- You want to retrieve inbox contents (no GET endpoint, use Django admin or stream view)
- Testing without proper remote node credentials

### How to Use This Endpoint

#### Authentication Setup

1. **Admin creates RemoteNode entry** via Django admin
   - Display name: `Remote Team Node`
   - Base URL: `http://remote-team.herokuapp.com`
   - Username: `team_snow`
   - Password: `secure_password_123`
   - Enabled: ✓

2. **Remote node authenticates** with HTTP Basic Auth
   ```
   Authorization: Basic base64(username:password)
   ```

#### Request Format

**HTTP POST:**
```bash
curl -X POST "http://127.0.0.1:8001/api/authors/{AUTHOR_ID}/inbox/" \
  -u remote_username:remote_password \
  -H "Content-Type: application/json" \
  -d '{
    "type": "post",
    "id": "http://remote-node.com/api/authors/abc/entries/123",
    "title": "Remote Entry",
    "content": "Hello from another node!",
    "author": {...},
    "visibility": "PUBLIC"
  }'
```

**Python requests:**
```python
import requests

inbox_url = "http://node.com/api/authors/{author_id}/inbox/"
activity = {
    "type": "like",
    "author": {...},
    "object": "http://node.com/api/authors/{author}/entries/{entry}"
}

response = requests.post(
    inbox_url,
    auth=('remote_username', 'remote_password'),
    json=activity
)
```

---

## Activity Types

The inbox accepts four types of activities:

### 1. Entry/Post (`type: "post"` or `type: "entry"`)

**When sent:**
- Author creates a PUBLIC entry → sent to all followers
- Author creates a FRIENDS entry → sent to all friends
- Author creates an UNLISTED entry → sent to all followers

**Request Body:**
```json
{
  "type": "post",
  "id": "http://remote-node.com/api/authors/abc-123/entries/def-456",
  "title": "My Public Post",
  "description": "A description",
  "contentType": "text/plain",
  "content": "Hello world!",
  "author": {
    "type": "author",
    "id": "http://remote-node.com/api/authors/abc-123",
    "displayName": "Remote Author",
    "web": "http://remote-node.com/authors/abc-123"
  },
  "published": "2025-11-02T12:00:00Z",
  "visibility": "PUBLIC",
  "comments": {
    "type": "comments",
    "id": "http://remote-node.com/api/authors/abc-123/entries/def-456/comments",
    "page_number": 1,
    "size": 5,
    "count": 0,
    "src": []
  },
  "likes": {
    "type": "likes",
    "id": "http://remote-node.com/api/authors/abc-123/entries/def-456/likes",
    "page_number": 1,
    "size": 50,
    "count": 0,
    "src": []
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Entry received"
}
```

**What happens:**
1. Remote author is created/updated in database
2. Post is created locally with remote author
3. Inbox entry is created with `activity_type='entry'` and `related_post` FK

---

### 2. Comment (`type: "comment"`)

**When sent:**
- Someone comments on your entry → sent to your inbox

**Request Body:**
```json
{
  "type": "comment",
  "id": "http://remote-node.com/api/authors/abc/commented/789",
  "author": {
    "type": "author",
    "id": "http://remote-node.com/api/authors/abc",
    "displayName": "Commenter",
    "web": "http://remote-node.com/authors/abc"
  },
  "comment": "Great post!",
  "contentType": "text/plain",
  "published": "2025-11-02T12:30:00Z",
  "entry": "http://your-node.com/api/authors/your-id/entries/your-entry-id",
  "web": "http://your-node.com/authors/your-id/entries/your-entry-id"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Comment received"
}
```

**What happens:**
1. Remote author is created/updated
2. Comment is created and linked to the entry
3. Inbox entry is created with `activity_type='comment'` and `related_comment` FK

---

### 3. Like (`type: "like"`)

**When sent:**
- Someone likes your entry → sent to your inbox
- Someone likes your comment → sent to your inbox

**Request Body (Entry Like):**
```json
{
  "type": "like",
  "author": {
    "type": "author",
    "id": "http://remote-node.com/api/authors/liker-123",
    "displayName": "Liker",
    "web": "http://remote-node.com/authors/liker-123"
  },
  "published": "2025-11-02T13:00:00Z",
  "id": "http://remote-node.com/api/authors/liker-123/liked/999",
  "object": "http://your-node.com/api/authors/your-id/entries/entry-id"
}
```

**Request Body (Comment Like):**
```json
{
  "type": "like",
  "author": {
    "type": "author",
    "id": "http://remote-node.com/api/authors/liker-456",
    "displayName": "Another Liker"
  },
  "published": "2025-11-02T13:15:00Z",
  "id": "http://remote-node.com/api/authors/liker-456/liked/888",
  "object": "http://your-node.com/api/authors/your-id/commented/comment-id"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Like received"
}
```

**What happens:**
1. Remote author is created/updated
2. Like is created and linked to entry or comment
3. Inbox entry is created with `activity_type='like'` and `related_like` FK

---

### 4. Follow Request (`type: "follow"`)

**When sent:**
- Someone wants to follow you → sent to your inbox for approval

**Request Body:**
```json
{
  "type": "follow",
  "actor": {
    "type": "author",
    "id": "http://remote-node.com/api/authors/follower-id",
    "displayName": "Follower Name",
    "web": "http://remote-node.com/authors/follower-id"
  },
  "object": {
    "type": "author",
    "id": "http://your-node.com/api/authors/your-id",
    "displayName": "Your Name",
    "web": "http://your-node.com/authors/your-id"
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Follow request processed"
}
```

**What happens:**
1. Remote author (follower) is created/updated
2. Following relationship is created with `status='pending'`
3. Inbox entry is created with `activity_type='follow'` and `related_follow` FK
4. You can approve/reject via UI at `/follow/requests/`

---

## Authentication

### Remote Node Authentication (HTTP Basic Auth)

**Required for ALL inbox requests.**

#### Setup Process:

1. **Create RemoteNode** (Django admin):
   - `/admin/SocialDistribution/remotenode/add/`
   - Set username, password, base_url, enabled=True

2. **Remote node authenticates:**
   ```
   Authorization: Basic base64(username:password)
   ```

#### Authentication Flow:

```python
# In views.py
@csrf_exempt
@require_POST
def inbox_api(request, author_id):
    # Step 1: Parse Basic Auth credentials
    remote_node, allowed = _authenticate_remote_node(request)
    
    # Step 2: Check if credentials provided
    if remote_node is None:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    # Step 3: Check if node is enabled
    if not allowed:
        return JsonResponse({'error': 'Remote node access disabled'}, status=403)
    
    # Step 4: Process activity
    ...
```

#### Error Responses:

**401 Unauthorized:**
```json
{
  "error": "Unauthorized"
}
```
Headers: `WWW-Authenticate: Basic realm="Node Inbox"`

**403 Forbidden:**
```json
{
  "error": "Remote node access disabled"
}
```

---

## Examples

### Example 1: Complete Flow - Sending a Post

**Scenario:** Remote node sends a public entry to your author's inbox

**Step 1: Remote node creates entry locally**
```python
# On remote node
post = Post.objects.create(
    author=remote_author,
    title="Hello from remote node!",
    content="This is a test",
    visibility="PUBLIC"
)
```

**Step 2: Remote node serializes and POSTs to your inbox**
```bash
curl -X POST "http://your-node.com/api/authors/e1d9c4ab-b51c-44e0-a7f0-a79193b9aac3/inbox/" \
  -u remote_node_user:remote_node_pass \
  -H "Content-Type: application/json" \
  -d '{
    "type": "post",
    "id": "http://remote-node.com/api/authors/abc/entries/123",
    "title": "Hello from remote node!",
    "description": "",
    "contentType": "text/plain",
    "content": "This is a test",
    "author": {
      "type": "author",
      "id": "http://remote-node.com/api/authors/abc",
      "displayName": "Remote User",
      "web": "http://remote-node.com/authors/abc"
    },
    "published": "2025-11-03T10:00:00Z",
    "visibility": "PUBLIC",
    "comments": {"type": "comments", "count": 0, "src": []},
    "likes": {"type": "likes", "count": 0, "src": []}
  }'
```

**Step 3: Your node processes it**
- Creates/updates remote author in database
- Creates Post object
- Creates Inbox entry
- Returns: `{"success": true, "message": "Entry received"}`

**Step 4: User sees it in stream**
- User logs in → `/stream/`
- Post appears in their feed

---

### Example 2: Sending a Like

```bash
curl -X POST "http://your-node.com/api/authors/{AUTHOR_ID}/inbox/" \
  -u remote_user:remote_pass \
  -H "Content-Type: application/json" \
  -d '{
    "type": "like",
    "author": {
      "type": "author",
      "id": "http://remote.com/api/authors/liker",
      "displayName": "Remote Liker"
    },
    "published": "2025-11-03T11:00:00Z",
    "id": "http://remote.com/api/authors/liker/liked/555",
    "object": "http://your-node.com/api/authors/{AUTHOR_ID}/entries/{ENTRY_ID}"
  }'
```

**Response:** `{"success": true, "message": "Like received"}`

---

### Example 3: Sending a Follow Request

```bash
curl -X POST "http://your-node.com/api/authors/{AUTHOR_ID}/inbox/" \
  -u remote_user:remote_pass \
  -H "Content-Type: application/json" \
  -d '{
    "type": "follow",
    "actor": {
      "type": "author",
      "id": "http://remote.com/api/authors/follower",
      "displayName": "Want To Follow"
    },
    "object": {
      "type": "author",
      "id": "http://your-node.com/api/authors/{AUTHOR_ID}",
      "displayName": "Your Name"
    }
  }'
```

**Response:** `{"success": true, "message": "Follow request processed"}`

**Then:** Author can approve/reject at `/follow/requests/`

---

## Error Handling

### Common Errors

#### 1. Missing Authentication
**Request:**
```bash
curl -X POST "http://node.com/api/authors/{ID}/inbox/" \
  -H "Content-Type: application/json" \
  -d '{"type": "post", ...}'
```

**Response (401):**
```json
{
  "error": "Unauthorized"
}
```

**Fix:** Add `-u username:password`

---

#### 2. Node Disabled
**Response (403):**
```json
{
  "error": "Remote node access disabled"
}
```

**Fix:** Admin needs to enable the RemoteNode in Django admin

---

#### 3. Invalid JSON
**Response (400):**
```json
{
  "error": "Invalid JSON"
}
```

**Fix:** Ensure valid JSON in request body

---

#### 4. Missing Type Field
**Response (400):**
```json
{
  "error": "Missing type field"
}
```

**Fix:** Include `"type": "post"/"comment"/"like"/"follow"`

---

#### 5. Unknown Activity Type
**Response (400):**
```json
{
  "error": "Unknown activity type: share"
}
```

**Fix:** Use only: `post`, `entry`, `comment`, `like`, `follow`

---

#### 6. Author Not Found
**Response (404):**
```json
{
  "error": "Author not found"
}
```

**Fix:** Verify the author ID exists on the receiving node

---

## Field Reference

### Entry Object Fields

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `type` | string | ✓ | Must be "post" or "entry" |
| `id` | string (URL) | ✓ | Full URL of the entry on origin node |
| `title` | string | ✓ | Entry title |
| `description` | string | - | Brief description |
| `contentType` | string | ✓ | "text/plain", "text/markdown", "image/png;base64", etc. |
| `content` | string | ✓ | Entry content or base64 image |
| `author` | object | ✓ | Author object with id, displayName, etc. |
| `published` | string (ISO 8601) | ✓ | When entry was published |
| `visibility` | string | ✓ | "PUBLIC", "FRIENDS", "UNLISTED" |
| `comments` | object | - | Comments object (optional for inbox) |
| `likes` | object | - | Likes object (optional for inbox) |
| `web` | string (URL) | - | HTML page URL |

### Comment Object Fields

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `type` | string | ✓ | Must be "comment" |
| `id` | string (URL) | ✓ | Full URL of the comment |
| `author` | object | ✓ | Author object |
| `comment` | string | ✓ | Comment text |
| `contentType` | string | ✓ | Usually "text/plain" or "text/markdown" |
| `published` | string (ISO 8601) | ✓ | When comment was made |
| `entry` | string (URL) | ✓ | Full URL of the entry being commented on |
| `web` | string (URL) | - | HTML page URL |

### Like Object Fields

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `type` | string | ✓ | Must be "like" |
| `author` | object | ✓ | Author who liked |
| `published` | string (ISO 8601) | ✓ | When like was created |
| `id` | string (URL) | ✓ | Full URL of the like |
| `object` | string (URL) | ✓ | Full URL of the entry or comment being liked |

### Follow Object Fields

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `type` | string | ✓ | Must be "follow" |
| `actor` | object | ✓ | Author who wants to follow (follower) |
| `object` | object or string | ✓ | Author being followed (followee) |
| `summary` | string | - | Human-readable summary |

---

## Database Storage

### Normalized Inbox Structure

The Inbox model uses **foreign keys** instead of JSON fields (no arrays in database):

```python
class Inbox(models.Model):
    author = models.ForeignKey(Author)  # Who received it
    activity_type = models.CharField()   # entry, comment, like, follow
    
    # Only ONE of these is populated per inbox entry:
    related_post = models.ForeignKey(Post, null=True)
    related_comment = models.ForeignKey(Comment, null=True)
    related_like = models.ForeignKey(Like, null=True)
    related_follow = models.ForeignKey(Following, null=True)
    
    source_node = models.ForeignKey(RemoteNode, null=True)
    processed = models.BooleanField(default=False)
    received_at = models.DateTimeField(auto_now_add=True)
```

### Viewing Inbox Contents

**Django Admin:**
1. Go to `/admin/`
2. Click "Inboxes"
3. See all received activities with:
   - Author
   - Activity type
   - Activity details (emoji indicators)
   - Source node
   - Processed status
   - Received time

**Django Shell:**
```python
from SocialDistribution.models import Inbox, Author

author = Author.objects.get(id='your-author-id')
inbox_items = Inbox.objects.filter(author=author).order_by('-received_at')

for item in inbox_items:
    print(f"{item.activity_type}: {item.get_activity_details()}")
```

---

## Testing the Inbox

### Manual Testing with cURL

1. **Set up a RemoteNode** in admin
2. **Get an author ID** from admin
3. **Send test activities:**

```bash
# Test entry
curl -X POST "http://127.0.0.1:8001/api/authors/{AUTHOR_ID}/inbox/" \
  -u testnode:testpass123 \
  -H "Content-Type: application/json" \
  -d @test_entry.json

# Test like
curl -X POST "http://127.0.0.1:8001/api/authors/{AUTHOR_ID}/inbox/" \
  -u testnode:testpass123 \
  -H "Content-Type: application/json" \
  -d '{"type":"like","author":{...},"object":"..."}'
```

4. **Verify in admin** → Inboxes

### Unit Testing

See `/SocialDistribution/tests/test_inbox.py` and `/SocialDistribution/tests/test_inbox_auth.py` for comprehensive test cases.

**Run tests:**
```bash
python manage.py test SocialDistribution.tests.test_inbox
python manage.py test SocialDistribution.tests.test_inbox_auth
```

---

## Outbound Push (Your Node → Remote Nodes)

When your users create entries/likes/comments, your node automatically pushes them to remote inboxes:

### Automatic Push Triggers

**1. Create Public/Friends Entry:**
```python
# User creates post via UI or API
post = Post.objects.create(...)

# Automatically calls:
push_entry_to_followers(post)
```

**2. Like an Entry/Comment:**
```python
# User likes via UI
like = Like.objects.create(...)

# Automatically calls:
push_like_to_author(like)
```

**3. Comment on Entry:**
```python
# User comments via UI
comment = Comment.objects.create(...)

# Automatically calls:
push_comment_to_author(comment)
```

**4. Follow Request:**
```python
# User follows someone
following = Following.objects.create(...)

# Automatically calls:
push_follow_to_author(following)
```

### How Outbound Push Works

```python
def _push_to_remote_inbox(remote_author, activity_data, activity_type):
    """
    1. Check if author is remote (has node_url, no local user)
    2. Look up RemoteNode credentials by base_url
    3. Build inbox URL: {node_url}/api/authors/{author_id}/inbox/
    4. POST with HTTP Basic Auth
    5. Log success/failure
    """
    inbox_url = f"{remote_author.node_url}/api/authors/{remote_author.id}/inbox/"
    
    response = requests.post(
        inbox_url,
        auth=(remote_node.username, remote_node.password),
        json=activity_data,
        timeout=10
    )
    
    return response.status_code in [200, 201]
```

---

## Integration with Other Features

### Stream View
- Reads `Inbox.objects.filter(author=user, activity_type='entry')`
- Combines with local public posts
- Displays in chronological order

### Notifications (Future Enhancement)
- Could read `Inbox.objects.filter(author=user, activity_type__in=['like', 'comment', 'follow'])`
- Show unread notifications

### Follow Requests Page
- Reads `Inbox.objects.filter(author=user, activity_type='follow', processed=False)`
- Shows pending follow requests for approval

---

## Security Considerations

### CSRF Exemption
```python
@csrf_exempt  # Required for remote node POSTs
@require_POST
def inbox_api(request, author_id):
    ...
```

Why: Remote nodes can't obtain CSRF tokens. HTTP Basic Auth provides security instead.

### Access Control
- Only authenticated remote nodes can POST
- Each RemoteNode has unique credentials
- Nodes can be disabled without deleting
- All activities tracked with `source_node` FK

---

## Performance Notes

- **Async recommended:** For production, consider using Celery for outbound pushes
- **Timeouts:** Outbound requests have 10-second timeout
- **Soft failures:** Outbound push failures are logged but don't break the user action
- **Database queries:** Inbox processing creates multiple objects (Author, Post/Comment/Like, Inbox)

---

## Related Documentation

- [Comments API Documentation](./COMMENTS_LIKES_API_COMPLETE.md#comments-api)
- [Likes API Documentation](./COMMENTS_LIKES_API_COMPLETE.md#likes-api)
- [Following API Documentation](./following_API.md)
- [Node Management Documentation](./node.md)

---

## Spec Compliance

This implementation adheres to the CMPUT 404 Project Specification:

✅ **POST [remote] only** - No GET endpoint
✅ **HTTP Basic Auth** for remote nodes  
✅ **Handles all 4 activity types** (entry, comment, like, follow)
✅ **No JSON arrays in database** - Uses normalized ForeignKeys
✅ **Tracks source node** for audit trail
✅ **CSRF exempt** for remote access
✅ **Integrates with stream** - Inbox items appear in user's feed

---

**Last Updated:** November 3, 2025  
**API Version:** 1.0  
**Base URL:** `http://127.0.0.1:8001` (local) | `https://your-app.herokuapp.com` (production)

