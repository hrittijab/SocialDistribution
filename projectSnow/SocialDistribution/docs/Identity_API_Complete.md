# Identity APIs 

Base URL (the url which we are using in our project): http://127.0.0.1:8000/
Type: application/json

| Field         | Type          | Example                                  | Purpose                                |
| ------------- | ------------- | ---------------------------------------- | -------------------------------------- |
| `id`          | `uuid`        | `"a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd"` | Stable author identifier on this node. |
| `author_name` | `string`      | `"Shreya"`                               | Display name                           |
| `node_url`    | `string(url)` | `"http://127.0.0.1:8000"`                | Host base for URL building             |

> Canonical URL patterns :  
> - Author JSON: `/authors/{id}/`  
> - Author HTML profile: `/authors/{id}/profile/`

> - id (uuid): the author id
> - author_id (uuid): owner author

## Endpoints

### List Authors
**GET** `/authors/`

**Use** : when you need a directory of all local authors.  
**Do not use** : for cross-node discovery   
**Pagination:** Not enabled by default. If you enable DRF pagination, the response changes to {count, next, previous, results:[...items...]}.

**Response — 200 OK**
```json
[
  {
    "id": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
    "author_name": "Shreya",
    "node_url": "http://127.0.0.1:8000"
  }
]
```
```
curl -s http://127.0.0.1:8000/authors/
```

### Create Author
**POST** `/authors/`

**Use** : when creating a new local author.  

**Response — 200 OK**

Request Body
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

### Retrieve Author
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

}
```
Curl 
```
curl -s http://127.0.0.1:8000/authors/<author_id>/

```
Errors :
400 Bad Request — Unknown ID

### Update Author (Partial)
**PATCH** `/authors/{id}/`

**Use** : when changing one or two fields.

Request Body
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



### Update Author (Partial)
**PATCH** `/authors/{id}/`

**Use** : when changing one or two fields.

Request Body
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




### Replace Author (Full)
**PUT** `/authors/{id}/`

**Use** : when replacing all fields.

Request Body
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


### Delete Author
**DELETE** `/authors/{id}/`

**Use** : when removing a local author (admin)

**Response — 204 No Content**

Curl 
```
curl -s -X DELETE http://127.0.0.1:8000/authors/<author_id>/

```
Errors

404 Not Found — unknown id.


### Public Profile Page (HTML)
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

**GET /authors/{author_id}/posts/ and POST /authors/{author_id}/posts/**

**When to use**

**GET**: show posts belonging to one author (profile feed).

**POST**: create a post for that author.

**Why / why not**

1. Use for profile pages and writing tools.

2. Do not use for global timelines (you do not have an inbox/stream here yet).

**Pagination**: Not enabled by default (same note as above).

**GET /authors/{author_id}/posts/**

**200 Response**
```
[
  {
    "id": "9c2254b5-6c3c-4d02-8a4d-8fbb3e4e6f23",
    "author": "a0d52aa5-cff2-4ba3-9e27-64cc7c5851fd",
    "title": "Hello World",
    "content": "My first distributed post"
  }
]
```

curl
```
curl -s http://127.0.0.1:8000/authors/<author_id>/posts/
```

**POST /authors/{author_id}/posts/**

**Request body**
```
{
  "title": "Hello World",
  "content": "My first distributed post"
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

### How to Enable Pagination (Recommended for /authors/)
projectSnow/settings.py

```
REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10, 
    "PAGE_SIZE_QUERY_PARAM": "page_size",
    "MAX_PAGE_SIZE": 100,
}
```

**Status Codes**

1. 200 OK — success (read/update)

2. 201 Created — success (create)

3. 204 No Content — success (delete)

4. 400 Bad Request — invalid data

5. 404 Not Found — resource missing








## “When / How / Why Not” at a glance

* **Use `/authors/`** to create or list local authors on **this node**.
* **Use `/authors/{id}/`** for profile data as JSON.
* **Use `/authors/{id}/profile/`** for the **public HTML** profile page.
* **Use `/authors/{author_id}/posts/`** to list or create posts for that author.
* **Avoid** using the HTML profile for automated clients.
* **Avoid** sending `author` inside post create requests; the server sets it from the path.
* **Avoid** assuming pagination until you enable it.
