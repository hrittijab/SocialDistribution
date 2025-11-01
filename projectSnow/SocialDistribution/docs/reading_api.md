Reading Logic Documentation


The reading system determines how posts, comments, and related content are displayed to users in the Social Distribution platform.
There are no standalone “reading” API endpoints, instead, reading functionality is built into multiple existing endpoints such as /stream/, /authors/<uuid>/profile/, and /api/authors/<uuid>/posts/.

These endpoints internally call shared helpers like get_visible_entries(viewer, owner) to ensure that
visibility rules (PUBLIC, FRIENDS, UNLISTED, DELETED) are followed when displaying posts.

What “Reading” Means

In this context, reading refers to the ability of an author or viewer to fetch or view content that the system deems visible to them.
This includes:
Viewing one’s own stream (/stream/)
Viewing another author’s profile
Viewing a specific post or comment 
Viewing lists of posts, likes, and comments returned by REST API endpoints

Where Reading Is Applied

stream_view: aggregates all posts visible to the logged-in user (public, unlisted, and friend-only posts).	
example: /stream/

profile_view: displays posts authored by a specific user, filtered for the viewer based on visibility.	
example: /authors/<uuid>/profile/

entry_detail_view: displays the full content of a single post, including rendered Markdown and comments.	
example: /authors/<uuid>/posts/<uuid>/

PostListCreateView (GET): returns all posts for a given author, automatically filtered by visibility.	
example: /api/authors/<uuid>/posts/

CommentListView (GET): returns all comments visible to the current viewer for a specific post.	
example: /api/authors/<uuid>/posts/<uuid>/comments/

PostLikesView (GET): returns all likes associated with a given post.	
example: /api/authors/<uuid>/posts/<uuid>/likes/

Reading Behaviour Examples
1. Viewing the Main Stream

Request:

GET /stream/


Result:

Shows all posts visible to the logged-in user.

Public posts from all authors.

Unlisted and friends-only posts from authors the viewer follows or is friends with.

Sorted by most recent first.

2. Viewing an Author’s Profile

Request:

GET /authors/3f2e.../profile/


Result:

Viewer sees all posts by that author they’re allowed to view.

Deleted posts are hidden unless the viewer is an admin.

3. Viewing a Single Post

Request:

GET /authors/3f2e.../posts/abc123/


Response:

{
  "id": "http://127.0.0.1:8000/api/authors/3f2e/posts/abc123/",
  "title": "My Public Post",
  "content": "Hello world!",
  "visibility": "PUBLIC",
  "published": "2025-10-30T22:45:00Z"
}


If the post is DELETED, the response will be a 403 Forbidden unless the user is an admin.

4. Reading Comments

Request:

GET /api/authors/3f2e.../posts/abc123/comments/


Response:

{
  "type": "comments",
  "id": "http://127.0.0.1:8000/api/authors/3f2e/posts/abc123/comments/",
  "count": 3,
  "src": [
    {"author": "Viewer", "comment": "Nice post!"},
    {"author": "Owner", "comment": "Thank you!"}
  ]
}


Comments are filtered based on post visibility:

All comments are visible on public/unlisted posts.

Only friends (mutual followers) or the author can see comments on FRIENDS posts.

5. API-Based Reading (JSON responses)

Request:

GET /api/authors/3f2e.../posts/


Response:

[
  {"title": "Public Post", "visibility": "PUBLIC"},
  {"title": "Unlisted Post", "visibility": "UNLISTED"}
]


This endpoint powers frontend pages like /stream/ and /profile/ under the hood.

6. No Data or Malformed Requests

If an author or post ID doesn’t exist, a 404 Not Found is returned.

Invalid filters (e.g., /stream/?filter=invalid) are ignored gracefully — all posts are shown.

If the viewer isn’t authenticated, /stream/ redirects to the login page.