# Node Management

## Database and INDEX design

This project supports two database types:

- **Dev env**: SQLite (`db.sqlite3`)
- **Product env**: Postgres (through `DATABASE_URL`)

### Relational schema

```
User
  └─→ Author (OneToOne)
      ├─→ Post (ForeignKey 1:N)
      │   ├─→ Comment (ForeignKey 1:N)
      │   │   └─→ Like (ForeignKey 1:N)
      │   └─→ Like (ForeignKey 1:N)
      ├─→ Comment (ForeignKey 1:N)
      ├─→ Like (ForeignKey 1:N)
      ├─→ Following (ForeignKey N:M)
      └─→ Inbox (ForeignKey 1:N)
```

#### Tables

1. **auth_user** - User
2. **socialdistribution_author** - Author
3. **socialdistribution_post** - Posts
4. **socialdistribution_comment** - Comments
5. **socialdistribution_like** - Likes
6. **socialdistribution_following** - Following
7. **socialdistribution_inbox** - Inbox

### INDEX

The project implements **19+ database indexes** to optimize all common queries.

#### Author (indexed on status, created_time, and node)
```python
indexes = [
    models.Index(fields=['approval_status']),  
    models.Index(fields=['created_at']),       
    models.Index(fields=['node_url']),         
]
```

#### Post (indexed on author, visibility, latest time)
```python
indexes = [
    models.Index(fields=['author', '-published']),    
    models.Index(fields=['visibility', '-published']), 
    models.Index(fields=['-published']),              
]
```

#### Comment (indexed on author comments, post comments, latest time)
```python
indexes = [
    models.Index(fields=['author', '-published']),  
    models.Index(fields=['post', '-published']),    
    models.Index(fields=['-published']),          
]
```

#### Like (indexed on author, post, comment)
```python
indexes = [
    models.Index(fields=['author', '-published']), 
    models.Index(fields=['post', '-published']),  
    models.Index(fields=['comment', '-published']), 
]
```

#### Following (indexed on follower, followee, follow_time)
```python
indexes = [
    models.Index(fields=['follower', 'status']),   
    models.Index(fields=['followee', 'status']),  
    models.Index(fields=['status', 'created_at']), 
]
```

#### Inbox (indexed on author, type)
```python
indexes = [
    models.Index(fields=['author', '-received_at']),      
    models.Index(fields=['author', 'processed']),       
    models.Index(fields=['activity_type', '-received_at']), 
]
```

### Image Hosting

Images are hosted on the node for use in CommonMark content. Users can upload images which are stored in `media/post_img/` and accessible via `/img/post_img/{filename}`.

**Key Features**:
- Users can upload images (max 10MB, JPEG/PNG/GIF/WebP)
- Images get unique UUID-based filenames
- Images can be referenced in CommonMark using: `![alt](/img/post_img/{filename})`
- Automatic URL conversion in CommonMark rendering
- Administrators can manage all uploaded images

### Soft Delete (Data Retention)

All content deletion uses **soft delete** to preserve data in the database:

- **Posts**: Deleted posts have `visibility = 'DELETED'` but remain in database
- **Comments**: Deleted comments have `is_deleted = True` and `deleted_at` timestamp
- **Likes**: Deleted likes have `is_deleted = True` and `deleted_at` timestamp
- **Authors**: Deleted authors have `approval_status = 'REJECTED'` and `is_active = False`

**Benefits**:
- ✅ All deleted content remains in database for audit and recovery
- ✅ Administrators can view deleted content in Django Admin
- ✅ Queries automatically filter out deleted items from UI/API
- ✅ Data can be restored if needed
- ✅ Historical records preserved for analysis

## RESTful operation

### Management endpoints (`is_superuser=True`)

All management endpoints require superuser permissions.

#### Author Management

**List all authors**
```http
GET /api/admin/authors/
GET /api/admin/authors/?approval_status=pending
GET /api/admin/authors/?approval_status=approved
```

**Create author (admin)**
```http
POST /api/admin/authors/
Content-Type: application/json

{
  "author_name": "New Author",
  "node_url": "http://127.0.0.1:8000",
  "description": "Description",
  "github": "https://github.com/user",
  "profile_image": "https://example.com/image.jpg"
}
```

**Get author details**
```http
GET /api/admin/authors/{id}/
```

**Update author**
```http
PUT /api/admin/authors/{id}/
PATCH /api/admin/authors/{id}/

{
  "author_name": "Updated Name",
  "description": "Updated description"
}
```

**Delete author (soft delete)**
```http
DELETE /api/admin/authors/{id}/
```
- Sets `approval_status` to `rejected`
- Sets associated User's `is_active` to `False`
- Data remains in database

**Approve author**
```http
PATCH /api/admin/authors/{id}/approve/
```

**Reject author**
```http
PATCH /api/admin/authors/{id}/reject/
```

**List pending authors**
```http
GET /api/admin/authors/pending/
```

#### Image Management

**List all images**
```http
GET /api/admin/images/
```

**Delete image**
```http
DELETE /api/admin/images/{filename}/
```

---

### Standard API endpoints (users)

#### Author API

```http
GET    /api/authors/              # List all authors
POST   /api/authors/               # Create author (requires authentication)
GET    /api/authors/{id}/          # Get author details
PUT    /api/authors/{id}/          # Update author (full)
PATCH  /api/authors/{id}/          # Update author (partial)
DELETE /api/authors/{id}/         # Delete author (requires permission)
```

#### Post API

```http
GET    /api/authors/{author_id}/entries/         # List all posts by author
POST   /api/authors/{author_id}/entries/         # Create post
GET    /api/authors/{author_id}/entries/{id}/    # Get post details
PUT    /api/authors/{author_id}/entries/{id}/    # Update post
PATCH  /api/authors/{author_id}/entries/{id}/    # Partial update post
DELETE /api/authors/{author_id}/entries/{id}/    # Delete post (soft delete)
```

#### Comment API

```http
GET  /api/authors/{author_id}/entries/{post_id}/comments/  # Get post's comment list
POST /api/authors/{author_id}/entries/{post_id}/comments/  # Create comment
```

#### Like API

```http
GET  /api/authors/{author_id}/entries/{post_id}/likes/      # Get post's like list
POST /api/authors/{author_id}/likes/create/                 # Create like (post or comment)
```

#### Following API

```http
GET  /api/authors/{author_id}/followers/                     # Get followers list
GET  /api/authors/{author_id}/following/                     # Get following list
POST /api/follow/                                             # Follow/unfollow
```

#### Image Upload API

**Upload image**
```http
POST /api/images/upload/                                      # Upload image for CommonMark content
```
- Uploads image file (max 10MB)
- Returns URL for use in markdown: `![alt](url)`
- Requires authentication
- Creates database record tracking image ownership

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/images/upload/ \
  -H "Cookie: sessionid=..." \
  -F "image=@photo.jpg"
```

**Response (201 Created)**:
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "success": true,
  "filename": "abc123...jpg",
  "original_filename": "photo.jpg",
  "url": "/img/post_img/abc123...jpg",
  "absolute_url": "http://127.0.0.1:8000/img/post_img/abc123...jpg",
  "image": "http://127.0.0.1:8000/img/post_img/abc123...jpg",
  "size": 123456,
  "uploaded_at": "2025-01-15T10:30:00Z",
  "markdown": "![photo.jpg](/img/post_img/abc123...jpg)"
}
```

**List user's images**
```http
GET /api/images/                                              # List all images uploaded by user
```
- Returns paginated list of user's uploaded images
- Requires authentication

**Response**:
```json
{
  "count": 5,
  "results": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "filename": "abc123...jpg",
      "original_filename": "photo.jpg",
      "url": "/img/post_img/abc123...jpg",
      "absolute_url": "http://127.0.0.1:8000/img/post_img/abc123...jpg",
      "image": "http://127.0.0.1:8000/img/post_img/abc123...jpg",
      "size": 123456,
      "content_type": "image/jpeg",
      "uploaded_at": "2025-01-15T10:30:00Z"
    }
  ]
}
```

**Get image details**
```http
GET /api/images/{id}/                                         # Get specific image details
```
- Returns details of a specific uploaded image
- Requires authentication
- Only returns images uploaded by the current user

**Use in CommonMark**:
```markdown
![My Photo](/img/post_img/abc123...jpg)
```

---

### Status codes

- `200 OK` - Success (GET, PUT, PATCH)
- `201 Created` - Created successfully (POST)
- `204 No Content` - Deleted successfully (DELETE)
- `400 Bad Request` - Invalid request parameters
- `403 Forbidden` - Insufficient permissions (requires admin)
- `404 Not Found` - Resource not found
- `405 Method Not Allowed` - HTTP method not allowed

---

## Database maintenance

### SQL query examples

```sql
-- Find pending authors
SELECT a.*, u.username
FROM socialdistribution_author a
LEFT JOIN auth_user u ON a.user_id = u.id
WHERE a.approval_status = 'pending'
ORDER BY a.created_at DESC;

-- Count activity per author
SELECT 
    a.author_name,
    COUNT(DISTINCT p.id) as posts,
    COUNT(DISTINCT c.id) as comments
FROM socialdistribution_author a
LEFT JOIN socialdistribution_post p ON a.id = p.author_id
LEFT JOIN socialdistribution_comment c ON a.id = c.author_id
GROUP BY a.id
ORDER BY posts DESC;
```