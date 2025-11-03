# Identity APIs 

-> Base URL (the url which we are using in our project): http://127.0.0.1:8000/ <br>
-> Type: application/json

**What Identity API gives you**

1. The node’s identity 

2. The author resource (create, read, update, delete).

3. A per-author post feed.


**Canonical rules**

Build all links from the node base (node_url), not from the request host.

1. An author’s canonical URL is:
"{node_url}/authors/{id}/"

2. Public profile (HTML):
"{node_url}/authors/{id}/profile/"
```
Author Object Schema:
{
  "id": "uuid",                     
  "author_name": "string",          
  "node_url": "string (url)"      
}
```
**Each Author object includes:**

1. unique id (UUID) that acts as a stable key for the author,

2. author_name field representing the author’s chosen display name, and

3. node_url that defines the host base for generating canonical links and cross-node iden

* id (uuid): the author id
* author_id (uuid): owner author

## Endpoints

* ### List Authors
**GET** `/authors/`

**Use** : when you need a directory of all local authors.  
**Do not use** : for cross-node discovery   
**Pagination:** Not enabled as of now. 

**200 OK**
```
[
  {
    "id": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
    "author_name": "Mike",
    "node_url": "http://127.0.0.1:8000"
  }
]
```
Curl : 
```
curl -s http://127.0.0.1:8000/authors/
```
**With Pagination it would be like**
```
{ "count": 1, "next": null, "previous": null, "results": [ /* items */ ] }

```
* ### Create Author
**POST** `/authors/`

**Use** : when creating a new local author  

**Response — 200 OK**

Request
``` 
{
  "author_name": "Mike",
  "node_url": "http://127.0.0.1:8000"
}
```
1. author_name — string, **required**

2. node_url — url

Response - 201 created
```
{
  "id": "b2d9c43e-1f38-4a8f-b1d3-4f1bfb2a0f22",
  "author_name": "Mike",
  "node_url": "http://127.0.0.1:8000"
}

```
Curl 
```
curl -s -X POST http://127.0.0.1:8000/authors/ \
  -H "Content-Type: application/json" \
  -d '{"author_name":"Shreya","node_url":"http://127.0.0.1:8000"}'

```
Errors :
400 Bad Request — missing/invalid author_name or node_url.

* ### Retrieve Author
**GET** `/authors/{id}/`

**Use** : when you need JSON for one author (like profile card, links...).

**Response — 200 OK**

``` 
{
  {
  "id": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
  "author_name": "Mike",
  "node_url": "http://127.0.0.1:8000"
}
```
Curl 
```
curl -s http://127.0.0.1:8000/authors/<author_id>/

```
Errors :
400 Bad Request — Unknown ID

* ### Update Author (Partial)
**PATCH** `/authors/{id}/`

**Use** : when changing one or two fields.

Request
``` 
{
  { "author_name": "Mike A." }

}
```

**Response — 200 OK**

``` 
{
  "id": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
  "author_name": "Shreya G.",
  "node_url": "http://127.0.0.1:8000"
}
```
Curl 
```
curl -s -X PATCH http://127.0.0.1:8000/authors/<author_id>/ \
  -H "Content-Type: application/json" \
  -d '{"author_name":"Shreya G."}'
```
Errors

400 Bad Request — invalid field types.
404 Not Found — unknown id.



* ### Update Author (Partial)
**PATCH** `/authors/{id}/`

**Use** : when changing one or two fields.

Request
``` 
{
  { "author_name": "Mike A." }

}
```

**Response — 200 OK**

``` 
{
  "id": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
  "author_name": "Shreya G.",
  "node_url": "http://127.0.0.1:8000"
}
```
Curl 
```
curl -s -X PATCH http://127.0.0.1:8000/authors/<author_id>/ \
  -H "Content-Type: application/json" \
  -d '{"author_name":" Mike A."}'
```
Errors

400 Bad Request — invalid field types.
404 Not Found — unknown id.




* ### Replace Author (Full)
**PUT** `/authors/{id}/`

**Use** : when replacing all fields.

Request
``` 
{
  "author_name": "Shreya",
  "node_url": "http://127.0.0.1:8000"
}

```

**Response — 200 OK -> the replaced author JSON.**
Errors — same as PATCH

Curl 

```
curl -s -X PUT http://127.0.0.1:8000/authors/<author_id>/ \
  -H "Content-Type: application/json" \
  -d '{"author_name":"Mike","node_url":"http://127.0.0.1:8000"}'

```


* ### Delete Author
**DELETE** `/authors/{id}/`

**Use** : when removing a local author (admin)

**Response — 204 No Content**

Curl 
```
curl -s -X DELETE http://127.0.0.1:8000/authors/<author_id>/

```
Errors

404 Not Found — unknown id.


* ### Public Profile Page in HTML
**GET** `/authors/{id}/profile/`

**What it is:** human-friendly public profile page (HTML).
**Use** when you want a linkable profile URL.
**Why not:** don’t scrape this page; use /authors/{id}/ JSON for programmatic access.


Template : 

1. author — the Author object

2. posts — author’s posts (newest first)

Curl 
```
curl -s http://127.0.0.1:8000/authors/<author_id>/profile/
```

* ### GET /authors/{author_id}/posts/ and POST /authors/{author_id}/posts/

**When to use**

**GET**: show posts belonging to one author (profile feed).

**POST**: create a post for that author.

**Why** : Use for profile pages and writing tools.

**why not** : Do not use for global timelines (you do not have an inbox/stream here yet).

**Pagination**: Not enabled.

**GET /authors/{author_id}/posts/**

**200 Response**
```
[
  {
    "id": "9c2254b5-6c3c-4d02-8a4d-8fbb3e4e6f23",
    "author": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
    "title": "Hello World",
    "content": "My first post"
  }
]
```

curl
```
curl -s http://127.0.0.1:8000/authors/<author_id>/posts/
```

**POST /authors/{author_id}/posts/**

**Request **
```
{
  "title": "Hello World",
  "content": "My first post"
}
```

1. Types: title: string (required) 
    content: string 

2. Server behavior: author is taken from the URL, not the JSON.

**201 Response**
```
{```
  "id": "9c2254b5-6c3c-4d02-8a4d-8fbb3e4e6f23",
  "author": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
  "title": "Hello World",
  "content": "My first distributed post"
}
```
curl
```
curl -s -X POST http://127.0.0.1:8000/authors/<author_id>/posts/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Hello World","content":"My first distributed post"}'
```


* ### How to Enable Pagination (Recommended for /authors/)
 in projectSnow/settings.py

```
REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10, 
    "PAGE_SIZE_QUERY_PARAM": "page_size",
    "MAX_PAGE_SIZE": 100,
}
```

**POST /authors/{author_id}/github/sync/**

**When to use** : Use when an author updates their GitHub account and wants to fetch their latest activities. You can also set it up to run periodically or on demand by an admin.

**why not** : Do not use for random GitHub URLs — this works only if the author has linked a valid GitHub account. 

**Authentication**: Required
**Permissions**: Only the same author or a superuser can trigger sync.
Content-Type: application/json

### Request
```
{
  "max_events": 10
}
```
max_events — limit for how many GitHub events to fetch

### 200 Response 
```
{
  "type": "github_sync_result",
  "author": "<url>",
  "count_fetched": 5,
  "count_created": 2,
  "events": [ ... ]
}

```
Curl
```
curl -s -X POST http://127.0.0.1:8000/api/authors/<author_id>/github/sync/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <your_token_here>" \
  -d '{"max_events": 5}'

```


**Status Codes**

1. 200 OK — success (read/update)

2. 201 Created — success (create)

3. 204 No Content — success (delete)

4. 400 Bad Request — invalid data

5. 404 Not Found — resource missing



## Summary

* **Use `/authors/`** to create or list local authors on **this node**.
* **Use `/authors/{id}/`** for profile data as JSON
* **Use `/authors/{id}/profile/`** for the **public profile HTML** profile page.
* **Use `/authors/{author_id}/posts/`** to list or create posts for that author.
  
* **Avoid** using the HTML profile for automated clients.
* **Avoid** sending `author` inside post create requests, the server sets it from the path.
* **Avoid** assuming pagination until you enable it.
