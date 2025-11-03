"""
The following written with completion assistance from Anysphere, Cursor: Help me finish the comment and like models so that thye meet the requirements. 
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
ChatGPT 5, OpenAI, 2025-10-30, https://chatgpt.com/c/6904105b-4954-8323-99af-5d52c9766a51
The following written with completion assistance from Anysphere, Cursor: normalize inbox structure to avoid lists in database. if there is any other model using lists fix that. 
The following written with completion assistance from Anysphere, Cursor: these are the inbox api specifications is everything implemented? correct and add anything that still needs to be added. (28 October)
The following written with completion assistance from Anysphere, Cursor: need to fix the login mechanism and add corresponding errors.

"""

from django.db import models
from django.contrib.auth.models import User
import uuid
from datetime import datetime
from django.utils import timezone
from django.utils.html import escape, linebreaks
import commonmark
import bleach
import re




'''
    Author Model:
    Represents a user profile within the network.

    - Uses UUIDs for globally unique author IDs across nodes.
    - Optionally links to a Django User for local authentication but supports remote authors too.
    - Includes node_url to identify the author’s home server.
    - Stores optional GitHub and profile image URLs for richer user metadata.
    - Provides both API and web URLs for consistent cross-node identification.
'''
class Author(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='author')
    author_name = models.CharField(max_length=100, unique=True) 
    node_url = models.URLField(default="http://127.0.0.1:8000")
    github = models.URLField(blank=True, null=True)
    profile_image = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_approved = models.BooleanField(default=False, help_text="Whether this author has been approved by node administrator")
    created_at = models.DateTimeField(default=timezone.now, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    
    github_username = models.CharField(max_length=100, blank=True, null=True)
    last_github_sync = models.DateTimeField(blank=True, null=True)
    github_events_etag = models.CharField(max_length=200, blank=True, null=True)
    
    def save(self, *args, **kwargs):
        if self.github and not self.github_username:
            try:
                self.github_username = self.github.rstrip('/').split('github.com/')[-1].split('/')[0]
            except Exception:
                pass
        super().save(*args, **kwargs)


    def get_url(self):
        return f"{self.node_url}/api/authors/{self.id}"
    
    def get_web_url(self):
        return f"{self.node_url}/authors/{self.author_name}"
    
    def __str__(self):
        return self.author_name
    
class GitHubEvent(models.Model):
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='gh_events')
    event_id = models.CharField(max_length=64, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = [('author', 'event_id')]

'''
    Post Model:
    Defines how posts are stored and shared across the network.

    - Uses UUIDs for globally unique post IDs across servers.
    - Supports multiple content types.
    - Visibility options enforce privacy rules.
    - Separatea API and web URLs for programmatic vs. user-facing access.
    - Orders post by publish date to simplify feed retrieval.
'''

class Post(models.Model):
    # Visibility choices as per CMPUT 404 spec
    PUBLIC = "PUBLIC"
    FRIENDS = "FRIENDS"
    UNLISTED = "UNLISTED"
    DELETED = "DELETED" 

    VISIBILITY_CHOICES = [
        (PUBLIC, "Public"),
        (FRIENDS, "Friends"),
        (UNLISTED, "Unlisted"),
        (DELETED, "Deleted"), 
    ]
    
    # Content type choices as per CMPUT 404 spec
    CONTENT_TYPE_CHOICES = [
        ('text/plain', 'Plain Text'),
        ('text/markdown', 'CommonMark'),
        ('image/png;base64', 'PNG Image'),
        ('image/jpeg;base64', 'JPEG Image'),
        ('application/base64', 'Base64 Image'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=200, null=True, blank=True)
    content = models.TextField(blank=True)
    content_type = models.CharField(max_length=50, choices=CONTENT_TYPE_CHOICES, default='text/plain')
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default=PUBLIC)
    published = models.DateTimeField("published", default=timezone.now)
    image = models.ImageField(upload_to="post_img", blank=True, null=True)

    class Meta:
        ordering = ["-published"]

    def get_url(self):
        return f"{self.author.node_url}/api/authors/{self.author.id}/entries/{self.id}"
    
    def get_web_url(self):
        return f"{self.author.node_url}/authors/{self.author.id}/entries/{self.id}"
    
    @property
    def render_content(self):
        '''Returns HTML-rendered version of the content safely.'''
        if self.content_type == 'text/markdown':
            parser = commonmark.Parser()
            renderer = commonmark.HtmlRenderer()
            ast = parser.parse(self.content or "")
            html = renderer.render(ast)

            # Convert relative img src URLs to absolute MEDIA URLs
            # Only convert relative paths (not absolute paths starting with /, http/https/data URLs)
            # Paths starting with /img/ are already correct and should not be converted
            def convert_img_url(match):
                url = match.group(1)
                # Don't convert if it's already an absolute path starting with /img/
                if url.startswith('/img/'):
                    return match.group(0)  # Keep as is
                # Don't convert absolute paths or external URLs
                if url.startswith('/') or url.startswith('http://') or url.startswith('https://') or url.startswith('data:'):
                    return match.group(0)  # Keep as is
                # Convert relative paths to absolute MEDIA URLs
                return rf'<img src="/img/{url}"'
            
            html = re.sub(
                r'<img src="([^"]+)"',
                convert_img_url,
                html
            )
            
            # sanitize output - allow img tags with src for external URLs
            html = bleach.clean(
                html,
                tags=['p', 'br', 'strong', 'em', 'ul', 'ol', 'li', 'a', 'code', 'pre', 'blockquote', 'h1', 'h2', 'h3', 'img'],
                attributes={
                    'a': ['href', 'title'],
                    'img': ['src', 'alt', 'title', 'style']
                    },
                protocols=['http', 'https', 'data'], #allow linked and base64 images
                strip=True
            )
            
            # Add style to all img tags to limit size and prevent overflow
            # Remove any existing style attribute first, then add our responsive styles
            def add_img_style(match):
                img_tag = match.group(0)
                # Remove existing style attribute if present
                img_tag = re.sub(r'\s+style=["\'][^"\']*["\']', '', img_tag)
                # Add our responsive style before the closing >
                return img_tag.replace('>', ' style="max-width: 100%; max-height: 600px; width: auto; height: auto; object-fit: contain; border-radius: 8px; display: block; margin: 1rem auto;">')
            
            html = re.sub(r'<img[^>]+>', add_img_style, html)
            
            return html
        
        elif self.content_type == 'text/plain':
            return linebreaks(escape(self.content or ""))
        else:
            # Fallback (for images etc.)
            return escape(self.content or "")


    def __str__(self):
        return f"{self.title} ({self.id})"


'''
    Following Model:
    Defines how following, followers and friends are defined between authors in the network:

    - Relies on Author model, since an author will follow another author.
    - If author model is deleted, following will also be deleted since author is the parent class
    - Authors requests to follow another author, and the author receiving the follow request can accept or reject it
    - If two authors follow each other, they are considered friends. This means that they can see friend-only posts
'''
class Following(models.Model):
    follower = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="following")
    followee = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="followers")

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    friend = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'followee')

    def __str__(self):
        return f"{self.follower} → {self.followee} ({self.status})"

    
class Entry(models.Model):
    PUBLIC = "PUBLIC"
    FRIENDS = "FRIENDS"
    UNLISTED = "UNLISTED"
    DELETED = "DELETED"


    VISIBILITY_CHOICES = [
        (PUBLIC, "Public"),
        (FRIENDS, "Friends"),
        (UNLISTED, "Unlisted"),
        (DELETED, "Deleted"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey("Author", on_delete=models.CASCADE, related_name="entries")
    title = models.CharField(max_length=200)
    content = models.TextField()
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default=PUBLIC)
    published = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.visibility})"


class Comment(models.Model):
    CONTENT_TYPE_CHOICES = [
        ('text/plain', 'Plain Text'),
        ('text/markdown', 'Markdown'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='comments')
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='comments')
    comment = models.TextField()
    content_type = models.CharField(max_length=50, choices=CONTENT_TYPE_CHOICES, default='text/plain')
    published = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False, help_text="Soft delete flag for admin review")

    class Meta:
        ordering = ["-published"]

    def get_url(self):
        return f"{self.author.node_url}/api/authors/{self.author.id}/commented/{self.id}"
    
    def get_web_url(self):
        return f"{self.post.get_url()}"

    def __str__(self):
        return f"Comment by {self.author.author_name} on {self.post.title}"


class Like(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='likes', null=True, blank=True)
    comment = models.ForeignKey('Comment', on_delete=models.CASCADE, related_name='likes', null=True, blank=True)
    published = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False, help_text="Soft delete flag for admin review")

    class Meta:
        ordering = ["-published"]
        # Ensure an author can only like a post or comment once
        unique_together = [
            ['author', 'post'],
            ['author', 'comment'],
        ]

    def get_url(self):
        return f"{self.author.node_url}/api/authors/{self.author.id}/liked/{self.id}"
    
    def get_object_url(self):
        """Returns the URL of the object being liked (post or comment)"""
        if self.post:
            return self.post.get_url()
        elif self.comment:
            return self.comment.get_url()
        return None

    def __str__(self):
        if self.post:
            return f"{self.author.author_name} likes post {self.post.title}"
        elif self.comment:
            return f"{self.author.author_name} likes comment {self.comment.id}"
        return f"Like by {self.author.author_name}"


class RemoteNode(models.Model):
    """
    Stores credentials for remote nodes that are allowed to connect to this node.
    Following written with completion assistance from Anysphere., Cursor: help me implement a model that will help with the remode node endpoints as per the requirements
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    display_name = models.CharField(max_length=255, blank=True)
    base_url = models.URLField(unique=True)
    username = models.CharField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_name", "base_url"]

    def __str__(self):
        return self.display_name or self.base_url


class Inbox(models.Model):
    """
    Inbox Model:
    Stores incoming activities (posts, comments, likes, follow requests) for an author.
    Used by remote nodes to send activities to authors on this node.
    
    NOTE: Normalized to avoid storing arrays in database fields per spec requirement.
    Instead of JSONField, we reference the actual Post/Comment/Like/Following objects.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='inbox_items')
    
    # Type of activity (entry, comment, like, follow)
    activity_type = models.CharField(max_length=20, choices=[
        ('entry', 'Entry'),
        ('comment', 'Comment'),
        ('like', 'Like'),
        ('follow', 'Follow'),
    ])
    
    # Normalized references instead of JSON blob (no arrays in DB fields)
    # Exactly one of these should be set based on activity_type
    related_post = models.ForeignKey(
        'Post',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='inbox_notifications'
    )
    related_comment = models.ForeignKey(
        'Comment',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='inbox_notifications'
    )
    related_like = models.ForeignKey(
        'Like',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='inbox_notifications'
    )
    related_follow = models.ForeignKey(
        'Following',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='inbox_notifications'
    )
    
    # When the activity was received
    received_at = models.DateTimeField(auto_now_add=True)
    
    # Whether the activity has been processed
    processed = models.BooleanField(default=False)

    # Remote node that submitted the activity (if applicable)
    source_node = models.ForeignKey(
        RemoteNode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inbox_items"
    )
    
    class Meta:
        ordering = ["-received_at"]
    
    def __str__(self):
        return f"Inbox item {self.activity_type} for {self.author.author_name}"
    
    def get_related_object(self):
        """Get the actual object referenced by this inbox item"""
        if self.related_post:
            return self.related_post
        elif self.related_comment:
            return self.related_comment
        elif self.related_like:
            return self.related_like
        elif self.related_follow:
            return self.related_follow
        return None


class UploadedImage(models.Model):
    """
    Image Model:
    Manages images uploaded to the node for use in CommonMark content.
    
    - Stores images with unique UUID-based filenames
    - Tracks uploader (author) for ownership and admin management
    - Images are accessible via /img/post_img/{filename}
    - Administrators can manage all uploaded images
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='uploaded_images', 
                              null=True, blank=True, help_text="Author who uploaded this image (null if uploaded by admin)")
    image = models.ImageField(upload_to="post_img", help_text="Image file for use in CommonMark content")
    original_filename = models.CharField(max_length=255, blank=True, help_text="Original filename when uploaded")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_size = models.IntegerField(blank=True, null=True, help_text="File size in bytes")
    
    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "Uploaded Image"
        verbose_name_plural = "Uploaded Images"
    
    def __str__(self):
        return f"{self.original_filename or self.image.name} ({self.get_file_size_display()})"
    
    def get_file_size_display(self):
        """Returns human-readable file size"""
        if not self.file_size:
            return "Unknown"
        size = float(self.file_size)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def get_markdown_reference(self):
        """Returns markdown syntax for using this image"""
        return f"![{self.original_filename or 'image'}](/img/{self.image.name})"
