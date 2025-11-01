from django.contrib import admin
from .models import Author, Post, Entry, Comment, Like, RemoteNode

# Register your models here.

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['author_name', 'id', 'user', 'node_url']
    search_fields = ['author_name', 'user__username']
    list_filter = ['node_url']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'published', 'id']
    search_fields = ['title', 'content', 'author__author_name']
    list_filter = ['published', 'author']
    date_hierarchy = 'published'


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'visibility', 'published', 'id']
    search_fields = ['title', 'content', 'author__author_name']
    list_filter = ['visibility', 'published', 'author']
    date_hierarchy = 'published'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'comment_preview', 'published', 'id']
    search_fields = ['comment', 'author__author_name', 'post__title']
    list_filter = ['published', 'content_type', 'author']
    date_hierarchy = 'published'
    
    def comment_preview(self, obj):
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment'


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['author', 'get_object', 'published', 'id']
    search_fields = ['author__author_name']
    list_filter = ['published', 'author']
    date_hierarchy = 'published'
    
    def get_object(self, obj):
        if obj.post:
            return f"Post: {obj.post.title}"
        elif obj.comment:
            return f"Comment: {obj.comment.comment[:30]}"
        return "Unknown"
    get_object.short_description = 'Liked Object'


@admin.register(RemoteNode)
class RemoteNodeAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'base_url', 'username', 'enabled', 'created_at']
    list_filter = ['enabled', 'created_at']
    search_fields = ['display_name', 'base_url', 'username']
