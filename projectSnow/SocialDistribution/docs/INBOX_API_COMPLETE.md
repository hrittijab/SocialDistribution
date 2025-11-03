<!--The following written with completion assistance from Anysphere, Cursor: check and tell me if i missed an endpoint. give examples for curl commands for testing the api endpoints.-->

# Inbox API Documentation

## Overview

The Inbox API is the core mechanism for node-to-node communication in the distributed social network. Remote nodes POST activities (entries, comments, likes, follow requests) to an author's inbox to notify them of new content.


---

## Table of Contents

1. [POST to Inbox](#post-to-inbox)
2. [Activity Types](#activity-types)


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
- A remote node needs to send a like, comment and follow notification


**Do NOT use when:**
- Local users want to create comments/likes (use the local comment/like APIs instead)
- You want to retrieve inbox contents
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
