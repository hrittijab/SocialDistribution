from django.shortcuts import render, get_object_or_404
from rest_framework import generics, permissions
from .models import Author, Entry
from .serializers import AuthorSerializer, PostSerializer, EntrySerializer
from .visibility_utils import get_visible_entries


class AuthorListView(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class AuthorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author).order_by('-published')

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        serializer.save(author=author)

class PostDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author)
        
class VisibleEntriesView(generics.ListAPIView):
    serializer_class = EntrySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        viewer = self.request.user if self.request.user.is_authenticated else None
        return get_visible_entries(viewer, author)