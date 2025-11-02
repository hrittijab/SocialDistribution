# Node Management

## Database and INDEX design

This project supports two database types:

- **Dev env**: SQLite (`db.sqlite3`)
- **Product env**: Postgres (through `DATABASE_URL`)

#### Tables

1. **auth_user** - User
2. **socialdistribution_author** - Author
3. **socialdistribution_post** - Posts
4. **socialdistribution_comment** - Comments
5. **socialdistribution_like** - Likes
6. **socialdistribution_following** - Following
7. **socialdistribution_inbox** - Inbox
8. **socialdistribution_remotenode** - Remote Node
9. **socialdistribution_uploadedimage** - Uploaded Images

### INDEX

The project implements **19+ database indexes** to optimize all common queries.

#### Author (indexed on status, created_time, and node)
```python
class Meta:
    indexes = [
        models.Index(fields=['is_approved']),  
        models.Index(fields=['created_at']),       
        models.Index(fields=['node_url']),         
    ]
```

#### Post (indexed on author, visibility, latest time)
```python
class Meta:
    ordering = ["-published"]
    indexes = [
        models.Index(fields=['author', '-published']),    
        models.Index(fields=['visibility', '-published']), 
        models.Index(fields=['-published']),              
    ]
```

#### Comment (indexed on author comments, post comments, latest time)
```python
class Meta:
    ordering = ["-published"]
    indexes = [
        models.Index(fields=['author', '-published']),  
        models.Index(fields=['post', '-published']),    
        models.Index(fields=['-published']),
        models.Index(fields=['is_deleted']),
    ]
```

#### Like (indexed on author, post, comment)
```python
class Meta:
    ordering = ["-published"]
    unique_together = [
        ['author', 'post'],
        ['author', 'comment'],
    ]
    indexes = [
        models.Index(fields=['author', '-published']), 
        models.Index(fields=['post', '-published']),  
        models.Index(fields=['comment', '-published']),
        models.Index(fields=['is_deleted']),
    ]
```

#### Following (indexed on follower, followee, follow_time)
```python
class Meta:
    unique_together = ('follower', 'followee')
    indexes = [
        models.Index(fields=['follower', 'status']),   
        models.Index(fields=['followee', 'status']),  
        models.Index(fields=['status', 'created_at']), 
    ]
```

#### Inbox (indexed on author, type)
```python
class Meta:
    ordering = ["-received_at"]
    indexes = [
        models.Index(fields=['author', '-received_at']),      
        models.Index(fields=['author', 'processed']),       
        models.Index(fields=['activity_type', '-received_at']), 
    ]
```

#### RemoteNode (indexed on base_url, enabled status)
```python
class Meta:
    ordering = ["display_name", "base_url"]
    indexes = [
        models.Index(fields=['base_url']),  # Unique constraint provides index
        models.Index(fields=['enabled']),
    ]
```

#### UploadedImage (indexed on author, upload time)
```python
class Meta:
    ordering = ["-uploaded_at"]
    indexes = [
        models.Index(fields=['author', '-uploaded_at']),
        models.Index(fields=['-uploaded_at']),
    ]
```

## API Endpoints

### Standard User API Endpoints

#### Author API
```http
GET    /api/authors/                      # List all authors
POST   /api/authors/                      # Create author (requires authentication)
GET    /api/authors/{id}/                 # Get author details
PUT    /api/authors/{id}/                 # Update author (full)
PATCH  /api/authors/{id}/                 # Update author (partial)
DELETE /api/authors/{id}/                 # Delete author (requires permission)
```

#### Post/Entry API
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
GET  /api/authors/{author_id}/entries/{post_id}/comments/           # Get post's comment list
POST /api/authors/{author_id}/entries/{post_id}/comments/           # Create comment
GET  /api/entries/<path:entry_fqid>/comments/                       # Get comments by entry FQID
GET  /api/authors/{author_id}/entries/{post_id}/comment/<path:comment_fqid>/  # Get comment by FQID
POST /api/comments/create/                                          # Create comment (local)
DELETE /api/comments/{comment_id}/delete/                           # Delete comment (local)
POST /api/comments/{comment_id}/like/                                # Like comment (local)
POST /api/authors/{author_id}/commented/create/                     # Create commented entry
GET  /api/authors/{author_id}/commented/                            # List author's comments
GET  /api/authors/{author_id}/commented/{comment_id}/                # Get comment detail
GET  /api/authors/<path:author_fqid>/commented/                     # Get comments by author FQID
GET  /api/commented/<path:comment_fqid>/                            # Get comment detail by FQID
```

#### Like API
```http
GET  /api/authors/{author_id}/entries/{post_id}/likes/              # Get post's like list
POST /api/authors/{author_id}/likes/create/                         # Create like (post or comment)
POST /api/likes/                                                    # Like post (local)
GET  /api/entries/<path:entry_fqid>/likes/                          # Get likes by entry FQID
GET  /api/authors/{author_id}/entries/{post_id}/comments/<path:comment_fqid>/likes/  # Get comment likes
GET  /api/authors/{author_id}/liked/                                # List author's likes
GET  /api/authors/{author_id}/liked/{like_id}/                       # Get like detail
GET  /api/authors/<path:author_fqid>/liked/                         # Get likes by author FQID
GET  /api/liked/<path:like_fqid>/                                    # Get like detail by FQID
```

#### Following API
```http
GET  /api/authors/{author_id}/followers/                            # Get followers list
GET  /api/authors/{author_id}/following/                            # Get following list
POST /api/follow/                                                   # Follow/unfollow
POST /api/follow/unfollow/{pk}/                                      # Unfollow (local)
```

#### Inbox API
```http
GET  /api/authors/{author_id}/inbox/                                # Get author's inbox
POST /api/authors/{author_id}/inbox/                                # Send activity to inbox
```

---

### Admin API Endpoints

All admin endpoints require `IsAdminUser` permission (superuser authentication).

#### Author Management
```http
# List and Create
GET  /api/admin/authors/                                             # List all authors
GET  /api/admin/authors/?is_approved=true                           # Filter by approval status
GET  /api/admin/authors/?is_approved=false                           # Get pending authors
POST /api/admin/authors/create/                                     # Create new author (with optional User account)

# Single Author Operations
GET    /api/admin/authors/{id}/                                      # Get author details
PUT    /api/admin/authors/{id}/                                      # Update author (full)
PATCH  /api/admin/authors/{id}/                                      # Update author (partial)
DELETE /api/admin/authors/{id}/                                      # Delete author (permanent)
PATCH  /api/admin/authors/{id}/approve/                              # Approve single author
PATCH  /api/admin/authors/{id}/reject/                               # Reject (unapprove) single author

# Batch Operations
POST /api/admin/authors/batch-approve/                               # Batch approve authors
      # Request: {"author_ids": ["uuid1", "uuid2", ...]}
POST /api/admin/authors/batch-reject/                                # Batch reject authors
      # Request: {"author_ids": ["uuid1", "uuid2", ...]}
```

#### Image Management
```http
# List and Upload
GET  /api/admin/images/                                              # List all uploaded images
GET  /api/admin/images/?author_id={uuid}                             # Filter by author
POST /api/admin/images/                                              # Upload new image (multipart/form-data)
      # Form data: image file (max 10MB, JPEG/PNG/GIF/WebP)
      # Optional: author_id

# Image Operations
GET    /api/admin/images/{id}/                                       # Get image details
DELETE /api/admin/images/{id}/                                       # Delete image
```