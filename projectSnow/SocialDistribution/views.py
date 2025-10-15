from django.shortcuts import render, get_object_or_404
from rest_framework import generics
from rest_framework.decorators import api_view
from .models import Author, Post, Following
from .serializers import AuthorSerializer, PostSerializer, FollowingSerializer

# Create your views here.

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
    
# Following views and Django rest framework API views
def following(request):
    return render(request, "following.html")


@api_view(['POST'])
class FollowingListView(generics.ListCreateAPIView):
    queryset = Following.objects.all()
    serializer_class = FollowingSerializer