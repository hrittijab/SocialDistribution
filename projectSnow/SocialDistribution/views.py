from django.shortcuts import render, get_object_or_404
from rest_framework import generics, status
from django.http import JsonResponse
from .models import Author, Post
from .serializers import AuthorSerializer, PostSerializer
from rest_framework.decorators import api_view
from .models import Author, Post, Following
from .serializers import AuthorSerializer, PostSerializer, FollowingSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import timedelta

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

def follow_requests_view(request):
    follow_requests = Following.objects.filter(followee=request.user.author)
    context = {
        "follow_requests": follow_requests,
        "pending_count": follow_requests.filter(status="pending").count(),
        "accepted_count": follow_requests.filter(status="accepted").count(),
        "rejected_count": follow_requests.filter(status="rejected").count(),
        "this_week_count": follow_requests.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        ).count(),
    }
    return render(request, "follow_requests.html", context)

class FollowingListView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    # Class-level fallback queryset
    queryset = Following.objects.none()
    serializer_class = FollowingSerializer

    """
        Create a follow request from the current user to another author.
        Expected POST data: {"followee_id": "<uuid>"}
    """
    def create(self, request, *args, **kwargs):
        follower = request.user.author
        followee_id = request.data.get("followee_id")
        if not followee_id:
            return Response({"detail": "followee_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        followee = get_object_or_404(Author, pk=followee_id)

        obj, created = Following.objects.get_or_create(
            follower=follower,
            followee=followee,
            defaults={"status": "pending"}  # new requests default to pending
        )

        if created:
            serializer = self.get_serializer(obj)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response({"detail": "Follow request already exists"}, status=status.HTTP_200_OK)
    
# Accept a follow request
@csrf_exempt
@require_POST
def accept_follow_request(request, pk):
    follow_req = get_object_or_404(Following, id=pk)
    follow_req.status = "accepted"
    follow_req.friend = Following.objects.filter(
        follower=follow_req.followee,
        followee=follow_req.follower,
        status="accepted"
    ).exists()
    follow_req.save()
    return JsonResponse({"detail": "Follow request accepted"})

# Reject a follow request
@csrf_exempt
@require_POST
def reject_follow_request(request, pk):
    follow_req = get_object_or_404(Following, id=pk)
    follow_req.status = "rejected"
    follow_req.save()
    return JsonResponse({"detail": "Follow request rejected"})

# Unfollow someone you follow
@csrf_exempt
@require_POST
def unfollow(request, pk):
    follow_req = get_object_or_404(Following, id=pk)
    follow_req.delete()
    return JsonResponse({"detail": "Unfollowed successfully"})