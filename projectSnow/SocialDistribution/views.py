from django.shortcuts import render, get_object_or_404
from rest_framework import generics, permissions
from rest_framework.decorators import api_view
from .models import Author, Post, Following, Entry
from .serializers import AuthorSerializer, PostSerializer, FollowingSerializer, EntrySerializer
from rest_framework.permissions import IsAuthenticated
from .visibility_utils import get_visible_entries


# Create your views here.

def home(request):
    return render(request, "home.html")

def stream(request):
    return render(request, "stream.html")

def profile(request):
    return render(request, "profile.html")

def login(request):
    return render(request, "login.html")

def signup(request):
    return render(request, "signup.html")

# Following views and Django rest framework API views
def followReqs(request):
    return render(request, "follow_requests.html")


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

class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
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


@api_view(['POST'])
class FollowingListView(generics.ListCreateAPIView):
    queryset = Following.objects.all()
    serializer_class = FollowingSerializer
