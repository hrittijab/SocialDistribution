# Following APIs

## Overview

The Following APIs allows authors to send friends requests between each other. The author receiving the follow request
can either accept or reject the request. If both authors follow each other, they are considered friends and can view
friend-only posts.

Base URL: http://127.0.0.1:8000/
Content-Type: application/json

# API for sending an author a follow request
**URL:** `/api/follow/`  
**Method:** `POST`  
**Authentication Required** 

**When to Use this API**
Use when a logged-in user wants to follow another author (local or remote).

**When to use:**  
- When Author A wants to follow Author B.

**Why not:**  
- Don’t use if already friends or following — server returns error.

## Request Body
| Field      | Type    | Example UUID | Purpose |
|------------|---------|--------------|---------|
| `follower` | string  | `"a1b2c3..."` | ID of the author who initiates follow |
| `followee` | string  | `"d4e5f6..."` | ID of the target author |

## Example Request
curl -X POST http://127.0.0.1:8000/api/follow/ \
  -H "Content-Type: application/json" \
  -d '{
    "follower": "a1b2c3...",
    "followee": "d4e5f6..."
}'

## Success response (201)
{
  "id": 12,
  "follower": "a1b2c3d4-0000-1111-2222-333344445555",
  "followee": "bbbbbbbb-cccc-dddd-eeee-ffff00001111",
  "status": "pending",
  "friend": false
}

## Errors:
    400	Missing follower/followee
    409	Follow already exists


# API for unfollowing and unfriending someone
**URL:** `/api/follow/unfollow/<int:pk>/`  
**Method:** `POST`  
**Authentication Required** 

**When to Use this API**
    When a user wants to unfollow someone.
    If they were mutual friends, this also removes the friend status from the other record.

## Example request
curl -X POST http://127.0.0.1:8000/api/follow/unfollow/12/

## Success response (201)
{ "detail": "Unfollowed successfully" }

After this, follower stops following the author and if both authors were following each, they are no longer friends

# API endpoint for accepting a follow request
**URL:** `/follow-requests/<int:pk>/accept/`  
**Method:** `POST`  
**Authentication Required** 

**When to Use this API**
Author B accepts a pending follow request from Author A.

## Example Request:
POST /follow-requests/7/accept/ HTTP/1.1

## Example Response:
    {
    "id": 14,
    "status": "accepted",
    "friend": true
    }

# API endpoint for rejecting a follow request
**URL:** `/follow-requests/<int:pk>/reject/`  
**Method:** `POST`  
**Authentication Required** 

**When to Use this API**
Author does not want to accept the follow request.

## Example response:
{
  "id": 14,
  "status": "rejected"
}

## API endpoint to list all followers of an author
**URL:** `/api/authors/<uuid:author_id>/followers/`  
**Method:** `GET`  
**Authentication Required** 

**When to Use this API**
Display all users who follow this author.

## Example Request:
GET /api/authors/3d2f4fbe-9c2a-4d89-a123-bdc9c4487bed/followers/ HTTP/1.1

## Example Response
    {
    "type": "followers",
    "items": [
        {
        "type": "author",
        "id": "https://example.com/api/authors/1a2b3c4d/",
        "host": "https://example.com/",
        "displayName": "Alice",
        "github": "https://github.com/AliceGH",
        "profileImage": "https://example.com/static/images/alice.jpg"
        },
        {
        "type": "author",
        "id": "https://social.toutiao.ca/api/authors/88f6b132/",
        "host": "https://social.toutiao.ca/",
        "displayName": "RemoteUser",
        "github": "",
        "profileImage": ""
        }
    ]
    }

## Pagination
Not enabled by default.
If enabled, response becomes {count, next, previous, results:[...]}.

# API endpoint to list authors someone is following
**URL:** `/api/authors/<uuid:author_id>/following/`  
**Method:** `GET`  
**Authentication Required** 

## When to use:
Show all authors that this user is following.

## Example request:
GET /api/authors/3d2f4fbe-9c2a-4d89-a123-bdc9c4487bed/following/ HTTP/1.1

## Example Response
    {
    "type": "following",
    "items": [
        {
        "type": "author",
        "id": "https://example.com/api/authors/83ba1234/",
        "host": "https://example.com/",
        "displayName": "Matthew",
        "github": "https://github.com/matthewGH",
        "profileImage": "https://example.com/media/profiles/matthew.jpg"
        }
    ]
    }

## How 2 authors become friends (friendship logic)
Author A follows author B (pending)	status = pending, friend = false <br>
Author B accepts author A	status = accepted, still friend = false <br>
Author B also follows author A	Both records become friend = true <br>
Author A unfollows author B	Delete A → B, mark friend = false on B → A <br>

## All status codes 
200	Success (GET/POST) <br>
201	Created (follow request) <br>
204	No content (optional delete use) <br>
400	Invalid data <br>
404	Not found <br>
409	Conflict (duplicate follow) <br>

## Summary of following API endpoints
Use /api/follow/ to send follow requests <br>
Use /api/follow/unfollow/<id>/ to remove a follow/friend <br>
Use /api/authors/<id>/followers/ to list followers <br>
Use /api/authors/<id>/following/ to list who you follow  <br>
Use accept/reject endpoints to manage requests <br>

# Explanation of this user story: 
As an author, my node will know about my followers, who I am following, and my friends, so that I don’t have to keep track of it myself.

### This user story is implemented by the Following model and these API endpoints: <br>
## api/follow/ <br>
	Relevance to user story: Allows the node to create or delete following relationships, so the node knows who you follow
## api/authors/<uuid:author_id>/followers/	<br>
    Relevance to user story: Allows the node (and API clients) to list followers of an author
## api/authors/<uuid:author_id>/following/	<br>
    Relevance to user story: Allows the node to list who the author is following
## follow/accept/<int:pk>/ <br>
    Relevance to user story: Marks relationships as “accepted,” allowing the node to confirm following relationships
## follow/reject/<int:pk>/	<br>   
    Relevance to user story: Marks relationships as “rejected,” keeping the node’s records accurate
## api/follow/unfollow/<int:pk>/	<br>
    Relevance to user story: Updates the node when a following relationship is removed

### Behavior
When Author A follows Author B → a Following record is created with status="pending".

When Author B accepts → status="accepted".

If both A and B have accepted follows toward each other → friend=True.

If A unfollows → the friendship is removed automatically.

### Testing
Testing is done in tests/test_following.py and validates that each of the "Following" user stories are implemented correctly
