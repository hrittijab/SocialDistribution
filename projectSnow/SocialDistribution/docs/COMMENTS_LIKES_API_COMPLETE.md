

# Comments and Likes API Documentation

## Overview

The Comments and Likes APIs allow users to interact with entries through comments and likes.
---

## Table of Contents

1. [Comments API](#comments-api)
   - [POST /api/comments/create/](#post-apicommentscreate)
   - [DELETE /api/comments/{COMMENT_ID}/delete/](#delete-apicommentscomment_iddelete)
   - [POST /api/comments/{COMMENT_ID}/like/](#post-apicommentscomment_idlike)
   - [GET /api/authors/{AUTHOR_ID}/entries/{ENTRY_ID}/comments/](#get-apiauthorsauthor_identriesentry_idcomments)

2. [Commented API](#commented-api)
   - [GET /api/authors/{AUTHOR_ID}/commented/](#get-apiauthorsauthor_idcommented)
   - [GET /api/authors/{AUTHOR_ID}/commented/{COMMENT_ID}/](#get-apiauthorsauthor_idcommentedcomment_id)

3. [Likes API](#likes-api)
   - [POST /api/likes/](#post-apilikes)
   - [GET /api/authors/{AUTHOR_ID}/entries/{ENTRY_ID}/likes/](#get-apiauthorsauthor_identriesentry_idlikes)

4. [Liked API](#liked-api)
   - [GET /api/authors/{AUTHOR_ID}/liked/](#get-apiauthorsauthor_idliked)
   - [GET /api/authors/{AUTHOR_ID}/liked/{LIKE_ID}/](#get-apiauthorsauthor_idlikedlike_id)

---

# Comments API

## POST /api/comments/create/

### Endpoint Information
- **URL**: `/api/comments/create/`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Authentication**: Required (Django session)

### 1. When the API endpoint should be used

- Creating a comment on an entry that you can access
- Starting discussions on entries

**Do not use this endpoint when:**
- You want to edit an existing comment (delete and add a new comment instead)
- You want to comment on an entry you don't have access to

### 2. How the API endpoint should be used

**Authentication:**
Must be logged in with Django session. Log in via `/login/` first.

**HTTP POST Request:**
```bash
curl -X POST "http://localhost:8000/api/comments/create/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=your_session_id" \
  -d '{
    "post_id": "99999999-9999-9999-9999-999999999999",
    "comment": "This is a sample comment."
  }'
```

**JavaScript (Frontend):**
```javascript
fetch('/api/comments/create/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRFToken': getCookie('csrftoken')
  },
  body: JSON.stringify({
    post_id: '99999999-9999-9999-9999-999999999999',
    comment: 'This is a sample comment.'
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Simple Interface**: Easy to use with just two required fields
- **Comment Count**: Provides updated total comment count


**Should NOT use because:**
- **No Editing**: Cannot modify comments after creation 

### 4. Examples

**Example 1: Create a Simple Comment**

**Request:**
```bash
curl -X POST "http://localhost:8000/api/comments/create/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=abc123..." \
  -d '{
    "post_id": "99999999-9999-9999-9999-999999999999",
    "comment": "sample comment."
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "comment_id": "99999999-9999-9999-9999-999999999999",
  "comment": {
    "id": "99999999-9999-9999-9999-999999999999",
    "author_name": "Carlos",
    "comment": "sample comment.",
    "published": "2025-10-19T20:30:15+00:00",
    "likes_count": 0
  },
  "new_comment_count": 1
}
```


**Example 2: Create Comment - Not Authenticated**

**Request:**
```bash
curl -X POST "http://localhost:8000/api/comments/create/" \
  -H "Content-Type: application/json" \
  -d '{
    "post_id": "99999999-9999-9999-9999-999999999999",
    "comment": "Unauthorized comment"
  }'
```

**Response (302 Found):**
```
HTTP/1.1 302 Found
Location: /login/?next=/api/comments/create/
```
*Redirects to login page*


### 5. JSON Field Documentation

#### Request Fields

- **`post_id`** (UUID string, required)
  - Example: `"99999999-9999-9999-9999-999999999999"`
  - Purpose: The UUID of the entry the comment is supposed to be on. Identifies which entry to attach the comment to.

- **`comment`** (string, required)
  - Example: `"This is a sample comment."`
  - Purpose: Gets the actual content to be displayed in the comment.

#### Response Fields

- **`success`** (boolean)
  - Example: `true`
  - Purpose: Whether the comment was successful or not.

- **`comment_id`** (UUID string)
  - Example: `"99999999-9999-9999-9999-999999999999"`
  - Purpose: The ID of the newly created comment for future reference.

- **`comment`** (object)
  - Purpose: The complete comment object with all details.
  - **`comment.id`** (UUID string)
    - Example: `"99999999-9999-9999-9999-999999999999"`
    - Purpose: Unique identifier for the comment.
  - **`comment.author_name`** (string)
    - Example: `"Carlos"`
    - Purpose: Display name of the comment author.
  - **`comment.comment`** (string)
    - Example: `"This is a sample comment."`
    - Purpose: The comment content.
  - **`comment.published`** (ISO 8601 string)
    - Example: `"2025-10-19T20:30:15+00:00"`
    - Purpose: Timestamp when comment was created.
  - **`comment.likes_count`** (integer)
    - Example: `0`
    - Purpose: Number of likes on this comment (0 for new comments).

- **`new_comment_count`** (integer)
  - Example: `1`
  - Purpose: Total number of comments on the entry after adding this one.

---

## DELETE /api/comments/{COMMENT_ID}/delete/

### Endpoint Information
- **URL**: `/api/comments/<uuid:comment_id>/delete/`
- **Method**: `DELETE`
- **Authentication**: Required (must be comment author)

### 1. When the API endpoint should be used

- Deleting your own comments
- Cleaning up your comment history
- Removing outdated comments

**Do not use this endpoint when:**
- Trying to delete someone else's comment

### 2. How the API endpoint should be used

**HTTP DELETE Request:**
```bash
curl -X DELETE "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/delete/" \
  -H "Cookie: sessionid=your_session_id"
```

**JavaScript (Frontend):**
```javascript
fetch(`/api/comments/${commentId}/delete/`, {
  method: 'DELETE',
  headers: {
    'X-CSRFToken': getCookie('csrftoken')
  }
})
.then(response => response.json())
.then(data => {
  if (data.success) {
    // Remove comment from DOM
    document.getElementById(`comment-${commentId}`).remove();
  }
});
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Clean Deletion**: Permanently removes comment from database
- **Immediate Feedback**: Returns success/failure status

**Should NOT use because:**
- **Permanent Action**: Cannot be undone
- **Limited Access**: Only the author can delete their own comments

### 4. Examples

**Example 1: Successfully Delete Own Comment**

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/delete/" \
  -H "Cookie: sessionid=abc123..."
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Comment deleted successfully"
}
```

**Example 2: Delete Comment - Not Authenticated**

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/delete/"
```

**Response (302 Found):**
```
HTTP/1.1 302 Found
Location: /login/?next=/api/comments/99999999-9999-9999-9999-999999999999/delete/
```

**Example 3: Delete Comment - Wrong Author**

**Request:**
```bash
# User Max tries to delete Carlos's comment
curl -X DELETE "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/delete/" \
  -H "Cookie: sessionid=max_session..."
```

**Response (200 OK):**
```json
{
  "success": false,
  "message": "Permission denied - not your comment"
}
```


### 5. JSON Field Documentation

#### Request Fields
No request body required.

#### Response Fields

- **`success`** (boolean)
  - Example: `true`
  - Purpose: Indicates whether the deletion was successful.

- **`message`** (string)
  - Example: `"Comment deleted successfully"`
  - Purpose: Human-readable status message.

---

## POST /api/comments/{COMMENT_ID}/like/

### Endpoint Information
- **URL**: `/api/comments/<uuid:comment_id>/like/`
- **Method**: `POST`
- **Authentication**: Required

### 1. When the API endpoint should be used

- Liking comments that you can access

**Do not use this endpoint when:**
- You want to like an entry (use POST /api/likes/ instead)
- You already liked the comment (will return error)

### 2. How the API endpoint should be used

**HTTP POST Request:**
```bash
curl -X POST "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/like/" \
  -H "Cookie: sessionid=your_session_id"
```

**JavaScript (Frontend):**
```javascript
fetch(`/api/comments/${commentId}/like/`, {
  method: 'POST',
  headers: {
    'X-CSRFToken': getCookie('csrftoken')
  }
})
.then(response => response.json())
.then(data => {
  if (data.success) {
    // Update like count in UI
    document.getElementById(`like-count-${commentId}`).textContent = data.like_count;
  }
});
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Simple**: No request body needed
- **Real-time Count**: Returns updated like count

**Should NOT use because:**
- **One-time Only**: Cannot like the same comment twice (must unlike first)

### 4. Examples

**Example 1: Successfully Like a Comment**

**Request:**
```bash
curl -X POST "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/like/" \
  -H "Cookie: sessionid=abc123..."
```

**Response (200 OK):**
```json
{
  "success": true,
  "like_id": "99999999-9999-9999-9999-999999999999",
  "like_count": 1,
  "message": "Comment liked successfully"
}
```

**Example 2: Like Comment - Already Liked**

**Request:**
```bash
# User Carlos tries to like the same comment twice
curl -X POST "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/like/" \
  -H "Cookie: sessionid=carlos_session..."
```

**Response (200 OK):**
```json
{
  "success": false,
  "message": "Already liked this comment"
}
```

**Example 3: Like Non-existent Comment**

**Request:**
```bash
curl -X POST "http://localhost:8000/api/comments/99999999-9999-9999-9999-999999999999/like/" \
  -H "Cookie: sessionid=abc123..."
```

**Response (200 OK):**
```json
{
  "success": false,
  "message": "Comment not found"
}
```

### 5. JSON Field Documentation

#### Request Fields
No request body required.

#### Response Fields

- **`success`** (boolean)
  - Example: `true`
  - Purpose: Indicates whether the like was successful.

- **`like_id`** (UUID string)
  - Example: `"99999999-9999-9999-9999-999999999999"`
  - Purpose: The unique identifier of the created like object.

- **`like_count`** (integer)
  - Example: `1`
  - Purpose: Total number of likes on this comment after the operation. Updates UI without additional calls.

- **`message`** (string)
  - Example: `"Comment liked successfully"`
  - Purpose: Human-readable status message.

---

## GET /api/authors/{AUTHOR_ID}/entries/{ENTRY_ID}/comments/

### Endpoint Information
- **URL**: `/api/authors/<uuid:author_id>/entries/<uuid:post_id>/comments/`
- **Method**: `GET`
- **Authentication**: Optional (required for private entries)

### 1. When the API endpoint should be used

- Viewing all comments on a specific entry

**Do not use this endpoint when:**
- You need a single specific comment (use commented endpoint)
- You need comments by a specific author (use /commented/ endpoint)

### 2. How the API endpoint should be used

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/99999999-9999-9999-9999-999999999999/comments/"
```

**JavaScript (Frontend):**
```javascript
fetch(`/api/authors/${authorId}/entries/${entryId}/comments/`)
  .then(response => response.json())
  .then(comments => {
    comments.forEach(comment => {
      // Display each comment
      console.log(comment.comment);
    });
  });
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Complete List**: Returns all comments on the entry
- **Sorted**: Ordered newest first 
- **Like Counts**: Shows likes_count for each comment
- **No Pagination**: All comments returned in one call

**Should NOT use because:**
- **Performance**: Large comment threads may be slow
- **No Filtering**: Cannot filter by author or date range
- **Memory**: Large response for entries with many comments

### 4. Examples

**Example 1: Get Comments on Entry with Multiple Comments**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/99999999-9999-9999-9999-999999999999/comments/"
```

**Response (200 OK):**
```json
[
  {
    "type": "comment",
    "id": "99999999-9999-9999-9999-999999999999",
    "author": {
      "type": "author",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
      "host": "http://127.0.0.1:8000",
      "displayName": "Max",
      "github": "http://github.com/max",
      "profileImage": "",
      "web": "http://127.0.0.1:8000/authors/Max"
    },
    "comment": "Second comment",
    "contentType": "text/plain",
    "published": "2025-10-19T20:35:00+00:00",
    "likes_count": 3
  },
  {
    "type": "comment",
    "id": "99999999-9999-9999-9999-999999999999",
    "author": {
      "type": "author",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
      "host": "http://127.0.0.1:8000",
      "displayName": "Carlos",
      "github": "http://github.com/carlos",
      "profileImage": "",
      "web": "http://127.0.0.1:8000/authors/Carlos"
    },
    "comment": "First comment",
    "contentType": "text/plain",
    "published": "2025-10-19T20:30:00+00:00",
    "likes_count": 5
  }
]
```

**Example 2: Get Comments - Empty List**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/new-entry-id/comments/"
```

**Response (200 OK):**
```json
[]


### 5. JSON Field Documentation

#### Request Fields
No request body.

#### Response Fields (Array of Comment Objects)

- **`type`** (string)
  - Example: `"comment"`
  - Purpose: Object type identifier.

- **`id`** (UUID string)
  - Example: `"99999999-9999-9999-9999-999999999999"`
  - Purpose: Unique identifier for the comment.

- **`author`** (object)
  - Example: See author object below
  - Purpose: Full author information who created the comment.

- **`comment`** (string)
  - Example: `"Great post!"`
  - Purpose: The comment content text.

- **`contentType`** (string)
  - Example: `"text/plain"`
  - Purpose: Content MIME type (text/plain or text/markdown).

- **`published`** (ISO 8601 string)
  - Example: `"2025-10-19T20:30:00+00:00"`
  - Purpose: When the comment was created.

- **`likes_count`** (integer)
  - Example: `5`
  - Purpose: Number of likes this comment has received.
---

# Commented API

## GET /api/authors/{AUTHOR_ID}/commented/

### Endpoint Information
- **URL**: '/api/authors/<uuid:author_id>/commented/'
- **Method**: `GET`
- **Authentication**: Optional

### 1. When the API endpoint should be used

- Getting all comments made by a specific author
- Viewing an author's comment history

**Do not use this endpoint when:**
- You need comments on a specific entry (use entry comments endpoint)
- You need a single comment (use detail endpoint)

### 2. How the API endpoint should be used

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/"
```

**JavaScript (Frontend):**
```javascript
fetch(`/api/authors/${authorId}/commented/`)
  .then(response => response.json())
  .then(comments => {
    comments.forEach(comment => {
      console.log(`${comment.author.displayName}: ${comment.comment}`);
    });
  });
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **User Activity**: See all comments by one user
- **Paginated**: Returns first 5 comments for performance
- **FQID Support**: Proper IDs for federation

**Should NOT use because:**
- **No Filtering**: Cannot filter by date or entry

### 4. Examples

**Example 1: Get Comments by Author**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/"
```

**Response (200 OK):**
```json
[
  {
    "type": "comment",
    "author": {
      "type": "author",
      "id": "http://127.0.0.1:8000/api/authors/456def-e89b-12d3-a456-426614174000",
      "host": "http://127.0.0.1:8000",
      "displayName": "Carlos",
      "github": "http://github.com/carlos",
      "profileImage": "",
      "web": "http://127.0.0.1:8000/authors/Carlos"
    },
    "comment": "Third comment by Carlos",
    "contentType": "text/plain",
    "published": "2025-10-19T20:40:00+00:00",
    "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/comment-id-3...",
    "entry": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/entry-id-2...",
    "web": "http://127.0.0.1:8000/authors/99999999-9999-9999-9999-999999999999/posts/entry-id-2..."
  },
  {
    "type": "comment",
    "author": {
      "type": "author",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
      "displayName": "Carlos",
      "web": "http://127.0.0.1:8000/authors/Carlos"
    },
    "comment": "Second comment by Carlos",
    "contentType": "text/plain",
    "published": "2025-10-19T20:35:00+00:00",
    "id": "http://127.0.0.1:8000/api/authors/456def.../commented/comment-id-2...",
    "entry": "http://127.0.0.1:8000/api/authors/123.../posts/entry-id-1...",
    "web": "http://127.0.0.1:8000/authors/123.../posts/entry-id-1..."
  }
]
```

**Example 2: Get Comments - Author with No Comments**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/"
```

**Response (200 OK):**
```json
[]
```

**Example 3: Pagination - More than 5 Comments**

**Request:**
```bash
# Author has 7 comments total
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/"
```

**Response (200 OK):**
```json
[
  { "type": "comment", "comment": "Comment 7", /* ... */ },
  { "type": "comment", "comment": "Comment 6", /* ... */ },
  { "type": "comment", "comment": "Comment 5", /* ... */ },
  { "type": "comment", "comment": "Comment 4", /* ... */ },
  { "type": "comment", "comment": "Comment 3", /* ... */ }
]
```
*Only first 5 returned, newest first*

### 5. JSON Field Documentation

#### Request Fields
No request body or query parameters.

#### Response Fields (Array of Comment Objects)

- **`type`** (string)
  - Example: `"comment"`
  - Purpose: Always "comment" to identify object type.

- **`author`** (object)
  - Example: See author object below
  - Purpose: Complete author information.

- **`comment`** (string)
  - Example: `"comment"`
  - Purpose: The actual comment text content.

- **`contentType`** (string)
  - Example: `"text/plain"`
  - Purpose: MIME type of content (text/plain or text/markdown).

- **`published`** (ISO 8601 string)
  - Example: `"2025-10-19T20:40:00+00:00"`
  - Purpose: Timestamp when comment was created.

- **`id`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/789..."`
  - Purpose: Fully qualified ID for the comment.

- **`entry`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/abc..."`
  - Purpose: FQID of the entry this comment is on.

- **`web`** (URL string)
  - Example: `"http://127.0.0.1:8000/authors/99999999-9999-9999-9999-999999999999/posts/abc..."`
  - Purpose: HTML page URL to view the comment.

### 6. Additional Notes

**Pagination:** Yes - Returns first 5 comments

**Ordering:** Newest first (DESC by published)
---

## GET /api/authors/{AUTHOR_ID}/commented/{COMMENT_ID}/

### Endpoint Information
- **URL**: `/api/authors/<uuid:author_id>/commented/<uuid:comment_id>/`
- **Method**: `GET`

### 1. When the API endpoint should be used

- Getting a specific comment by a specific author
- Verifying a comment exists and was created by the author
- Retrieving comment details for display

**Do not use this endpoint when:**
- You need all comments by an author (use list endpoint)
- The comment might not be by this author (will return 404)

### 2. How the API endpoint should be used

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/99999999-9999-9999-9999-999999999999/"
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Specific Lookup**: Gets exact comment by exact author

**Should NOT use because:**
- **Single Result**: Only one comment at a time

### 4. Examples

**Example 1: Get Specific Comment**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/99999999-9999-9999-9999-999999999999/"
```

**Response (200 OK):**
```json
{
  "type": "comment",
  "author": {
    "type": "author",
    "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
    "host": "http://127.0.0.1:8000",
    "displayName": "Carlos",
    "github": "http://github.com/carlos",
    "profileImage": "",
    "web": "http://127.0.0.1:8000/authors/Carlos"
  },
  "comment": "Test comment",
  "contentType": "text/plain",
  "published": "2025-10-19T20:30:00+00:00",
  "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/7f8e9d0c...",
  "entry": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/10d46b90...",
  "web": "http://127.0.0.1:8000/authors/99999999-9999-9999-9999-999999999999/posts/10d46b90..."
}
```

**Example 2: Wrong Author**

**Request:**
```bash
# Trying to get Carlos's comment using Charles's author ID
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/99999999-9999-9999-9999-999999999999/"
```

**Response (404 Not Found):**
```json
{
  "error": "No Comment matches the given query."
}
```

### 5. JSON Field Documentation

Same as the array response from `/commented/` endpoint, but returns a single object instead of an array.

---

# Likes API

## POST /api/likes/

### Endpoint Information
- **URL**: `/api/likes/`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Authentication**: Required

### 1. When the API endpoint should be used

- Liking entries that you can access
- Showing appreciation for good content

**Do not use this endpoint when:**
- You want to like a comment (use comment like endpoint)

### 2. How the API endpoint should be used

**Toggle Behavior:** Calling this endpoint on an already-liked entry will **unlike** it.

**HTTP POST Request:**
```bash
curl -X POST "http://localhost:8000/api/likes/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=your_session_id" \
  -d '{
    "post_id": "99999999-9999-9999-9999-999999999999"
  }'
```

**JavaScript (Frontend):**
```javascript
fetch('/api/likes/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRFToken': getCookie('csrftoken')
  },
  body: JSON.stringify({
    post_id: '99999999-9999-9999-9999-999999999999
  })
})
.then(response => response.json())
.then(data => {
  if (data.action === 'liked') {
    // Update UI to show liked state
  } else if (data.action === 'unliked') {
    // Update UI to show unliked state
  }
});
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Toggle Behavior**: Single endpoint for both like and unlike


**Should NOT use because:**
- **Entry-only**: Cannot like comments with this endpoint
- **No Batch**: Can only like one entry at a time

### 4. Examples

**Example 1: Like an Entry**

**Request:**
```bash
curl -X POST "http://localhost:8000/api/likes/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=carlos_session..." \
  -d '{
    "post_id": "99999999-9999-9999-9999-999999999999"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "action": "liked",
  "like_count": 1
}
```

**Example 2: Unlike an Entry (Toggle)**

**Request:**
```bash
# Carlos already liked this entry, calling again will unlike it
curl -X POST "http://localhost:8000/api/likes/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=carlos_session..." \
  -d '{
    "post_id": "99999999-9999-9999-9999-999999999999"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "action": "unliked",
  "like_count": 0
}
```

**Example 3: Multiple Users Like Same Entry**

**Request 1 (Carlos):**
```bash
curl -X POST "http://localhost:8000/api/likes/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=carlos_session..." \
  -d '{"post_id": "99999999-9999-9999-9999-999999999999"}'
```
**Response:** `{"success": true, "action": "liked", "like_count": 1}`

**Request 2 (Max):**
```bash
curl -X POST "http://localhost:8000/api/likes/" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=max_session..." \
  -d '{"post_id": "99999999-9999-9999-9999-999999999999"}'
```
**Response:** `{"success": true, "action": "liked", "like_count": 2}`


### 5. JSON Field Documentation

#### Request Fields

- **`post_id`** (UUID string, required)
  - Example: `"99999999-9999-9999-9999-999999999999"`
  - Purpose: The UUID of the entry to like/unlike. Identifies which entry to like.

#### Response Fields

- **`success`** (boolean)
  - Example: `true`
  - Purpose: Indicates whether the operation succeeded.

- **`action`** (string)
  - Example: `"liked"` or `"unliked"`
  - Purpose: Whether a like was added or removed. Use this to update UI state.

- **`like_count`** (integer)
  - Example: `1`
  - Purpose: Total number of likes on the entry after this operation. Updates UI without additional API call.

### 6. Additional Notes

**Toggle Behavior:** Same user calling twice will unlike the entry


---

## GET /api/authors/{AUTHOR_ID}/entries/{ENTRY_ID}/likes/

### Endpoint Information
- **URL**: `/api/authors/<uuid:author_id>/entries/<uuid:post_id>/likes/`
- **Method**: `GET`
- **Authentication**: Optional

### 1. When the API endpoint should be used

- Getting all likes on a specific entry
- Showing like count with details

**Do not use this endpoint when:**
- You just need the count 
- You need likes by a specific author (use /liked/ endpoint)

### 2. How the API endpoint should be used

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/99999999-9999-9999-9999-999999999999/likes/"
```

**JavaScript (Frontend):**
```javascript
fetch(`/api/authors/${authorId}/entries/${entryId}/likes/`)
  .then(response => response.json())
  .then(likes => {
    likes.forEach(like => {
      console.log(`${like.author.displayName} liked this`);
    });
  });
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Complete List**: All likes on the entry
- **Timestamps**: When each like was created
- **FQIDs**: Proper IDs for federation

**Should NOT use because:**
- **No Pagination**: All likes returned at once
- **Redundant**: Entry object already includes like count

### 4. Examples

**Example 1: Get Likes on Entry**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/99999999-9999-9999-9999-999999999999/likes/"
```

**Response (200 OK):**
```json
[
  {
    "type": "like",
    "author": {
      "type": "author",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
      "host": "http://127.0.0.1:8000",
      "displayName": "Max",
      "github": "",
      "profileImage": "",
      "web": "http://127.0.0.1:8000/authors/Max"
    },
    "published": "2025-10-19T20:45:00+00:00",
    "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/like-id-2...",
    "object": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/10d46b90..."
  },
  {
    "type": "like",
    "author": {
      "type": "author",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
      "host": "http://127.0.0.1:8000",
      "displayName": "Carlos",
      "github": "http://github.com/carlos",
      "profileImage": "",
      "web": "http://127.0.0.1:8000/authors/Carlos"
    },
    "published": "2025-10-19T20:30:00+00:00",
    "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/like-id-1...",
    "object": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/10d46b90..."
  }
]
```

**Example 2: Get Likes - No Likes**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/new-entry-id/likes/"
```

**Response (200 OK):**
```json
[]
```

**Example 3: Get Likes - Non-existent Entry**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/entries/00000000-0000-0000-0000-000000000000/likes/"
```

**Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

### 5. JSON Field Documentation

#### Request Fields
No request body or query parameters.

#### Response Fields (Array of Like Objects)

- **`type`** (string)
  - Example: `"like"`
  - Purpose: Always "like" to identify object type.

- **`author`** (object)
  - Example: See author object below
  - Purpose: Complete author information who created the like.

- **`published`** (ISO 8601 string)
  - Example: `"2025-10-19T20:45:00+00:00"`
  - Purpose: Timestamp when the like was created.

- **`id`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/99999999-9999-9999-9999-999999999999."`
  - Purpose: Fully qualified ID for the like object.

- **`object`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/99999999-9999-9999-9999-999999999999"`
  - Purpose: FQID of the entry that was liked. Identifies what was liked.

### 6. Additional Notes

**Ordering:** Newest first (DESC by published)

---

# Liked API

## GET /api/authors/{AUTHOR_ID}/liked/

### Endpoint Information
- **URL**: `/api/authors/<uuid:author_id>/liked/`
- **Method**: `GET`
- **Authentication**: Optional

### 1. When the API endpoint should be used

- Getting all things (entries and comments) liked by a specific author

**Do not use this endpoint when:**
- You need likes on a specific entry (use entry likes endpoint)
- You need a single like (use detail endpoint)

### 2. How the API endpoint should be used

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/"
```

**JavaScript (Frontend):**
```javascript
fetch(`/api/authors/${authorId}/liked/`)
  .then(response => response.json())
  .then(data => {
    console.log(`Total likes: ${data.count}`);
    data.src.forEach(like => {
      console.log(`Liked: ${like.object}`);
    });
  });
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **User Preferences**: Shows what content user likes
- **Paginated**: First 5 likes for performance

**Should NOT use because:**
- **Limited Results**: Only 5 likes per request

### 4. Examples

**Example 1: Get Author's Likes**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/"
```

**Response (200 OK):**
```json
{
  "type": "likes",
  "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked",
  "web": "http://127.0.0.1:8000/authors/Carlos/liked",
  "page_number": 1,
  "size": 50,
  "count": 3,
  "src": [
    {
      "type": "like",
      "author": {
        "type": "author",
        "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
        "host": "http://127.0.0.1:8000",
        "displayName": "Carlos",
        "github": "http://github.com/carlos",
        "profileImage": "",
        "web": "http://127.0.0.1:8000/authors/Carlos"
      },
      "published": "2025-10-19T20:50:00+00:00",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/like-id-3...",
      "object": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/commented/comment-id..."
    },
    {
      "type": "like",
      "author": {
        "type": "author",
        "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
        "displayName": "Carlos",
        "web": "http://127.0.0.1:8000/authors/Carlos"
      },
      "published": "2025-10-19T20:45:00+00:00",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/like-id-2...",
      "object": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/entry-id-2..."
    },
    {
      "type": "like",
      "author": {
        "type": "author",
        "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999",
        "displayName": "Carlos",
        "web": "http://127.0.0.1:8000/authors/Carlos"
      },
      "published": "2025-10-19T20:30:00+00:00",
      "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/like-id-1...",
      "object": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999./posts/entry-id-1..."
    }
  ]
}
```

**Example 2: Author with No Likes**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/"
```

**Response (200 OK):**
```json
{
  "type": "likes",
  "id": "http://127.0.0.1:8000/api/authors/123e4567.../liked",
  "web": "http://127.0.0.1:8000/authors/Charles/liked",
  "page_number": 1,
  "size": 50,
  "count": 0,
  "src": []
}
```

**Example 3: Pagination - More than 5 Likes**

**Request:**
```bash
# Author has 7 likes total
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/"
```

**Response (200 OK):**
```json
{
  "type": "likes",
  "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked",
  "web": "http://127.0.0.1:8000/authors/Carlos/liked",
  "page_number": 1,
  "size": 50,
  "count": 7,
  "src": [
    { "type": "like", /* Like object 7 - newest */ },
    { "type": "like", /* Like object 6 */ },
    { "type": "like", /* Like object 5 */ },
    { "type": "like", /* Like object 4 */ },
    { "type": "like", /* Like object 3 */ }
  ]
}
```
*Only first 5 returned, count shows total of 7*

### 5. JSON Field Documentation

#### Request Fields
No request body or query parameters.

#### Response Fields

**Likes Object:**

- **`type`** (string)
  - Example: `"likes"`
  - Purpose: Always "likes" to identify this as a likes collection.

- **`id`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/456.../liked"`
  - Purpose: Fully qualified ID for this likes collection.

- **`web`** (URL string)
  - Example: `"http://127.0.0.1:8000/authors/Carlos/liked"`
  - Purpose: HTML page URL for viewing these likes.

- **`page_number`** (integer)
  - Example: `1`
  - Purpose: Current page number (always 1 for now).

- **`size`** (integer)
  - Example: `50`
  - Purpose: Page size limit.

- **`count`** (integer)
  - Example: `3`
  - Purpose: Total number of likes by this author. Tells you how many total items exist.

- **`src`** (array)
  - Example: See below
  - Purpose: Array of like objects (up to 5). The actual like data.

**Individual Like Object in src:**

- **`type`** (string)
  - Example: `"like"`
  - Purpose: Always "like" to identify object type.

- **`author`** (object)
  - Example: See author object below
  - Purpose: Complete author information who created the like.

- **`published`** (ISO 8601 string)
  - Example: `"2025-10-19T20:50:00+00:00"`
  - Purpose: Timestamp when the like was created.

- **`id`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/99999999-9999-9999-9999-999999999999"`
  - Purpose: Fully qualified ID for this specific like.

- **`object`** (URL string FQID)
  - Example: `"http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/99999999-9999-9999-9999-999999999999"`
  - Purpose: FQID of what was liked (entry or comment). Identifies the liked object.

### 6. Additional Notes

**Pagination:** Yes - Returns first 5 likes per request

**Ordering:** Newest first (DESC by published timestamp)

---

## GET /api/authors/{AUTHOR_ID}/liked/{LIKE_ID}/

### Endpoint Information
- **URL**: `/api/authors/<uuid:author_id>/liked/<uuid:like_id>/`
- **Method**: `GET`
- **Authentication**: Optional

### 1. When the API endpoint should be used

- Getting a specific like by a specific author
- Verifying a like exists

**Do not use this endpoint when:**
- You need all likes by an author (use list endpoint)
- The like might not be by this author (will return 404)

### 2. How the API endpoint should be used

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/99999999-9999-9999-9999-999999999999/"
```

### 3. Why the API endpoint should or should not be used

**Should use because:**
- **Specific Lookup**: Gets exact like by exact author
**Should NOT use because:**
- **Single Result**: Only one like at a time

### 4. Examples

**Example 1: Get Specific Like**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/99999999-9999-9999-9999-999999999999/"
```

**Response (200 OK):**
```json
{
  "type": "like",
  "author": {
    "type": "author",
    "id": "http://127.0.0.1:8000/api/authors/456def-e89b-12d3-a456-426614174000",
    "host": "http://127.0.0.1:8000",
    "displayName": "Carlos",
    "github": "http://github.com/carlos",
    "profileImage": "",
    "web": "http://127.0.0.1:8000/authors/Carlos"
  },
  "published": "2025-10-19T20:30:00+00:00",
  "id": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/9a0b1c2d...",
  "object": "http://127.0.0.1:8000/api/authors/99999999-9999-9999-9999-999999999999/posts/10d46b90..."
}
```

**Example 2: Wrong Author**

**Request:**
```bash
# Trying to get Carlos's like using Max's author ID
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/99999999-9999-9999-9999-999999999999/"
```

**Response (404 Not Found):**
```json
{
  "error": "No Like matches the given query."
}
```

**Example 3: Non-existent Like**

**Request:**
```bash
curl -X GET "http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999/liked/00000000-0000-0000-0000-000000000000/"
```

**Response (404 Not Found):**
```json
{
  "error": "No Like matches the given query."
}
```

### 5. JSON Field Documentation

Same as individual like object from `/liked/` list endpoint, but returns a single object instead of an array.


---

## Error Responses

All endpoints use standard HTTP status codes and return JSON error objects:

### Authentication Errors

**Not Authenticated:**
```http
HTTP/1.1 302 Found
Location: /login/?next=/api/...
```
Redirects to login page when authentication is required but not provided.

### Not Found Errors

**Resource Not Found:**
```json
HTTP/1.1 404 Not Found
{
  "detail": "Not found."
}
```

**Custom Not Found:**
```json
HTTP/1.1 200 OK
{
  "success": false,
  "message": "Post not found"
}
```

### Bad Request Errors

**Missing Required Fields:**
```json
HTTP/1.1 200 OK
{
  "success": false,
  "message": "Missing post_id or comment"
}
```

**Permission Denied:**
```json
HTTP/1.1 200 OK
{
  "success": false,
  "message": "Permission denied - not your comment"
}
```

### Server Errors

**Internal Server Error:**
```json
HTTP/1.1 500 Internal Server Error
{
  "error": "Database connection failed"
}
```

---

### References:
Anysphere, Cursor
The following written with completion assistance from Anysphere, Cursor: This is the API specs for comments and likes given by the project description check if the code matches and make any necessary changes
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
The following written with completion assistance from Anysphere, Cursor: The follow button doesnt work and no follow requests are being sent through even with the follow model already implemented, add the necessary fixes.
The following written with completion assistance from Anysphere, Cursor: view all comments doesnt work after the latest pull
The following written with completion assistance from Anysphere, Cursor: post like seem to work but the comment like doesnt. 
The following written with completion assistance from Anysphere, Cursor: check that the front end is talking to the apis and remove/edit duplications

---


