"""
Responses taken from ChatGPT: This is the API specs for comments and likes given by the project description check if the code matches and make any necessary changes
Responses taken from ChatGPT: The follow button doesnt work and no follow requests are being sent through even with the follow model already implemented, add the necessary fixes.
"""
from rest_framework import serializers
from .models import Author, Post, Entry, Comment, Like, Following

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['type', 'id', 'host', 'displayName', 'github', 'profileImage', 'web']
    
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
    post_url = serializers.SerializerMethodField()
    class Meta:
        model = Post
        fields = ['id', 'author', 'title', 'description', 'content', 'image', 'post_url']

    def get_post_url(self, obj):
        return obj.get_url()
    
    def create(self,validated_data):
        '''
        Create and return a new post
        '''
        return Post.objects.create(**validated_data)
        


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
    entry_url = serializers.SerializerMethodField()

    class Meta:
        model = Entry
        fields = ['id', 'author', 'title', 'content', 'visibility', 'published', 'entry_url']

    def get_entry_url(self, obj):
        return f"{obj.author.node_url}/authors/{obj.author.id}/entries/{obj.id}"


class LikeSerializer(serializers.ModelSerializer):
    """Serializer for Like objects according to CMPUT 404 spec"""
    author = AuthorSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = ['type', 'id', 'author', 'published', 'object']
        read_only_fields = ['id', 'published']
    
    def to_representation(self, instance):
        """Convert field names to match CMPUT 404 spec"""
        return {
            "type": "like",
            "author": AuthorSerializer(instance.author).data,
            "published": instance.published.isoformat(),
            "id": instance.get_url(),
            "object": instance.get_object_url()
        }


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment objects according to CMPUT 404 spec"""
    author = AuthorSerializer(read_only=True)
    
    class Meta:
        model = Comment
        fields = ['type', 'id', 'author', 'comment', 'contentType', 'published', 'entry', 'web', 'likes']
        read_only_fields = ['id', 'published']
    
    def to_representation(self, instance):
        """Convert field names to match CMPUT 404 spec"""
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
    """Paginated list of comments according to CMPUT 404 spec"""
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
    """Paginated list of likes according to CMPUT 404 spec"""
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