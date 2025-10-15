from rest_framework import serializers
from .models import Author, Post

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
        fields = ['id', 'author', 'title', 'description', 'content','post_url']

    def get_post_url(self, obj):
        return obj.get_url()

    
class AddPostSerializer(serializers.ModelSerializer):
    post_url = serializers.SerializerMethodField()
    class Meta:
        model = Post
        fields = ['id', 'author', 'title', 'description', 'content', 'post_url']

    def create(self, validated_data):
        '''
        Create and return a new post
        '''
        post = Post.objects.create(
            id = validated_data['id'], 
            author = validated_data['author'], 
            title = validated_data['title'],
            description = validated_data['description'],
            content = validated_data['content']
            )