from django.shortcuts import render, get_object_or_404
from rest_framework import generics
from .models import Author, Post
from .serializers import AuthorSerializer, PostSerializer
from rest_framework.decorators import api_view
from .models import Author, Post, Following
from .serializers import AuthorSerializer, PostSerializer, FollowingSerializer
from rest_framework.permissions import IsAuthenticated

# Create your views here.
def following(request):
    return render(request, "following.html")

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
        
    
# Following views and Django rest framework API views
def followReqs(request):
    return render(request, "follow_requests.html")


@api_view(['POST'])
class FollowingListView(generics.ListCreateAPIView):
    queryset = Following.objects.all()
    serializer_class = FollowingSerializer
