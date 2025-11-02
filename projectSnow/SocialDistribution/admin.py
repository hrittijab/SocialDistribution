from django.contrib import admin
from django.contrib import messages
from django.utils.html import format_html
from .models import Author, Post, Entry, Comment, Like, RemoteNode, Inbox

# Register your models here.

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['author_name', 'get_username', 'get_email', 'is_approved', 'status_badge', 'node_url', 'created_at']
    search_fields = ['author_name', 'user__username', 'user__email']
    list_filter = ['is_approved', 'node_url', 'created_at']
    actions = ['approve_authors', 'reject_authors']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'author_name', 'user', 'node_url')
        }),
        ('Additional Details', {
            'fields': ('description', 'github', 'profile_image')
        }),
        ('Approval Status', {
            'fields': ('is_approved', 'created_at', 'updated_at'),
            'description': 'Manage author account approval status. Only approved authors can log in and use the node.'
        }),
    )
    
    def get_username(self, obj):
        return obj.user.username if obj.user else "Remote Author"
    get_username.short_description = 'Username'
    
    def get_email(self, obj):
        return obj.user.email if obj.user else "-"
    get_email.short_description = 'Email'
    
    def status_badge(self, obj):
        if obj.is_approved:
            return format_html('<span style="color: green; font-weight: bold;">Approved</span>')
        else:
            return format_html('<span style="color: orange; font-weight: bold;">Pending</span>')
    status_badge.short_description = 'Status'
    
    def approve_authors(self, request, queryset):
        """Batch approve authors"""
        count = queryset.update(is_approved=True)
        self.message_user(
            request,
            f'Successfully approved {count} author(s).',
            messages.SUCCESS
        )
    approve_authors.short_description = 'Approve selected authors'
    
    def reject_authors(self, request, queryset):
        """Batch reject authors (mark as unapproved)"""
        count = queryset.update(is_approved=False)
        self.message_user(
            request,
            f'Marked {count} author(s) as unapproved.',
            messages.SUCCESS
        )
    reject_authors.short_description = 'Reject selected authors'
    
    def get_queryset(self, request):
        """Optimize query performance"""
        qs = super().get_queryset(request)
        return qs.select_related('user')


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'visibility', 'published', 'id']
    search_fields = ['title', 'content', 'author__author_name']
    list_filter = ['visibility', 'published', 'author']
    date_hierarchy = 'published'
    
    def get_queryset(self, request):
        """Show all posts including deleted ones for admin review"""
        return super().get_queryset(request)


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'visibility', 'published', 'id']
    search_fields = ['title', 'content', 'author__author_name']
    list_filter = ['visibility', 'published', 'author']
    date_hierarchy = 'published'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'comment_preview', 'is_deleted', 'deleted_badge', 'published', 'id']
    search_fields = ['comment', 'author__author_name', 'post__title']
    list_filter = ['is_deleted', 'published', 'content_type', 'author']
    date_hierarchy = 'published'
    
    def comment_preview(self, obj):
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment'
    
    def deleted_badge(self, obj):
        if obj.is_deleted:
            return format_html('<span style="color: red; font-weight: bold;">DELETED</span>')
        return format_html('<span style="color: green;">Active</span>')
    deleted_badge.short_description = 'Status'
    
    def get_queryset(self, request):
        """Show all comments including deleted ones for admin review"""
        return super().get_queryset(request)


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['author', 'get_object', 'is_deleted', 'deleted_badge', 'published', 'id']
    search_fields = ['author__author_name']
    list_filter = ['is_deleted', 'published', 'author']
    date_hierarchy = 'published'
    
    def get_object(self, obj):
        if obj.post:
            return f"Post: {obj.post.title}"
        elif obj.comment:
            return f"Comment: {obj.comment.comment[:30]}"
        return "Unknown"
    get_object.short_description = 'Liked Object'
    
    def deleted_badge(self, obj):
        if obj.is_deleted:
            return format_html('<span style="color: red; font-weight: bold;">DELETED</span>')
        return format_html('<span style="color: green;">Active</span>')
    deleted_badge.short_description = 'Status'
    
    def get_queryset(self, request):
        """Show all likes including deleted ones for admin review"""
        return super().get_queryset(request)


@admin.register(RemoteNode)
class RemoteNodeAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'base_url', 'username', 'enabled', 'created_at']
    list_filter = ['enabled', 'created_at']
    search_fields = ['display_name', 'base_url', 'username']


@admin.register(Inbox)
class InboxAdmin(admin.ModelAdmin):
    list_display = ['author', 'activity_type', 'get_activity_details', 'source_node', 'processed', 'received_at']
    list_filter = ['activity_type', 'processed', 'source_node', 'received_at']
    search_fields = ['author__author_name']
    date_hierarchy = 'received_at'
    readonly_fields = ['id', 'received_at']
    
    def get_activity_details(self, obj):
        """Show what the activity relates to"""
        if obj.related_post:
            return format_html('<span style="color: blue;">📝 {}</span>', obj.related_post.title[:50])
        elif obj.related_comment:
            return format_html('<span style="color: green;">💬 {}</span>', obj.related_comment.comment[:50])
        elif obj.related_like:
            if obj.related_like.post:
                return format_html('<span style="color: red;">❤️ Post: {}</span>', obj.related_like.post.title[:30])
            elif obj.related_like.comment:
                return format_html('<span style="color: red;">❤️ Comment</span>')
        elif obj.related_follow:
            return format_html('<span style="color: purple;">👤 {} → {}</span>', 
                             obj.related_follow.follower.author_name, 
                             obj.related_follow.followee.author_name)
        return "-"
    get_activity_details.short_description = 'Activity Details'
    
    def get_queryset(self, request):
        """Optimize queries"""
        qs = super().get_queryset(request)
        return qs.select_related('author', 'source_node', 'related_post', 'related_comment', 'related_like', 'related_follow')
