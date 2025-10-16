from django.db import models
import uuid
from datetime import datetime

# Create your models here.

class Author(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author_name = models.CharField(max_length=100) 
    node_url = models.URLField(default="http://127.0.0.1:8000")

    def get_url(self):
        return f"{self.node_url}/authors/{self.id}"

    
    def __str__(self):
        return self.author_name


class Post(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=200, null=True)
    content = models.TextField(blank=True)
    published = models.DateTimeField("published", default=datetime.now())
    image = models.ImageField(upload_to="post_img", blank=True, null=True)

    class Meta:
        ordering = ["-published"]

    def get_url(self):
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