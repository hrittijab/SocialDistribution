
from django.db import models
from django.contrib.auth.models import User
import uuid
from datetime import datetime

# Create your models here.

class Author(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='author')
    author_name = models.CharField(max_length=100) 
    node_url = models.URLField(default="http://127.0.0.1:8000")
    github = models.URLField(blank=True, null=True)
    profile_image = models.URLField(blank=True, null=True)

    def get_url(self):
        return f"{self.node_url}/api/authors/{self.id}"
    
    def get_web_url(self):
        return f"{self.node_url}/authors/{self.author_name}"
    
    def __str__(self):
        return self.author_name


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
        ('text/html', 'HTML'),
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
    published = models.DateTimeField("published", default=datetime.now())
    image = models.ImageField(upload_to="post_img", blank=True, null=True)

    class Meta:
        ordering = ["-published"]

    def get_url(self):
        return f"{self.author.node_url}/api/authors/{self.author.id}/posts/{self.id}"
    
    def get_web_url(self):
        return f"{self.author.node_url}/authors/{self.author.id}/posts/{self.id}"

    def __str__(self):
        return f"{self.title} ({self.id})"


class Following(models.Model):

    # Follower and Followee attributes rely on author.
    follower = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="following")
    followee = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="followers")

    # Status choices for follow requests
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")


    # Add current date upon first creation
    created_at = models.DateTimeField(auto_now_add=True)

    # Check if follower and followee are friends
    friend = models.BooleanField(default=False)
        
    def __str__(self):
        return f"Follower: {self.follower}, Followee: {self.followee}"
    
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
            return self.comment.get_web_url()
        return None

    def __str__(self):
        if self.post:
            return f"{self.author.author_name} likes post {self.post.title}"
        elif self.comment:
            return f"{self.author.author_name} likes comment {self.comment.id}"
        return f"Like by {self.author.author_name}"


