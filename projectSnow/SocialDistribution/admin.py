from django.contrib import admin
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from .models import Author, Post, Entry, Comment, Like, RemoteNode, Inbox, UploadedImage

# Register your models here.

# Unregister the default User admin and register our custom one
admin.site.unregister(User)


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    """
    Custom User Admin to prevent making multiple superusers.
    Only u7002 can be a superuser.
    """
    # Override list_display to exclude first_name and last_name
    list_display = ('username', 'email', 'is_superuser', 'is_active')
    list_filter = ('is_superuser', 'is_active')
    
    # Override fieldsets to remove password-based authentication field and unnecessary fields
    def get_fieldsets(self, request, obj=None):
        """Override to remove password-based authentication, permissions, dates, and first/last name"""
        fieldsets = list(super().get_fieldsets(request, obj))
        # Remove any fieldset that might contain password-based authentication
        # Look for fieldset names or fields that indicate password authentication toggle
        filtered_fieldsets = []
        for name, options in fieldsets:
            # Skip fieldsets that are specifically about password authentication
            if name and ('Password' in name and 'authentication' in name.lower()):
                continue
            # Skip Permissions fieldset
            if name == 'Permissions':
                continue
            # Skip Important dates fieldset
            if name == 'Important dates':
                continue
            if 'fields' in options:
                fields = list(options['fields'])
                # Remove any password authentication toggle fields
                fields = [f for f in fields if f not in ['unusable_password', 'password_based_auth']]
                # Remove first_name and last_name from Personal info
                fields = [f for f in fields if f not in ['first_name', 'last_name']]
                # Remove groups and user_permissions
                fields = [f for f in fields if f not in ['groups', 'user_permissions']]
                # Remove last_login and date_joined
                fields = [f for f in fields if f not in ['last_login', 'date_joined']]
                # Remove is_staff
                fields = [f for f in fields if f not in ['is_staff']]
                if fields:
                    filtered_options = options.copy()
                    filtered_options['fields'] = tuple(fields)
                    filtered_fieldsets.append((name, filtered_options))
            else:
                filtered_fieldsets.append((name, options))
        return filtered_fieldsets
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'email'),
        }),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        """Override form to exclude unnecessary fields and make email required"""
        form = super().get_form(request, obj, **kwargs)
        # Remove password-based authentication field from form if it exists
        if hasattr(form, 'base_fields') and form.base_fields:
            # Remove any password authentication toggle fields
            form.base_fields.pop('unusable_password', None)
            form.base_fields.pop('password_based_auth', None)
            # Remove first_name and last_name fields
            form.base_fields.pop('first_name', None)
            form.base_fields.pop('last_name', None)
            # Remove permissions fields
            form.base_fields.pop('groups', None)
            form.base_fields.pop('user_permissions', None)
            # Remove date fields
            form.base_fields.pop('last_login', None)
            form.base_fields.pop('date_joined', None)
            # Remove is_staff field
            form.base_fields.pop('is_staff', None)
            # Make email field required
            if 'email' in form.base_fields:
                form.base_fields['email'].required = True
        return form
    
    def save_model(self, request, obj, form, change):
        """
        Prevent creating or editing superusers.
        Only allow u7002 to remain a superuser.
        Ensure email is provided.
        """
        # Validate email is required
        if not obj.email or not obj.email.strip():
            self.message_user(
                request,
                'Error: Email is required. Please provide an email address.',
                messages.ERROR
            )
            raise ValueError('Email is required')
        
        # Check if trying to make a superuser
        if obj.is_superuser:
            # If it's not u7002, prevent the change
            if obj.username != 'u7002':
                self.message_user(
                    request,
                    'Error: Only the user "u7002" can be a superuser. Superuser privileges were removed.',
                    messages.ERROR
                )
                obj.is_superuser = False
                obj.is_staff = False
        
        super().save_model(request, obj, form, change)
    
    def get_readonly_fields(self, request, obj=None):
        """
        Make is_superuser readonly for all users except when editing u7002
        """
        readonly = list(super().get_readonly_fields(request, obj))
        if obj and obj.username != 'u7002':
            readonly.append('is_superuser')
        return readonly
    
    def has_add_permission(self, request):
        """
        Allow adding users through admin interface, but save_model will prevent creating superusers
        """
        return request.user.is_staff

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    """
    Author Admin for Node Management
    
    Administrators can:
    - Add new authors (create new user accounts)
    - Modify existing authors (update information, approve/reject)
    - Delete authors (remove unwanted users or fix issues)
    """
    list_display = ['author_name', 'get_username', 'get_email', 'is_approved', 'status_badge', 'get_posts_count', 'node_url', 'created_at']
    search_fields = ['author_name', 'user__username', 'user__email']
    list_filter = ['is_approved', 'node_url', 'created_at']
    actions = ['approve_authors', 'reject_authors', 'delete_authors']
    readonly_fields = ['id', 'created_at', 'updated_at', 'get_posts_count', 'get_followers_count', 'get_following_count']
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'author_name', 'user', 'node_url')
        }),
        ('Additional Details', {
            'fields': ('github', 'profile_image')
        }),
        ('Approval Status', {
            'fields': ('is_approved', 'created_at', 'updated_at'),
            'description': 'Manage author account approval status. Only approved authors can log in and use the node.'
        }),
        ('Statistics', {
            'fields': ('get_posts_count', 'get_followers_count', 'get_following_count'),
            'classes': ('collapse',)
        }),
    )
    
    def get_posts_count(self, obj):
        """Display number of posts by this author"""
        if obj.id:
            count = obj.posts.count()
            if count > 0:
                url = reverse('admin:SocialDistribution_post_changelist')
                return format_html('<a href="{}?author__id__exact={}">{} posts</a>', url, obj.id, count)
            return "0 posts"
        return "-"
    get_posts_count.short_description = 'Posts'
    
    def get_followers_count(self, obj):
        """Display number of followers for this author"""
        if obj.id:
            count = obj.followers.filter(status='accepted').count()
            return f"{count} followers"
        return "-"
    get_followers_count.short_description = 'Followers'
    
    def get_following_count(self, obj):
        """Display number of authors this author is following"""
        if obj.id:
            count = obj.following.filter(status='accepted').count()
            return f"{count} following"
        return "-"
    get_following_count.short_description = 'Following'
    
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
    
    def delete_authors(self, request, queryset):
        """Batch delete authors (use with caution)"""
        count = 0
        for author in queryset:
            # Delete associated user if exists (cascade will handle author deletion)
            if author.user:
                author.user.delete()
            else:
                author.delete()
            count += 1
        self.message_user(
            request,
            f'Successfully deleted {count} author(s).',
            messages.SUCCESS
        )
    delete_authors.short_description = 'Delete selected authors (permanent)'
    
    def get_queryset(self, request):
        """Optimize query performance"""
        qs = super().get_queryset(request)
        return qs.select_related('user').prefetch_related('posts', 'followers', 'following')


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


@admin.register(UploadedImage)
class UploadedImageAdmin(admin.ModelAdmin):
    """
    Image Admin for Node Management
    
    Administrators can:
    - View all uploaded images on the node
    - Upload new images for CommonMark content
    - Delete unwanted or problematic images
    - See which author uploaded each image
    - Get markdown reference for using images in CommonMark
    """
    list_display = ['get_thumbnail', 'original_filename', 'get_author_name', 'get_file_size', 'get_markdown_preview', 'uploaded_at']
    list_filter = ['uploaded_at', 'author']
    search_fields = ['original_filename', 'author__author_name', 'image']
    readonly_fields = ['id', 'uploaded_at', 'get_image_preview', 'get_markdown_reference_display']
    fieldsets = (
        ('Image Information', {
            'fields': ('id', 'image', 'original_filename', 'author', 'file_size', 'uploaded_at')
        }),
        ('Preview & Usage', {
            'fields': ('get_image_preview', 'get_markdown_reference_display'),
            'classes': ('collapse',)
        }),
    )
    
    def get_thumbnail(self, obj):
        """Display thumbnail of the image"""
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px; object-fit: contain;" />',
                obj.image.url
            )
        return "-"
    get_thumbnail.short_description = 'Thumbnail'
    
    def get_author_name(self, obj):
        """Display author name or 'Admin' if uploaded by admin"""
        if obj.author:
            url = reverse('admin:SocialDistribution_author_change', args=[obj.author.id])
            return format_html('<a href="{}">{}</a>', url, obj.author.author_name)
        return format_html('<span style="color: #888;">Admin</span>')
    get_author_name.short_description = 'Uploaded By'
    
    def get_file_size(self, obj):
        """Display file size"""
        return obj.get_file_size_display()
    get_file_size.short_description = 'File Size'
    
    def get_markdown_preview(self, obj):
        """Show markdown reference in list view"""
        markdown_ref = obj.get_markdown_reference()
        return format_html('<code style="font-size: 0.85em;">{}</code>', markdown_ref)
    get_markdown_preview.short_description = 'Markdown Reference'
    
    def get_image_preview(self, obj):
        """Display full preview of the image in detail view"""
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 500px; max-height: 500px; object-fit: contain; border: 1px solid #ddd; padding: 10px; border-radius: 4px;" />',
                obj.image.url
            )
        return "No image"
    get_image_preview.short_description = 'Image Preview'
    
    def get_markdown_reference_display(self, obj):
        """Display markdown syntax for using this image"""
        if obj.image:
            markdown_ref = obj.get_markdown_reference()
            return format_html(
                '<code style="font-size: 1em; padding: 10px; background: #f5f5f5; display: block; border-radius: 4px;">{}</code>'
                '<p style="margin-top: 10px; color: #666;">Copy and paste this into your CommonMark content to use this image.</p>',
                markdown_ref
            )
        return "-"
    get_markdown_reference_display.short_description = 'Markdown Reference'
    
    def save_model(self, request, obj, form, change):
        """Save model and set file size if not already set"""
        if not change and obj.image:  # New upload
            obj.image.seek(0)  # Reset file pointer
            obj.file_size = obj.image.size
            if not obj.original_filename:
                obj.original_filename = obj.image.name.split('/')[-1]
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """Optimize query performance"""
        qs = super().get_queryset(request)
        return qs.select_related('author')