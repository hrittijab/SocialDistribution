<!--The following written with assistance from chatGpt, Cursor: Give examples for this situation where I do not have direct APIs but they are through other enpoints which include the visibility logic-->
# Visibility Logic Documentation

## Overview
The visibility system controls who can view each post (entry) in the Social Distribution platform.  
All post listings and profile pages automatically apply this logic internally through the shared helper  
`get_visible_entries(viewer, owner)` defined in `visibility_utils.py`.

There is no separate visibility API endpoint, since the CMPUT 404 project specification only requires that
existing routes (such as `/stream/` and `/authors/<uuid>/profile/`) respect visibility.

---

## Visibility Levels

| Visibility | Description | Who Can See It |
|-------------|--------------|----------------|
| **PUBLIC** | Visible to everyone, including anonymous visitors. | All users (logged in or not) |
| **UNLISTED** | Hidden from main streams but visible to followers and anyone with the link. | Followers and anyone with the post URL |
| **FRIENDS** | Visible only to mutual followers (both follow each other). | Friends (mutual followers) |
| **DELETED** | Hidden from everyone except the author and superusers. | Author and admin users only |

---

## Where Visibility Is Applied

| View / Endpoint | Behaviour | Example URL |
|------------------|------------|--------------|
| `stream_view` | Aggregates all posts visible to the logged-in user. | `/stream/` |
| `profile_view` | Displays posts of a specific author, filtered for the viewer. | `/authors/<uuid>/profile/` |
| `entry_detail_view` | Renders a single post if visible to the viewer; otherwise shows an error. | `/authors/<uuid>/posts/<uuid>/` |
| `PostListCreateView` (API) | Returns posts for an author. Should apply visibility filtering if accessed via API. | `/api/authors/<uuid>/entries/` |
| `get_visible_entries()` | Core helper that enforces the rules below. | Imported by multiple views |

---

Example Behaviour
1. Anonymous visitor

Request

GET /authors/3f2e.../profile/


Result

Only PUBLIC posts appear.

FRIENDS or UNLISTED posts are hidden.

2. Follower but not friend

Request

GET /api/authors/3f2e.../entries/


Response

[
  {
    "id": "http://127.0.0.1:8000/api/authors/3f2e/posts/1/",
    "title": "My Public Post",
    "visibility": "PUBLIC"
  },
  {
    "id": "http://127.0.0.1:8000/api/authors/3f2e/posts/2/",
    "title": "Unlisted Thoughts",
    "visibility": "UNLISTED"
  }
]

3. Mutual friends

Request

GET /api/authors/3f2e.../entries/


Response

[
  {"title": "My Public Post", "visibility": "PUBLIC"},
  {"title": "Unlisted Thoughts", "visibility": "UNLISTED"},
  {"title": "Private Reflection", "visibility": "FRIENDS"}
]

4. Author viewing their own posts

Request

GET /api/authors/self-id/entries/


Response

[
  {"title": "My Public Post", "visibility": "PUBLIC"},
  {"title": "Unlisted Thoughts", "visibility": "UNLISTED"},
  {"title": "Private Reflection", "visibility": "FRIENDS"}
]

5. Deleted post

Request

GET /authors/<uuid>/posts/<uuid>/


Response

403 Forbidden — You do not have permission to view this entry.


Only an admin can access deleted posts.