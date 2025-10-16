from rest_framework import serializers
from .models import Author, Post, Following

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
            "status",       # updated from follow_approved to status
            "friend",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_friend(self, obj):
        # Friends only if both follow each other and both follows are approved
        return Following.objects.filter(
            follower=obj.followee,
            followee=obj.follower,
            status='approved'   # match approved status
        ).exists() and obj.status == 'approved'