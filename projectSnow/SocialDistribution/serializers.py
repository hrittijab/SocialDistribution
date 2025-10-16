from rest_framework import serializers
from .models import Author, Post, Entry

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
        


class EntrySerializer(serializers.ModelSerializer):
    entry_url = serializers.SerializerMethodField()

    class Meta:
        model = Entry
        fields = ['id', 'author', 'title', 'content', 'visibility', 'published', 'entry_url']

    def get_entry_url(self, obj):
        return f"{obj.author.node_url}/authors/{obj.author.id}/entries/{obj.id}"
