# Posting API

## Overview

The Posting API allows authors to create entries, edit entries, and soft delete entries. By soft deletion, I mean it doesn't actually leave the database until a superuser deletes it, but still does not display for other users. It will return a `204_NO_CONTENT` status.

Base URL: http://127.0.0.1:8000/

# API for creating an entry
**URL:** `api/authors/<uuid:author_id>/entries/`
**Methods:** `GET, POST`
**Authentication Required**

**When to use this API**
Use when a logged-in author wants to create an entry.

**When not to use this API**
Do not use if no author_id is found.

## Request Body
| Field        | Type       | Example                          | Purpose                                        |
|--------------|------------|----------------------------------|------------------------------------------------|
|`author`      |`Author`    |`Author1`                         |Author object associated with the entry         |
|`title`       |`string`    |`Post Title`                      |Title of the entry                              |
|`description` |`string`    |`Post Description`                |Description of the entry                        |
|`content`     |`string`    |`Post Content`                    |Content of the entry                            |
|`content_type`|`string`    |`plain/text`                      |How the entry is presented                      |
|`visibility`  |`string`    |`PUBLIC`                          |Who can see the entry                           |
|`published`   |`datetime`  |`2025-00-00T00:00:00.000000+00:00`|Shows when the entry was published              |
|`image`       |`imageField`|`image.jpg`                       |Allows the user to create an entry with an image|

## Example Request
curl -X POST http://127.0.0.1:8000/api/authors/a1b2c3d4.../entries/ \
    -H "Content-Type: application/json" \
    -d '{
        "title": Title,
        "description": Description,
        "content": Content,
        "content_type": plain/text,
        "visibility": PUBLIC,
        "image": null
    }'

## Success Response (200)
{
    'type": "entry",
    "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
    "title": "Title",
    "web": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
    "description": "Description",
    "content_type": "text/plain",
    "content": "Content",
    "author": {
            "type": "author",
            "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4...",
            "host": "http://127.0.0.1:8000",
            "displayName": "Author1",
            "github": "",
            "profileImage": "",
            "web": "http://127.0.0.1:8000/authors/Author1"
        },
        "comments": {
            "type": "comments",
            "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb.../comments",
            "web": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
            "page_number": 1,
            "size": 5,
            "count": 0,
            "src": []
        },
        "likes": {
            "type": "likes",
            "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb.../likes",
            "web": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
            "page_number": 1,
            "size": 50,
            "count": 0,
            "src": []
        },
    "published": "2025-00-00:00:00:00.000000+00:00",
    "visibility": "PUBLIC",
    "image": "null"
}

## Errors
404 Not Found: Author ID in the URL does not exist
400 Bad Request: Missing or invalid fields in request data
405 Method Not allowed: Invalid HTTP method for this endpoint

# API for editing and soft-deleting post
**URL:** `api/authors/<uuid:author_id>/entries/<uuid:pk>/`
**Methods:**
`GET, PUT, PATCH, DELETE`
**Authentication Required**

**When to use this API**
Use when a logged-in author wants to edit or delete their entry.

**When not to use this API**
Do not use if no author_id is found.
Do not use to create an entry.

## Example Request For Edit:
curl -X PUT/PATCH http://127.0.0.1:8000/api/authors/a1b2c3d4.../entries/12aaa34bbb/ \
    -H "Content-Type: application/json" \
    -d '{
        "title": New Title,
        "description": Description,
        "content": New Content,
        "content_type": plain/text,
        "visibility": PUBLIC,
        "image": null
    }'

## Success Response For Edit (200)
{
    'type": "entry",
    "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
    "title": "New Title",
    "web": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
    "description": "Description",
    "content_type": "text/plain",
    "content": "New Content",
    "author": {
            "type": "author",
            "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4...",
            "host": "http://127.0.0.1:8000",
            "displayName": "Author1",
            "github": "",
            "profileImage": "",
            "web": "http://127.0.0.1:8000/authors/Author1"
        },
        "comments": {
            "type": "comments",
            "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb.../comments",
            "web": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
            "page_number": 1,
            "size": 5,
            "count": 0,
            "src": []
        },
        "likes": {
            "type": "likes",
            "id": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb.../likes",
            "web": "http://127.0.0.1:8000/api/authors/a1b2c3d4.../posts/12aaa34bbb...",
            "page_number": 1,
            "size": 50,
            "count": 0,
            "src": []
        },
    "published": "2025-00-00:00:00:00.000000+00:00",
    "visibility": "PUBLIC",
    "image": "null"
}
 - Note: Updating the post changes the published date.

## Errors
404 Not Found: author_id or post_id doesn't exist
400 Bad Request: Invalid update data
405 Method Not Allowed: Invalid method for this view

## Example Request For Deleting
curl -X DELETE http://127.0.0.1:8000/api/authors/a1b2c3d4.../entries/12aaa34bbb/ \
    -H "Content-Type: application/json" 

## Success Response for Delete (204)
 - Note: There will be no body because it has been deleted

## Errors
404 Not found: Post doesn't exist
405 Method not allowed: Invalid method for this view.

# All Status Codes
200 Success (GET/POST/PUT/PATCH)
204 No Content (DELETE)

400 Bad Request
404 Not Found
405 Method Not Allowed

## Summary of posting API endpoints
Use `/api/authors/<uuid:author_id>/entries/` 
to list current entries and create entries
Use `/api/authors/<uuid:author_id>/entries/<uuid:pk>` 
to list current entries and edit or delete entries

