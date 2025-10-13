from rest_framework import serializers
from .models import Author, Post

class AuthorSerializer(serializers.ModelSerializer):
    author_url = serializers.SerializerMethodField()


    class Meta:
        model = Author
        fields = ['id', 'author_name', 'node_url', 'author_url']

    def get_url(self, obj):
        return obj.get_url()

class PostSerializer(serializers.ModelSerializer):
    post_url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'author', 'title', 'content','post_url']

    def get_url(self, obj):
        return f"{obj.author.host}/authors/{obj.author.id}/posts/{obj.id}"
    
class FollowerSerializer(serializers.ModelSerializer):
    pass