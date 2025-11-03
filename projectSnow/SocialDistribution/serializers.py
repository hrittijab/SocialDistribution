"""
The following written with completion assistance from Anysphere, Cursor: This is the API specs for comments and likes given by the project description check if the code matches and make any necessary changes
The following written with completion assistance from Anysphere, Cursor: The follow button doesnt work and no follow requests are being sent through even with the follow model already implemented, add the necessary fixes.
The following written with completion assistance from Anysphere, Cursor: Check that the serializers match the API specs given by the project description and make any necessary changes.
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
ChatGPT 5, OpenAI, 2025-10-30, https://chatgpt.com/c/6904105b-4954-8323-99af-5d52c9766a51
"""
from rest_framework import serializers
from .models import Author, Post, Entry, Comment, Like, Following
from django.shortcuts import get_object_or_404, render
import commonmark

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = "__all__"
    
    def to_representation(self, instance):
        return {
            "type": "author",
            "id": instance.get_url(),
            "host": instance.node_url,
            "displayName": instance.author_name,
            "github": instance.github or "",
            "profileImage": instance.profile_image or "",
            "web": instance.get_web_url()
        }

class PostSerializer(serializers.ModelSerializer):
    rendered_content = serializers.SerializerMethodField()
    class Meta:
        model = Post
        fields = ['id', 'title', 'description', 'content', 'content_type', 'visibility', 'image', 'rendered_content']

    def get_rendered_content(self, obj):
        return obj.render_content

    def to_representation(self, instance):
        comments_list = instance.comments.filter(is_deleted=False).order_by('-published')[:5]
        comments_data = {
            "type": "comments",
            "id": f"{instance.get_url()}/comments",
            "web": f"{instance.get_web_url()}",
            "page_number": 1,
            "size": 5,
            "count": instance.comments.filter(is_deleted=False).count(),
            "src": CommentSerializer(comments_list, many=True).data if comments_list else []
        }
        
        likes_list = instance.likes.filter(is_deleted=False).order_by('-published')[:5]
        likes_data = {
            "type": "likes",
            "id": f"{instance.get_url()}/likes",
            "web": f"{instance.get_web_url()}",
            "page_number": 1,
            "size": 50,
            "count": instance.likes.filter(is_deleted=False).count(),
            "src": LikeSerializer(likes_list, many=True).data if likes_list else []
        }
        
        return {
            "type": "entry",
            "id": instance.get_url(),
            "title": instance.title,
            "web": instance.get_web_url(),
            "description": instance.description or "",
            "contentType": instance.content_type,
            "content": instance.content,
            "author": AuthorSerializer(instance.author).data,
            "comments": comments_data,
            "likes": likes_data,
            "published": instance.published.isoformat(),
            "visibility": instance.visibility
        }
    
    def create(self, validated_data):
        """Create and return a new post, converting markdown if needed"""
        post = Post.objects.create(**validated_data)
        post.rendered_content = post.render_content

        return post
        


class FollowingSerializer(serializers.ModelSerializer):
    
    # Nested representation of follower and followee
    follower = AuthorSerializer(read_only=True)
    followee = AuthorSerializer(read_only=True)

    # IDs for creating/updating follow relationships
    follower_id = serializers.PrimaryKeyRelatedField(
        source="follower",
        queryset=Author.objects.all(),
        write_only=True
    )

    followee_id = serializers.PrimaryKeyRelatedField(
        source="followee",
        queryset=Author.objects.all(),
        write_only=True
    )

    friend = serializers.SerializerMethodField()

    class Meta:
        model = Following
        fields = [
            "id",
            "follower",
            "followee",
            "follower_id",
            "followee_id",
            "status",       
            "friend",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        

    def get_friend(self, obj):

        # Friends only if both follow each other and both follows are approved
        return Following.objects.filter(
            follower=obj.followee,
            followee=obj.follower,
            status='approved'  
        ).exists() and obj.status == 'approved'
    

class EntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Entry
        fields = ['id', 'title', 'content', 'visibility']

    def to_representation(self, instance):
        return {
            "type": "entry",
            "id": f"{instance.author.node_url}/api/authors/{instance.author.id}/entries/{instance.id}",
            "title": instance.title,
            "web": f"{instance.author.node_url}/authors/{instance.author.id}/entries/{instance.id}",
            "description": "",
            "contentType": "text/plain",
            "content": instance.content,
            "author": AuthorSerializer(instance.author).data,
            "comments": {
                "type": "comments",
                "id": f"{instance.author.node_url}/api/authors/{instance.author.id}/entries/{instance.id}/comments",
                "web": f"{instance.author.node_url}/authors/{instance.author.id}/entries/{instance.id}",
                "page_number": 1,
                "size": 5,
                "count": 0,
                "src": []
            },
            "likes": {
                "type": "likes",
                "id": f"{instance.author.node_url}/api/authors/{instance.author.id}/entries/{instance.id}/likes",
                "web": f"{instance.author.node_url}/authors/{instance.author.id}/entries/{instance.id}",
                "page_number": 1,
                "size": 50,
                "count": 0,
                "src": []
            },
            "published": instance.published.isoformat(),
            "visibility": instance.visibility
        }


class LikeSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = ['id', 'author', 'published', 'post', 'comment']
        read_only_fields = ['id', 'published']
    
    def to_representation(self, instance):
        return {
            "type": "like",
            "author": AuthorSerializer(instance.author).data,
            "published": instance.published.isoformat(),
            "id": instance.get_url(),
            "object": instance.get_object_url()
        }


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    
    class Meta:
        model = Comment
        fields = ['type', 'id', 'author', 'comment', 'contentType', 'published', 'entry', 'web', 'likes']
        read_only_fields = ['id', 'published']
    
    def to_representation(self, instance):
        likes_list = instance.likes.filter(is_deleted=False)[:5]
        comment_likes = {
            "type": "likes",
            "id": f"{instance.get_url()}/likes",
            "web": f"{instance.get_web_url()}/likes",
            "page_number": 1,
            "size": 50,
            "count": instance.likes.filter(is_deleted=False).count(),
            "src": LikeSerializer(likes_list, many=True).data
        }
        
        return {
            "type": "comment",
            "author": AuthorSerializer(instance.author).data,
            "comment": instance.comment,
            "contentType": instance.content_type,
            "published": instance.published.isoformat(),
            "id": instance.get_url(),
            "entry": instance.post.get_url(),
            "web": instance.get_web_url(),
            "likes": comment_likes
        }


class CommentsSerializer(serializers.Serializer):
    type = serializers.CharField(default="comments", read_only=True)
    id = serializers.CharField()
    web = serializers.CharField()
    page_number = serializers.IntegerField(default=1)
    size = serializers.IntegerField(default=5)
    count = serializers.IntegerField()
    src = CommentSerializer(many=True)
    
    def to_representation(self, instance):
        return {
            "type": "comments",
            "id": instance.get('id'),
            "web": instance.get('web'),
            "page_number": instance.get('page_number', 1),
            "size": instance.get('size', 5),
            "count": instance.get('count'),
            "src": CommentSerializer(instance.get('src', []), many=True).data
        }


class LikesSerializer(serializers.Serializer):
    type = serializers.CharField(default="likes", read_only=True)
    id = serializers.CharField()
    web = serializers.CharField()
    page_number = serializers.IntegerField(default=1)
    size = serializers.IntegerField(default=50)
    count = serializers.IntegerField()
    src = LikeSerializer(many=True)
    
    def to_representation(self, instance):
        return {
            "type": "likes",
            "id": instance.get('id'),
            "web": instance.get('web'),
            "page_number": instance.get('page_number', 1),
            "size": instance.get('size', 50),
            "count": instance.get('count'),
            "src": LikeSerializer(instance.get('src', []), many=True).data
        }


def author_public_profile(request, author_id):

    author = get_object_or_404(Author, pk=author_id)
    posts = Post.objects.filter(author=author, visibility=Post.PUBLIC).order_by('-published')
    
    for p in posts:
        p.comments_count = p.comments.count()
        p.likes_count = p.likes.count()
    return render(request, 'profile.html', {
        'profile_author': author,
        'posts': posts,
        'follow_status': None, 'followers_count': None, 'following_count': None,
    })

class AuthorWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["author_name","description", "github", "profile_image"]
        extra_kwargs = {
            "github": {"required": False, "allow_null": True, "allow_blank": True},
            "profile_image": {"required": False, "allow_null": True, "allow_blank": True},
            "description": {"required": False, "allow_null": True, "allow_blank": True},
        }
        
    def validate_author_name(self, value):
        existing = Author.objects.filter(author_name=value)
        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise serializers.ValidationError("This display name is already taken.")
        return value
        
    def validate(self, data):
        for f in ["github", "profile_image", "description"]:
            if f in data and data[f] == "":
                data[f] = None
        return data
        
    def update(self, instance, validated_data):
        
        old_github = instance.github or ""
        got_github_field = "github" in validated_data


        if got_github_field and (validated_data.get("github") or "") == "":
            validated_data["github"] = None


        if got_github_field and validated_data.get("github", None) is None:
            removed = old_github != "" 

            for k, v in validated_data.items():
                if k != "github":
                    setattr(instance, k, v)

            instance.github = None
            instance.github_username = None
            instance.github_events_etag = None
            instance.save(update_fields=[
                "author_name", "profile_image", "description",
                "github", "github_username", "github_events_etag"
            ])

            if removed:
                Post.objects.create(
                    author=instance,
                    title="Removed my GitHub link",
                    description="Profile update",
                    content=f"I removed my GitHub profile URL (was: {old_github}).",
                    content_type="text/markdown",
                    visibility=Post.PUBLIC,
                )
            return instance

        new_github = validated_data.get("github", instance.github)
        added_or_changed = got_github_field and new_github and (new_github != old_github)

        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()

        if added_or_changed:
            Post.objects.create(
                author=instance,
                title="Updated my GitHub",
                description="Profile update",
                content=f"**New GitHub profile:** {new_github}",
                content_type="text/markdown",
                visibility=Post.PUBLIC,
            )

        return instance


class AuthorAdminSerializer(serializers.ModelSerializer):
    """
    Serializer for admin operations on authors.
    Includes approval status and extended fields.
    """
    class Meta:
        model = Author
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def to_representation(self, instance):
        """Custom representation for admin API"""
        data = {
            'id': str(instance.id),
            'author_name': instance.author_name,
            'node_url': instance.node_url,
            'github': instance.github or '',
            'profile_image': instance.profile_image or '',
            'description': instance.description or '',
            'is_approved': instance.is_approved,
            'created_at': instance.created_at.isoformat() if instance.created_at else None,
            'updated_at': instance.updated_at.isoformat() if instance.updated_at else None,
        }
        
        if instance.user:
            data['user'] = {
                'username': instance.user.username,
                'email': instance.user.email
            }
        else:
            data['user'] = None
            
        return data


class AuthorApprovalSerializer(serializers.Serializer):
    """
    Simple serializer for approval operations.
    """
    author_ids = serializers.ListField(
        child=serializers.UUIDField(),
        help_text="List of author UUIDs to approve/reject"
    )


class UploadedImageSerializer(serializers.ModelSerializer):
    """
    Serializer for uploaded images (admin and user access).
    """
    url = serializers.SerializerMethodField()
    absolute_url = serializers.SerializerMethodField()
    markdown_reference = serializers.SerializerMethodField()
    author_name = serializers.SerializerMethodField()
    
    class Meta:
        from .models import UploadedImage
        model = UploadedImage
        fields = ['id', 'image', 'original_filename', 'uploaded_at', 'file_size', 
                 'author', 'author_name', 'url', 'absolute_url', 'markdown_reference']
        read_only_fields = ['id', 'uploaded_at', 'file_size']
    
    def get_url(self, obj):
        """Get relative URL for the image"""
        if obj.image:
            return f"/img/{obj.image.name}"
        return None
    
    def get_absolute_url(self, obj):
        """Get absolute URL for the image"""
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
        return None
    
    def get_markdown_reference(self, obj):
        """Get markdown reference for using the image"""
        return obj.get_markdown_reference()
    
    def get_author_name(self, obj):
        """Get author name or 'Admin'"""
        if obj.author:
            return obj.author.author_name
        return "Admin"


class RemoteNodeSerializer(serializers.ModelSerializer):
    """
    Serializer for remote node management.
    """
    password = serializers.CharField(write_only=True, required=False, 
                                     help_text="Password (write-only, never returned)")
    
    class Meta:
        from .models import RemoteNode
        model = RemoteNode
        fields = ['id', 'display_name', 'base_url', 'username', 'password', 
                 'enabled', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def to_representation(self, instance):
        """Don't return password in response"""
        data = super().to_representation(instance)
        if 'password' in data:
            del data['password']
        return data


class NodeStatisticsSerializer(serializers.Serializer):
    """
    Serializer for node statistics.
    """
    total_authors = serializers.IntegerField()
    approved_authors = serializers.IntegerField()
    pending_authors = serializers.IntegerField()
    total_posts = serializers.IntegerField()
    total_comments = serializers.IntegerField()
    total_likes = serializers.IntegerField()
    total_uploaded_images = serializers.IntegerField()
    remote_nodes_count = serializers.IntegerField()
    enabled_remote_nodes = serializers.IntegerField()