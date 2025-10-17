from rest_framework import serializers
from .models import Author, Post, Entry, Comment, Like, Following

class AuthorSerializer(serializers.ModelSerializer):
    author_url = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = ['id', 'author_name', 'node_url', 'author_url']

    def get_author_url(self, obj):
        return obj.get_url()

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
    
    # Again, follower and followee rely on Author model
    follower = AuthorSerializer(read_only=True)
    followee = AuthorSerializer(read_only=True)

    # ID of the follower
    follower_id = serializers.PrimaryKeyRelatedField(
        source="follower",
        queryset=Author.objects.all(),
        write_only=True
    )

    # ID of followee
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
            "follow_approved",
            "friend",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        

    def get_friend(self, obj):
        
        # Friends only if both follow each other and both follows are approved
        return Following.objects.filter(
            follower=obj.followee,
            followee=obj.follower,
            follow_approved=True
        ).exists() and obj.follow_approved
    
    def get_post_url(self, obj):
        return obj.get_url()
    

class EntrySerializer(serializers.ModelSerializer):
    entry_url = serializers.SerializerMethodField()

    class Meta:
        model = Entry
        fields = ['id', 'author', 'title', 'content', 'visibility', 'published', 'entry_url']

    def get_entry_url(self, obj):
        return f"{obj.author.node_url}/authors/{obj.author.id}/entries/{obj.id}"


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment objects according to CMPUT 404 spec"""
    author = AuthorSerializer(read_only=True)
    comment_url = serializers.SerializerMethodField()
    entry = serializers.SerializerMethodField()
    web = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = ['type', 'id', 'author', 'comment', 'contentType', 'published', 'comment_url', 'entry', 'web']
        read_only_fields = ['id', 'published']
    
    def get_type(self, obj):
        return "comment"
    
    def get_comment_url(self, obj):
        return obj.get_url()
    
    def get_entry(self, obj):
        return obj.post.get_url()
    
    def get_web(self, obj):
        return obj.get_web_url()
    
    def to_representation(self, instance):
        """Convert field names to match CMPUT 404 spec"""
        representation = super().to_representation(instance)
        representation['type'] = 'comment'
        representation['id'] = instance.get_url()
        representation['contentType'] = instance.content_type
        return representation


class LikeSerializer(serializers.ModelSerializer):
    """Serializer for Like objects according to CMPUT 404 spec"""
    author = AuthorSerializer(read_only=True)
    object = serializers.SerializerMethodField()
    
    class Meta:
        model = Like
        fields = ['type', 'id', 'author', 'published', 'object']
        read_only_fields = ['id', 'published']
    
    def get_object(self, obj):
        return obj.get_object_url()
    
    def to_representation(self, instance):
        """Convert field names to match CMPUT 404 spec"""
        representation = super().to_representation(instance)
        representation['type'] = 'like'
        representation['id'] = instance.get_url()
        return representation
