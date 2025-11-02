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
        return obj.render_content()

    def to_representation(self, instance):
        comments_list = instance.comments.all().order_by('-published')[:5]
        comments_data = {
            "type": "comments",
            "id": f"{instance.get_url()}/comments",
            "web": f"{instance.get_web_url()}",
            "page_number": 1,
            "size": 5,
            "count": instance.comments.count(),
            "src": CommentSerializer(comments_list, many=True).data if comments_list else []
        }
        
        likes_list = instance.likes.all().order_by('-published')[:5]
        likes_data = {
            "type": "likes",
            "id": f"{instance.get_url()}/likes",
            "web": f"{instance.get_web_url()}",
            "page_number": 1,
            "size": 50,
            "count": instance.likes.count(),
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
        post.rendered_content = post.render_content()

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
        likes_list = instance.likes.all()[:5]
        comment_likes = {
            "type": "likes",
            "id": f"{instance.get_url()}/likes",
            "web": f"{instance.get_web_url()}/likes",
            "page_number": 1,
            "size": 50,
            "count": instance.likes.count(),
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
        
    def update(self, instance, validated_data):
        """
        When the github URL changes (set, changed, or cleared), automatically
        create a PUBLIC Post announcing the change.
        """
        
        # capture "before"
        old_github = instance.github or ""
        got_github_field = "github" in validated_data

        # normalize browser/JS behaviors: "" -> None (true clear)
        if got_github_field and (validated_data.get("github") or "") == "":
            validated_data["github"] = None

        # -------- case: explicit removal --------
        if got_github_field and validated_data.get("github", None) is None:
            removed = old_github != ""  # only announce if there was one
            # apply other fields first (name / image / desc)
            for k, v in validated_data.items():
                if k != "github":
                    setattr(instance, k, v)
            # clear github + related sync fields explicitly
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

        # -------- case: add/change to a non-empty URL --------
        new_github = validated_data.get("github", instance.github)
        added_or_changed = got_github_field and new_github and (new_github != old_github)

        # apply updates normally (this also lets Author.save() parse github_username)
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
        
        # for attr, value in validated_data.items():
        #     setattr(instance, attr, value)
        # instance.save()

        # # Case 1: user added/changed the GitHub URL
        # if new_github and new_github != old_github:
        #     title = "Updated my GitHub"
        #     content_md = f"**New GitHub profile:** {new_github}"
        #     Post.objects.create(
        #         author=instance,
        #         title=title,
        #         description="Profile update",
        #         content=content_md,
        #         content_type="text/markdown",
        #         visibility=Post.PUBLIC,
        #     )

        # # Case 2 : user removed their GitHub URL
        # elif not new_github and old_github:
        #     title = "Removed my GitHub link"
        #     content_md = f"I removed my GitHub profile URL (was: {old_github})."
        #     Post.objects.create(
        #         author=instance,
        #         title=title,
        #         description="Profile update",
        #         content=content_md,
        #         content_type="text/markdown",
        #         visibility=Post.PUBLIC,
        #     )

        # return instance