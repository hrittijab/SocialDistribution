
"""
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
The following written with completion assistance from Anysphere, Cursor: The follow button doesnt work and no follow requests are being sent through even with the follow model already implemented, add the necessary fixes.
The following written with completion assistance from Anysphere, Cursor: view all comments doesnt work after the latest pull
The following written with completion assistance from Anysphere, Cursor: post like seem to work but the comment like doesnt. 
The following written with completion assistance from Anysphere, Cursor: check that the front end is talking to the apis and remove/edit duplications
The following written with completion assistance from Anysphere, Cursor: help me implement the inbox related api endpoints for comments and likes. add anything else that is  missing from the above requirements. (25October)
The following written with completion assistance from Anysphere, Cursor: these are the inbox api specifications is everything implemented? correct and add anything that still needs to be added. (28 October)
ChatGPT 5, OpenAI, 2025-10-30, https://chatgpt.com/c/6904105b-4954-8323-99af-5d52c9766a51d
The following written with completion assistance from Anysphere, Cursor: normalize inbox structure to avoid lists in database. if there is any other model using lists fix that. 
The following written with completion assistance from Anysphere, Cursor: need to fix the login mechanism and add corresponding errors. comment unlike mechanism also has bugs + the authors page seems to count the deleted posts too and shows the wrong coutnt. 


"""
import uuid
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from django.http import JsonResponse
from .models import Author, Post, Comment, Like, Following, Inbox, RemoteNode, UploadedImage
from .serializers import (AuthorSerializer, PostSerializer, EntrySerializer, CommentSerializer, 
                          LikeSerializer, FollowingSerializer, CommentsSerializer, LikesSerializer, 
                          AuthorWriteSerializer, AuthorAdminSerializer, AuthorApprovalSerializer,
                          UploadedImageSerializer, RemoteNodeSerializer, NodeStatisticsSerializer)
from .visibility_utils import get_visible_entries, can_access_post_comments_likes
from django.core.exceptions import ObjectDoesNotExist
import uuid
import base64
import binascii
import re
from datetime import datetime
from django import forms
from django.utils import timezone
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser

def _parse_basic_auth(header_value):
    if not header_value or not header_value.startswith('Basic '):
        return None, None
    try:
        decoded = base64.b64decode(header_value.split(' ', 1)[1]).decode('utf-8')
        username, password = decoded.split(':', 1)
        return username, password
    except (binascii.Error, ValueError, UnicodeDecodeError):
        return None, None


def _authenticate_remote_node(request):
    username, password = _parse_basic_auth(request.META.get('HTTP_AUTHORIZATION', ''))
    if not username or not password:
        return None, False

    try:
        remote_node = RemoteNode.objects.get(username=username)
    except RemoteNode.DoesNotExist:
        return None, False

    if remote_node.password != password:
        return None, False

    if not remote_node.enabled:
        return remote_node, False

    return remote_node, True


def login_view(request):
    """Handle user login"""
    context = {}
    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        password = request.POST.get('password') or ''
        context['prefill_username'] = username

        if not username or not password:
            messages.error(request, 'Please enter both a username and password.')
        else:
            user = authenticate(request, username=username, password=password)

            if user is not None:
                # Check if the user's author account is approved
                if hasattr(user, 'author'):
                    if not user.author.is_approved:
                        messages.error(request, 'Your account is pending approval by the node administrator. Please wait for approval before logging in.')
                        return render(request, 'login.html', context)
                
                login(request, user)
                messages.success(request, 'Welcome back!')
                return redirect('stream')

            if not User.objects.filter(username=username).exists():
                messages.error(request, 'We could not find an account with that username. Try signing up instead.')
            else:
                messages.error(request, 'Incorrect password. Please try again.')

    return render(request, 'login.html', context)


def signup_view(request):
    """Handle user registration"""
    form_data = {
        "username": "",
        "email": "",
        "display_name": "",
        "terms": "",
    }

    if request.method == 'POST':
        username_input = (request.POST.get('username') or '').strip()
        email = (request.POST.get('email') or '').strip()
        password = request.POST.get('password') or ''
        password_confirm = request.POST.get('password_confirm') or ''
        display_name = (request.POST.get('display_name') or '').strip()
        terms_accepted = request.POST.get('terms')

        form_data.update({
            "username": username_input,
            "email": email,
            "display_name": display_name,
            "terms": terms_accepted,
        })

        if not username_input:
            messages.error(request, 'Please choose a username.')
        elif not email:
            messages.error(request, 'Please provide an email address.')
        elif not display_name:
            messages.error(request, 'Please provide a display name.')
        elif password != password_confirm:
            messages.error(request, 'Passwords do not match.')
        elif not terms_accepted:
            messages.error(request, 'You must accept the Terms of Service to continue.')
        elif email and User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'An account already exists with that email address.')
        elif Author.objects.filter(author_name__iexact=display_name).exists():
            messages.error(request, f"The display name '{display_name}' is already taken. Please choose another.")
        else:
            base_username = username_input or f"user-{uuid.uuid4().hex[:8]}"
            unique_username = base_username
            suffix = 2

            if User.objects.filter(username=username_input).exists():
                messages.error(request, f"The username '{username_input}' is already taken. Please choose another.")
                return render(request, 'signup.html', {'form_data': form_data})

            # Otherwise safe to create
            user = User.objects.create_user(username=username_input, email=email, password=password)
            Author.objects.create(
                author_name=display_name or username_input,
                user=user,
                is_approved=False,
            )
            messages.success(request,
                'Account created successfully! Your registration is pending approval by the node administrator.'
                )
            return redirect('login')

    return render(request, 'signup.html', {'form_data': form_data})


def logout_view(request):
    """Handle user logout"""
    logout(request)
    return redirect('home')


# ========== Frontend/Template Views ==========

def home_view(request):
    """Render the home page"""
    if request.user.is_authenticated:
        return redirect('stream')
    
    # Get real stats from database
    context = {
        'author_count': Author.objects.count(),
        'post_count': Post.objects.count(),
        'comment_count': Comment.objects.filter(is_deleted=False).count(),
        'like_count': Like.objects.filter(is_deleted=False).count(),
        'recent_posts': Post.objects.all().order_by('-published')[:5]
    }
    
    return render(request, 'home.html', context)


@login_required
def stream_view(request):
    """Render the stream/feed page with filtering options."""
    # Additional security check: ensure user is approved
    if hasattr(request.user, 'author') and not request.user.author.is_approved:
        messages.error(request, 'Your account is pending approval by the node administrator.')
        logout(request)
        return redirect('login')
    
    viewer = request.user.author
    filter_type = request.GET.get("filter", "all")

    if request.user.is_superuser:
        posts = Post.objects.all().exclude(visibility=Post.DELETED)
    else:
        posts = Post.objects.none()
        posts |= Post.objects.filter(author=viewer).exclude(visibility=Post.DELETED)
        for author in Author.objects.exclude(id=viewer.id):
            visible_posts = get_visible_entries(request.user, author)
            posts |= visible_posts

        posts = posts.distinct()
    if filter_type == "public":
        posts = posts.filter(visibility=Post.PUBLIC)

    elif filter_type == "friends":
        friends_posts = Post.objects.none()
        # Include viewer's own friends-only posts
        friends_posts |= Post.objects.filter(author=viewer, visibility=Post.FRIENDS)
        # Include friends-only posts from other authors where viewer is a friend
        for author in Author.objects.exclude(id=viewer.id):
            visible_posts = get_visible_entries(request.user, author).filter(visibility=Post.FRIENDS)
            friends_posts |= visible_posts
        posts = friends_posts.distinct()

    elif filter_type == "images":
        # Filter for posts that have an image (not null and not empty string)
        posts = posts.exclude(image__isnull=True).exclude(image="")
    posts = posts.order_by("-published")

    for post in posts:
        post.comments_count = post.comments.filter(is_deleted=False).count()
        post.likes_count = post.likes.filter(is_deleted=False).count()
        post.rendered_content = post.render_content

    # Calculate follower/following counts (only accepted)
    followers_count = viewer.followers.filter(status='accepted').count()
    following_count = viewer.following.filter(status='accepted').count()
    
    # Calculate post count (exclude deleted)

    if (Following.objects.filter(follower=viewer, followee=author, status='accepted', friend=True).count() == 1):
        posts_count = author.posts.exclude(visibility=Post.DELETED).count()
    elif (Following.objects.filter(follower=viewer, followee=author, status='accepted', friend=False).count() == 1):
        posts_count = author.posts.exclude(visibility=Post.DELETED).exclude(visibility=Post.FRIENDS).count()
    else:
        posts_count = author.posts.exclude(visibility=Post.DELETED).exclude(visibility=Post.FRIENDS).exclude(visibility=Post.UNLISTED).count() 

    return render(request, "stream.html", {
        "posts": posts,
        "current_filter": filter_type,
        "followers_count": followers_count,
        "following_count": following_count,
        "posts_count": posts_count,
    })


@login_required
def profile_view(request, author_id):
    """Render author profile page"""
    author = get_object_or_404(Author, pk=author_id)
    viewer = request.user.author
    filter_type = request.GET.get("filter", "all")

    if request.user.is_superuser:
        posts = Post.objects.filter(author=author).exclude(visibility=Post.DELETED)
    else:
        if viewer == author:
            posts = Post.objects.filter(author=author).exclude(visibility=Post.DELETED)
        else:
            posts = get_visible_entries(request.user, author)

    # The following written with completion assistance from Anysphere, Cursor: Apply filters to the posts so I can use those for the frontend view.
    if filter_type == "public":
        posts = posts.filter(visibility=Post.PUBLIC)
    elif filter_type == "friends":
        posts = posts.filter(visibility=Post.FRIENDS)
    elif filter_type == "unlisted":
        posts = posts.filter(visibility=Post.UNLISTED)
    elif filter_type == "images":
        posts = posts.filter(image__isnull=False).exclude(image="")

    posts = posts.order_by("-published")

    for post in posts:
        post.comments_count = post.comments.filter(is_deleted=False).count()
        post.likes_count = post.likes.filter(is_deleted=False).count()
        post.rendered_content = post.render_content

    is_own_profile = (viewer.id == author.id)
    follow_status = None
    if not is_own_profile:
        rel = Following.objects.filter(follower=viewer, followee=author).first()
        if rel:
            follow_status = rel.status

    followers_count = Following.objects.filter(followee=author, status='accepted').count()
    following_count = Following.objects.filter(follower=author, status='accepted').count()
    
    # Calculate post count (exclude deleted)
    if (Following.objects.filter(follower=viewer, followee=author, status='accepted', friend=True).count() == 1):
        posts_count = author.posts.exclude(visibility=Post.DELETED).count()
    elif (Following.objects.filter(follower=viewer, followee=author, status='accepted', friend=False).count() == 1):
        posts_count = author.posts.exclude(visibility=Post.DELETED).exclude(visibility=Post.FRIENDS).count()
    else:
        posts_count = author.posts.exclude(visibility=Post.DELETED).exclude(visibility=Post.FRIENDS).exclude(visibility=Post.UNLISTED).count() 

    return render(request, 'profile.html', {
        'profile_author': author,
        'posts': posts,
        'follow_status': follow_status,
        'followers_count': followers_count,
        'following_count': following_count,
        'posts_count': posts_count,
        'is_own_profile': is_own_profile,
        'current_filter': filter_type,
    })



@login_required
def profile_edit_view(request):
    """Render profile edit form (actual update handled by API)"""
    if not hasattr(request.user, 'author'):
        messages.error(request, 'You need to create an author profile first')
        return redirect('home')
    
    author = request.user.author
    
    return render(request, 'profile_edit.html', {
        'author': author
    })


@login_required
def entry_create_view(request):
    """Render the create entry/post form (actual creation handled by API)"""
    if not hasattr(request.user, 'author'):
        messages.error(request, 'You need to create an author profile first')
        return redirect('home')
    
    return render(request, 'entry_create.html')


@login_required
def entry_edit_view(request, author_id, post_id):
    """Render the edit entry/post form (actual update/delete handled by API)"""
    post = get_object_or_404(Post, pk=post_id, author_id=author_id)
    
    if hasattr(post.author, 'user') and post.author.user != request.user:
        messages.error(request, 'You can only edit your own posts')
        return redirect('entry-detail', author_id=author_id, post_id=post_id)
    
    return render(request, 'entry_edit.html', {
        'post': post
    })


@login_required
def entry_detail_view(request, author_id, post_id):
    author = get_object_or_404(Author, pk=author_id)
    entry = get_object_or_404(Post, pk=post_id, author=author)

    if entry.visibility == Post.UNLISTED:
        # Load comments and likes for unlisted posts
        comments = entry.comments.filter(is_deleted=False).order_by("-published").prefetch_related('likes')
        entry.comments_count = comments.count()
        entry.likes_count = entry.likes.filter(is_deleted=False).count()
        return render(request, "entry_detail.html", {
            "post": entry,
            "author": author,
            "comments": comments,
            "rendered_content": entry.render_content
        })

    visible_entries = get_visible_entries(request.user, author)
    if entry not in visible_entries:
        messages.error(request, "You don't have permission to view this entry.")
        return redirect("stream")

    comments = entry.comments.filter(is_deleted=False).order_by("-published").prefetch_related('likes')
    entry.comments_count = comments.count()
    entry.likes_count = entry.likes.filter(is_deleted=False).count()

    return render(request, "entry_detail.html", {
        "post": entry,
        "author": author,
        "comments": comments,
        "rendered_content": entry.render_content
    })


def share_view(request, author_id, post_id):
    """View for shared posts, accessible without login for public/unlisted posts"""
    author = get_object_or_404(Author, pk=author_id)
    entry = get_object_or_404(Post, pk=post_id, author=author)
    
    # Only allow sharing of public or unlisted posts
    if entry.visibility not in [Post.PUBLIC, Post.UNLISTED]:
        return render(request, "404.html", status=404)
    
    # Get comments and likes for the shared post
    comments = entry.comments.filter(is_deleted=False).order_by("-published").prefetch_related('likes')
    entry.comments_count = comments.count()
    entry.likes_count = entry.likes.filter(is_deleted=False).count()
    
    # Show shared post page
    return render(request, "shared.html", {
        "post": entry,
        "author": author,
        "comments": comments,
        "is_shared": True
    })


# Following views and Django rest framework API views
@login_required
def followReqs(request):
    if not hasattr(request.user, 'author'):
        messages.error(request, 'You need to create an author profile first')
        return redirect('home')
    
    follow_requests = Following.objects.filter(
        followee=request.user.author
    ).select_related('follower').order_by('-created_at')
    
    pending_count = follow_requests.filter(status='pending').count()
    accepted_count = follow_requests.filter(status='accepted').count()
    rejected_count = follow_requests.filter(status='rejected').count()
    
    return render(request, "follow_requests.html", {
    'follow_requests': follow_requests,
    'pending_count': pending_count,
    'accepted_count': accepted_count,
    'rejected_count': rejected_count,

})

# Following views and Django rest framework API views

@login_required
def add_comment_view(request, author_id, post_id):
    """Fallback redirect for comment submission (actual creation handled by API)"""
    return redirect('entry-detail', author_id=author_id, post_id=post_id)


@login_required
def authors_list_view(request):
    """List all authors with their follow status for current user"""
    if not hasattr(request.user, 'author'):
        messages.error(request, "You need to create an author profile first.")
        return redirect('home')

    current_author = request.user.author
    authors = Author.objects.exclude(id=current_author.id)
    following_map = {
        f.followee.id: f.status
        for f in Following.objects.filter(follower=current_author)
    }
    for author in authors:
        my_status = following_map.get(author.id)
        reverse = Following.objects.filter(
            follower=author, followee=current_author, status='accepted'
        ).exists()

        if my_status == "accepted" and reverse:
            author.follow_status = "friends"
        else:
            author.follow_status = my_status or "none"
        
        # Add post count (exclude deleted)
        if (Following.objects.filter(follower=current_author, followee=author, status='accepted', friend=True).count() == 1):
            author.posts_count = author.posts.exclude(visibility=Post.DELETED).count()
        elif (Following.objects.filter(follower=current_author, followee=author, status='accepted', friend=False).count() == 1):
            author.posts_count = author.posts.exclude(visibility=Post.DELETED).exclude(visibility=Post.FRIENDS).count()
        else:
            author.posts_count = author.posts.exclude(visibility=Post.DELETED).exclude(visibility=Post.FRIENDS).exclude(visibility=Post.UNLISTED).count() 
        # Add comment count (exclude deleted)
        author.comments_count = Comment.objects.filter(author=author, is_deleted=False).count()

    return render(request, 'authors_list.html', {'authors': authors})


@login_required
@require_POST
def accept_follow_request(request, pk):
    try:
        follow_req = get_object_or_404(Following, id=pk)

        if not hasattr(request.user, 'author'):
            return JsonResponse({"success": False, "error": "Author profile required"}, status=400)

        if follow_req.followee != request.user.author:
            return JsonResponse({"success": False, "error": "Permission denied"}, status=403)

        follow_req.status = "accepted"
        reciprocal = Following.objects.filter(
            follower=follow_req.followee,
            followee=follow_req.follower,
            status="accepted"
        ).first()
        if reciprocal:
            follow_req.friend = True
            reciprocal.friend = True
            reciprocal.save()

        follow_req.save()
        return JsonResponse({"success": True, "message": "Follow request accepted."})

    except Following.DoesNotExist:
        return JsonResponse({"success": False, "error": "Follow request not found."}, status=404)
    except Exception as e:
        import traceback
        print("ERROR in accept_follow_request:", traceback.format_exc())  # log to console
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# Reject a follow request
@login_required
@require_POST
def reject_follow_request(request, pk):
    try:
        follow_req = get_object_or_404(Following, id=pk)
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({"error": "Author profile required"}, status=400)
        
        if follow_req.followee != request.user.author:
            return JsonResponse({"error": "Permission denied"}, status=403)
        
        follow_req.status = "rejected"
        follow_req.save()
        return JsonResponse({"detail": "Follow request rejected"})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

# Unfollow someone you follow
@login_required
@require_POST
def unfollow(request, pk):
    follow_req = get_object_or_404(Following, id=pk)
    follow_req.delete()
    return JsonResponse({"detail": "Unfollowed successfully"})

@login_required
def profile_update_view(request):
    if not hasattr(request.user, "author"):
        messages.error(request, "You need an author profile first.")
        return redirect("home")

    author = request.user.author
    if request.method == "POST":
        form = AuthorForm(request.POST, instance=author)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile", author_id=author.id) 
    else:
        form = AuthorForm(instance=author)

    return render(request, "profile_edit.html", {"form": form})


class AuthorListView(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class AuthorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    
    def get_permissions(self):
        if self.request.method in ['GET']:
            return [AllowAny()]
        elif self.request.method in ['PUT', 'PATCH']:
            return [IsAuthenticated()]
        elif self.request.method == 'DELETE':
            return [IsAdminUser()]
        return super().get_permissions()


    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return AuthorWriteSerializer
        return super().get_serializer_class()

    def update(self, request, *args, **kwargs):
        partial = self.request.method == "PATCH"
        instance = self.get_object()
        
        user = request.user
        if not user.is_superuser:
            if not hasattr(user, 'author') or user.author.id != instance.id:
                raise PermissionDenied("You can only update your own author profile.")

        
        # data = {k: v for k, v in request.data.items() if v is not None}
        data = request.data.copy()
        
        for field in ["github", "profile_image", "description"]:
            if field in data and data[field] == "":
                data[field] = None
                
        ser = AuthorWriteSerializer(instance, data=data, partial=partial)
        ser.is_valid(raise_exception=True)
        self.perform_update(ser)
        
        return Response(AuthorSerializer(instance).data)


'''
    PostListCreateView:
    - Ensures all post creation and retrieval is scoped to a specific author.
    - Prevents corss-author data leaks by always filtering through the URL's author_id.
    - Centralizes author-post ownership logic to maintain consistent behaviour.
'''
class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author).order_by('-published')

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        user = self.request.user
        if not hasattr(user, 'author') or user.author != author:
            raise PermissionDenied("You cannot create posts for other authors.")
        post = serializer.save(author=author)
        
        # Push to followers' inboxes (async in background)
        try:
            push_entry_to_followers(post)
        except Exception as e:
            print(f"[Outbound] Failed to push entry to followers: {e}")

'''
    PostDetailView:
    Provides controlled access to individual posts while preserving data integrity.
    Implements soft-deletion for regular users to keep references valid, 
    while allowing superusers to fully remove posts when required.
'''
class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author)
    
    def perform_update(self, serializer):
        post = self.get_object()
        user = self.request.user
        if not user.is_superuser:
            if not hasattr(user, 'author') or user.author != post.author:
                raise PermissionDenied("Cannot edit another author's post")
        serializer.save()
    
    def perform_destroy(self, instance):
        user = self.request.user
        # Always soft delete - set visibility to DELETED
        if hasattr(user, 'author') and user.author == instance.author:
            instance.visibility = 'DELETED'
            instance.save(update_fields=['visibility'])
        else:
            raise PermissionDenied("Cannot delete another author's post")


class VisibleEntriesView(generics.ListAPIView):
    serializer_class = EntrySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        viewer = self.request.user if self.request.user.is_authenticated else None
        return get_visible_entries(viewer, author)


# Comment API Views
class CommentListView(generics.ListAPIView):
    """Get comments on a specific post"""
    serializer_class = CommentSerializer

    def get_queryset(self):
        if 'author_id' in self.kwargs:
            author = get_object_or_404(Author, pk=self.kwargs['author_id'])
            post = get_object_or_404(Post, pk=self.kwargs['post_id'], author=author)
        else:
            post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        self.post = post
        # Get all comments on the post (excluding soft deleted)
        comments = Comment.objects.filter(post=post, is_deleted=False).order_by('-published')
        
        # Filter comments based on visibility rules:
        # * public posts: all comments visible
        # * unlisted posts: all comments visible  
        # * friends-only posts: only comments by friends or comment authors
        if post.visibility in [Post.PUBLIC, Post.UNLISTED]:
            return comments
        
        if post.visibility == Post.FRIENDS:
            # For friends-only posts, filter comments
            if not self.request.user.is_authenticated or not hasattr(self.request.user, 'author'):
                return Comment.objects.none()
            
            viewer_author = self.request.user.author
            
            # Show comments if:
            # 1. Viewer is the post author
            # 2. Viewer is a friend of the post author
            # 3. Viewer is the comment author
            if viewer_author == post.author:
                return comments
            
            # Check if viewer is a friend of the post author
            follows = Following.objects.filter(follower=viewer_author, followee=post.author, status="accepted").exists()
            followed_by = Following.objects.filter(follower=post.author, followee=viewer_author, status="accepted").exists()
            is_friend = follows and followed_by
            
            if is_friend:
                return comments
            
            # Show only comments by the viewer
            return comments.filter(author=viewer_author)
        
        return Comment.objects.none()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        serializer = self.get_serializer(queryset, many=True)

        post = getattr(self, "post", None)
        count = queryset.count()

        if post is not None:
            response_data = {
                "type": "comments",
                "id": f"{post.get_url()}/comments",
                "web": f"{post.get_web_url()}",
                "page_number": 1,
                "size": len(serializer.data),
                "count": count,
                "src": serializer.data
            }
        else:
            response_data = {
                "type": "comments",
                "id": None,
                "web": None,
                "page_number": 1,
                "size": len(serializer.data),
                "count": count,
                "src": serializer.data
            }

        return Response(response_data)


class CommentCreateView(generics.CreateAPIView):
    """Create a comment on a post"""
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        
        # Check if user has permission to comment on this post
        # Users can comment on:
        # - Public posts (anyone can comment)
        # - Unlisted posts (anyone can comment)
        # - Friends-only posts (only friends and the post author can comment)
        # - Deleted posts (no one can comment)
        
        if post.visibility == Post.DELETED:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Cannot comment on deleted posts")
        
        # For friends-only posts, check if user is a friend
        if post.visibility == Post.FRIENDS:
            if not self.request.user.is_authenticated or not hasattr(self.request.user, 'author'):
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("Must be logged in and friends with post author to comment on friends-only posts")
            
            viewer_author = self.request.user.author
            
            # Can comment if user is the post author
            if viewer_author != post.author:
                # Check if user is a friend of the post author
                follows = Following.objects.filter(follower=viewer_author, followee=post.author, status="accepted").exists()
                followed_by = Following.objects.filter(follower=post.author, followee=viewer_author, status="accepted").exists()
                is_friend = follows and followed_by
                
                if not is_friend:
                    from rest_framework.exceptions import PermissionDenied
                    raise PermissionDenied("Must be friends with post author to comment on friends-only posts")
        
        comment = serializer.save(author=author, post=post)
        
        # Push comment to post author's inbox
        try:
            push_comment_to_author(comment)
        except Exception as e:
            print(f"[Outbound] Failed to push comment: {e}")


# Like API Views  
class PostLikesView(generics.ListAPIView):
    """Get all likes on a post"""
    serializer_class = LikeSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        post = get_object_or_404(Post, pk=self.kwargs['post_id'], author=author)
        self.post = post

        # Check visibility: likes are only sent for public and unlisted entries
        if post.visibility not in [Post.PUBLIC, Post.UNLISTED]:
            return Like.objects.none()
        
        return Like.objects.filter(post=post, is_deleted=False).order_by('-published')

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        post = getattr(self, 'post', None)

        total_count = queryset.count()
        likes_page = queryset[:5]
        serializer = self.get_serializer(likes_page, many=True)

        if post is None:
            return Response(serializer.data)

        response_data = {
            "type": "likes",
            "id": f"{post.get_url()}/likes",
            "web": f"{post.get_web_url()}",
            "page_number": 1,
            "size": 50,
            "count": total_count,
            "src": serializer.data,
        }

        return Response(response_data)


class LikeCreateView(generics.CreateAPIView):
    """Create a like on a post or comment"""
    serializer_class = LikeSerializer
    
    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        
        # Determine if liking a post or comment
        post_id = self.request.data.get('post_id')
        comment_id = self.request.data.get('comment_id')
        
        if post_id:
            post = get_object_or_404(Post, pk=post_id)
            like = serializer.save(author=author, post=post)
        elif comment_id:
            comment = get_object_or_404(Comment, pk=comment_id)
            like = serializer.save(author=author, comment=comment)
        else:
            raise ValueError("Must specify either post_id or comment_id")
        
        # Push like to author's inbox
        try:
            push_like_to_author(like)
        except Exception as e:
            print(f"[Outbound] Failed to push like: {e}")
        

"""
    FollowingListView:
        - DRF API endpoint to list authors that a given author is following.
        - URL: api/authors/<uuid:author_id>/following/
        - Returns a JSON list of Following objects where the given author is the follower, which only includes relationships with status='accepted'.
"""
class FollowingListView(generics.ListAPIView):
    serializer_class = FollowingSerializer

    def get_queryset(self):
        author_id = self.kwargs['author_id']
        return Following.objects.filter(follower__id=author_id, status='accepted')

"""
    FollowersListView:
        - DRF API endpoint to list authors who are following a given author.
        - URL: api/authors/<uuid:author_id>/followers/
        - Returns a JSON list of Following objects where the given author is the followee, which only includes relationships with status='accepted'.
"""
class FollowersListView(generics.ListAPIView):
    serializer_class = FollowingSerializer

    def get_queryset(self):
        author_id = self.kwargs['author_id']
        return Following.objects.filter(followee__id=author_id, status='accepted')

@login_required
@require_POST
def like_post_api(request):
    import json
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    
    post_id = data.get('post_id')
    
    if not hasattr(request.user, 'author'):
        return JsonResponse({'error': 'Author profile required'}, status=403)
    
    if not post_id:
        return JsonResponse({'error': 'Missing post_id'}, status=400)
    
    try:
        post = get_object_or_404(Post, pk=post_id)
    except Exception:
        return JsonResponse({'error': 'Invalid post ID'}, status=400)
    
    author = request.user.author
    
    # Check for existing like (including soft deleted ones)
    existing_like = Like.objects.filter(author=author, post=post).first()
    
    if existing_like and not existing_like.is_deleted:
        # Unlike - soft delete
        existing_like.is_deleted = True
        existing_like.save()
        action = 'unliked'
    else:
        # Like - create new or restore deleted
        if existing_like and existing_like.is_deleted:
            existing_like.is_deleted = False
            existing_like.save()
            like = existing_like
        else:
            like = Like.objects.create(author=author, post=post)
        action = 'liked'
        
        # Push like to author's inbox
        try:
            push_like_to_author(like)
        except Exception as e:
            print(f"[Outbound] Failed to push like: {e}")
    
    new_count = post.likes.filter(is_deleted=False).count()
    return JsonResponse({'success': True, 'action': action, 'like_count': new_count})

@login_required
@require_POST
def follow_author_api(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid method'})
    
    import json
    try:
        data = json.loads(request.body)
        author_id = data.get('author_id')
        action = data.get('action')
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        followee = get_object_or_404(Author, pk=author_id)
        follower = request.user.author
        
        if action == 'follow':
            following, created = Following.objects.get_or_create(
                follower=follower,
                followee=followee,
                defaults={'status': 'pending'}
            )
            
            # Push follow request to followee's inbox
            if created:
                try:
                    push_follow_to_author(following)
                except Exception as e:
                    print(f"[Outbound] Failed to push follow request: {e}")
            
            return JsonResponse({
                'success': True, 
                'action': 'followed',
                'status': following.status
            })
        elif action == 'unfollow':
            Following.objects.filter(
                follower=follower,
                followee=followee
            ).delete()
            return JsonResponse({'success': True, 'action': 'unfollowed', 'status': None})
        
        return JsonResponse({'success': False, 'message': 'Invalid action'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@login_required
@require_POST
def create_comment_api(request):
    import json
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    
    post_id = data.get('post_id')
    comment_text = data.get('comment')
    
    if not hasattr(request.user, 'author'):
        return JsonResponse({'error': 'Author profile required'}, status=403)
    
    if not post_id or not comment_text:
        return JsonResponse({'error': 'Missing post_id or comment'}, status=400)
    
    if not comment_text.strip():
        return JsonResponse({'error': 'Comment cannot be empty'}, status=400)
    
    try:
        post = get_object_or_404(Post, pk=post_id)
    except Exception:
        return JsonResponse({'error': 'Invalid post ID'}, status=400)
    
    author = request.user.author
    
    comment = Comment.objects.create(
        author=author,
        post=post,
        comment=comment_text,
        content_type='text/plain'
    )
    
    # Push comment to author's inbox
    try:
        push_comment_to_author(comment)
    except Exception as e:
        print(f"[Outbound] Failed to push comment: {e}")
    
    return JsonResponse({
        'success': True, 
        'comment_id': str(comment.id),
        'comment': {
            'id': str(comment.id),
            'author_name': author.author_name,
            'comment': comment.comment,
            'published': comment.published.isoformat(),
            'likes_count': 0
        },
        'new_comment_count': post.comments.filter(is_deleted=False).count()
    })

@login_required
def delete_comment_api(request, comment_id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Invalid method'}, status=405)
    
    if not hasattr(request.user, 'author'):
        return JsonResponse({'error': 'Author profile required'}, status=403)
    
    try:
        comment = get_object_or_404(Comment, pk=comment_id)
    except Exception:
        return JsonResponse({'error': 'Comment not found'}, status=404)
    
    if comment.author != request.user.author:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    # Soft delete - mark as deleted but keep in database
    comment.is_deleted = True
    comment.save()
    return JsonResponse({'success': True})


@login_required
@require_POST
def like_comment_api(request, comment_id):
    """Like or unlike a comment"""
    if not hasattr(request.user, 'author'):
        return JsonResponse({'error': 'Author profile required'}, status=403)
    
    try:
        comment = get_object_or_404(Comment, pk=comment_id)
    except Exception:
        return JsonResponse({'error': 'Comment not found'}, status=404)
    
    # Check if already liked
    existing_like = Like.objects.filter(author=request.user.author, comment=comment, is_deleted=False).first()
    if existing_like:
        # Unlike - soft delete
        existing_like.is_deleted = True
        existing_like.save()
        action = 'unliked'
    else:
        # Like - create new or restore deleted
        deleted_like = Like.objects.filter(author=request.user.author, comment=comment, is_deleted=True).first()
        if deleted_like:
            deleted_like.is_deleted = False
            deleted_like.save()
            like = deleted_like
        else:
            like = Like.objects.create(
                author=request.user.author,
                comment=comment
            )
        action = 'liked'
        
        # Push like to author's inbox
        try:
            push_like_to_author(like)
        except Exception as e:
            print(f"[Outbound] Failed to push comment like: {e}")
    
    # Count only non-deleted likes
    new_count = comment.likes.filter(is_deleted=False).count()
    return JsonResponse({
        'success': True, 
        'like_count': new_count,
        'action': action,
        'message': f'Comment {action} successfully'
    })


def author_public_profile(request, author_id):
    
    author = get_object_or_404(Author, pk=author_id)
    posts = Post.objects.filter(author=author, visibility=Post.PUBLIC).order_by('-published')

    for p in posts:
        p.comments_count = p.comments.filter(is_deleted=False).count()
        p.likes_count = p.likes.filter(is_deleted=False).count()
        
    return render(request, 'profile.html', {
        'profile_author': author,   
        'posts': posts,
        'follow_status': None, 
        'followers_count': None,
        'following_count': None,
    })

    class AuthorForm(forms.ModelForm):
        github = forms.URLField(required=False)
        profile_image = forms.URLField(required=False)

    class Meta:
        model = Author
        fields = ["author_name", "github", "profile_image"]


# ========== MISSING API ENDPOINTS FOR COMPLETE SPECIFICATION ==========

def author_commented_list_api(request, author_id):
    """
    GET /api/authors/{AUTHOR_SERIAL}/commented
    [local] Get list of comments by author
    """
    try:
        author = get_object_or_404(Author, pk=author_id)
        comments = Comment.objects.filter(author=author, is_deleted=False).order_by('-published')[:5]
        
        comments_data = []
        for comment in comments:
            comment_obj = {
                "type": "comment",
                "author": AuthorSerializer(comment.author).data,
                "comment": comment.comment,
                "contentType": comment.content_type,
                "published": comment.published.isoformat(),
                "id": comment.get_url(),
                "entry": comment.post.get_url(),
                "web": comment.get_web_url()
            }
            comments_data.append(comment_obj)
        
        return JsonResponse(comments_data, safe=False)
    except Exception:
        return JsonResponse({'error': 'Author not found'}, status=404)


def author_commented_detail_api(request, author_id, comment_id):
    """
    GET /api/authors/{AUTHOR_SERIAL}/commented/{COMMENT_SERIAL}
    [local] Get specific comment by author
    """
    try:
        author = get_object_or_404(Author, pk=author_id)
        comment = get_object_or_404(Comment, pk=comment_id, author=author)
        
        comment_data = {
            "type": "comment",
            "author": AuthorSerializer(comment.author).data,
            "comment": comment.comment,
            "contentType": comment.content_type,
            "published": comment.published.isoformat(),
            "id": comment.get_url(),
            "entry": comment.post.get_url(),
            "web": comment.get_web_url()
        }
        
        return JsonResponse(comment_data)
    except Exception:
        return JsonResponse({'error': 'Comment not found'}, status=404)


def author_liked_list_api(request, author_id):
    """
    GET /api/authors/{AUTHOR_SERIAL}/liked
    [local] Get list of likes by author
    """
    try:
        author = get_object_or_404(Author, pk=author_id)
        likes = Like.objects.filter(author=author, is_deleted=False).order_by('-published')[:5]
        
        likes_data = {
            "type": "likes",
            "id": f"{author.get_url()}/liked",
            "page_number": 1,
            "size": 5,
            "count": Like.objects.filter(author=author, is_deleted=False).count(),
            "src": []
        }
        
        for like in likes:
            like_obj = {
                "type": "like",
                "author": AuthorSerializer(like.author).data,
                "published": like.published.isoformat(),
                "id": like.get_url(),
                "object": like.get_object_url()
            }
            likes_data["src"].append(like_obj)
        
        return JsonResponse(likes_data)
    except Exception:
        return JsonResponse({'error': 'Author not found'}, status=404)


def author_liked_detail_api(request, author_id, like_id):
    """
    GET /api/authors/{AUTHOR_SERIAL}/liked/{LIKE_SERIAL}
    [local] Get specific like by author
    """
    try:
        author = get_object_or_404(Author, pk=author_id)
        like = get_object_or_404(Like, pk=like_id, author=author)
        
        like_data = {
            "type": "like",
            "author": AuthorSerializer(like.author).data,
            "published": like.published.isoformat(),
            "id": like.get_url(),
            "object": like.get_object_url()
        }
        
        return JsonResponse(like_data)
    except Exception:
        return JsonResponse({'error': 'Like not found'}, status=404)


def comments_by_entry_fqid_api(request, entry_fqid):
    """
    GET /api/entries/{ENTRY_FQID}/comments
    [local] Get comments on entry by FQID
    """
    try:
        # Parse FQID to extract post ID
        # FQID format: http://node/api/authors/{author_id}/entries/{post_id}
        if '/entries/' in entry_fqid:
            post_id = entry_fqid.split('/entries/')[-1]
            post = get_object_or_404(Post, pk=post_id)
        else:
            return JsonResponse({'error': 'Invalid FQID format'}, status=400)
    except Exception:
        return JsonResponse({'error': 'Post not found'}, status=404)
    
    # Check visibility: comments are only sent if:
    # * public
    # * unlisted  
    # * friends-only and sending it to a friend
    if not can_access_post_comments_likes(request.user, post):
        return JsonResponse({
            "type": "comments",
            "id": f"{post.get_url()}/comments",
            "web": f"{post.get_web_url()}",
            "page_number": 1,
            "size": 5,
            "count": 0,
            "src": []
        })
    
    comments = post.comments.filter(is_deleted=False).order_by('-published')[:5]
    
    comments_data = {
        "type": "comments",
        "id": f"{post.get_url()}/comments",
        "web": f"{post.get_web_url()}",
        "page_number": 1,
        "size": 5,
        "count": post.comments.filter(is_deleted=False).count(),
        "src": []
    }
    
    for comment in comments:
        comment_obj = {
            "type": "comment",
            "author": AuthorSerializer(comment.author).data,
            "comment": comment.comment,
            "contentType": comment.content_type,
            "published": comment.published.isoformat(),
            "id": comment.get_url(),
            "entry": comment.post.get_url(),
            "web": comment.get_web_url(),
            "likes": {
                "type": "likes",
                "id": f"{comment.get_url()}/likes",
                "web": f"{comment.get_web_url()}/likes",
                "page_number": 1,
                "size": 50,
                "count": comment.likes.filter(is_deleted=False).count(),
                "src": []
            }
        }
        comments_data["src"].append(comment_obj)
    
    return JsonResponse(comments_data)


def comment_by_fqid_api(request, author_id, post_id, comment_fqid):
    """
    GET /api/authors/{AUTHOR_SERIAL}/entries/{ENTRY_SERIAL}/comment/{REMOTE_COMMENT_FQID}
    [local, remote] Get specific comment by FQID
    """
    try:
        # Parse comment FQID to extract comment ID
        if '/commented/' in comment_fqid:
            comment_id = comment_fqid.split('/commented/')[-1]
            comment = get_object_or_404(Comment, pk=comment_id)
            
            comment_data = {
                "type": "comment",
                "author": AuthorSerializer(comment.author).data,
                "comment": comment.comment,
                "contentType": comment.content_type,
                "published": comment.published.isoformat(),
                "id": comment.get_url(),
                "entry": comment.post.get_url(),
                "web": comment.get_web_url()
            }
            
            return JsonResponse(comment_data)
        else:
            return JsonResponse({'error': 'Invalid comment FQID format'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=404)


@login_required
def commented_create_api(request, author_id):
    """
    POST /api/authors/{AUTHOR_SERIAL}/commented
    [local] Create comment via commented endpoint
    """
    import json
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    
    if not hasattr(request.user, 'author'):
        return JsonResponse({'error': 'Author profile required'}, status=403)
    
    if str(request.user.author.id) != str(author_id):
        return JsonResponse({'error': 'Authenticated author does not match URL author'}, status=403)
    
    if data.get('type') != 'comment':
        return JsonResponse({'error': 'Object type must be comment'}, status=400)
    
    # Extract post ID from entry field
    entry_url = data.get('entry')
    if not entry_url:
        return JsonResponse({'error': 'Missing entry field'}, status=400)
    
    # Parse entry URL to get post ID
    if '/entries/' in entry_url:
        post_id = entry_url.split('/entries/')[-1]
        try:
            post = get_object_or_404(Post, pk=post_id)
        except Exception:
            return JsonResponse({'error': 'Post not found'}, status=404)
        
        comment = Comment.objects.create(
            author=request.user.author,
            post=post,
            comment=data.get('comment', ''),
            content_type=data.get('contentType', 'text/plain')
        )
        
        return JsonResponse({
            'success': True,
            'comment_id': str(comment.id),
            'message': 'Comment created successfully'
        })
    else:
        return JsonResponse({'error': 'Invalid entry URL format'}, status=400)


def commented_by_fqid_api(request, author_fqid):
    """
    GET /api/authors/{AUTHOR_FQID}/commented
    [local] Get comments by author FQID
    """
    try:
        # Parse author FQID to extract author ID
        if '/authors/' in author_fqid:
            author_id = author_fqid.split('/authors/')[-1]
            author = get_object_or_404(Author, pk=author_id)
        else:
            return JsonResponse({'error': 'Invalid author FQID format'}, status=400)
    except Exception:
        return JsonResponse({'error': 'Author not found'}, status=404)
    
    # For FQID requests (remote), only return comments on public and unlisted entries
    # For local requests, return comments on any entry
    # Check if this is a remote FQID by looking for external domains
    is_remote_fqid = '/authors/' in author_fqid and not any(local_domain in author_fqid for local_domain in ['127.0.0.1:8000', 'localhost:8000'])
    
    if is_remote_fqid:
        # This is a remote FQID request - only public and unlisted
        comments = Comment.objects.filter(
            author=author, 
            is_deleted=False,
            post__visibility__in=[Post.PUBLIC, Post.UNLISTED]
        ).order_by('-published')[:5]
    else:
        # This is a local request - any entry
        comments = Comment.objects.filter(author=author, is_deleted=False).order_by('-published')[:5]
    
    comments_data = []
    for comment in comments:
        comment_obj = {
            "type": "comment",
            "author": AuthorSerializer(comment.author).data,
            "comment": comment.comment,
            "contentType": comment.content_type,
            "published": comment.published.isoformat(),
            "id": comment.get_url(),
            "entry": comment.post.get_url(),
            "web": comment.get_web_url()
        }
        comments_data.append(comment_obj)
    
    return JsonResponse(comments_data, safe=False)


def comment_detail_by_fqid_api(request, comment_fqid):
    """
    GET /api/commented/{COMMENT_FQID}
    [local] Get comment by FQID
    """
    try:
        # Parse comment FQID to extract comment ID
        if '/commented/' in comment_fqid:
            comment_id = comment_fqid.split('/commented/')[-1]
            comment = get_object_or_404(Comment, pk=comment_id)
            
            comment_data = {
                "type": "comment",
                "author": AuthorSerializer(comment.author).data,
                "comment": comment.comment,
                "contentType": comment.content_type,
                "published": comment.published.isoformat(),
                "id": comment.get_url(),
                "entry": comment.post.get_url(),
                "web": comment.get_web_url()
            }
            
            return JsonResponse(comment_data)
        else:
            return JsonResponse({'error': 'Invalid comment FQID format'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=404)


def likes_by_entry_fqid_api(request, entry_fqid):
    """
    GET /api/entries/{ENTRY_FQID}/likes
    [local] Get likes on entry by FQID
    """
    try:
        # Parse FQID to extract post ID
        if '/entries/' in entry_fqid:
            post_id = entry_fqid.split('/entries/')[-1]
            post = get_object_or_404(Post, pk=post_id)
        else:
            return JsonResponse({'error': 'Invalid FQID format'}, status=400)
    except Exception:
        return JsonResponse({'error': 'Post not found'}, status=404)
    
    # Check visibility: likes are only sent for public and unlisted entries
    if post.visibility not in [Post.PUBLIC, Post.UNLISTED]:
        return JsonResponse({
            "type": "likes",
            "id": f"{post.get_url()}/likes",
            "web": f"{post.get_web_url()}",
            "page_number": 1,
            "size": 50,
            "count": 0,
            "src": []
        })
    
    likes = post.likes.filter(is_deleted=False).order_by('-published')[:5]
    
    likes_data = {
        "type": "likes",
        "id": f"{post.get_url()}/likes",
        "web": f"{post.get_web_url()}",
        "page_number": 1,
        "size": 50,
        "count": post.likes.filter(is_deleted=False).count(),
        "src": []
    }
    
    for like in likes:
        like_obj = {
            "type": "like",
            "author": AuthorSerializer(like.author).data,
            "published": like.published.isoformat(),
            "id": like.get_url(),
            "object": like.post.get_url()
        }
        likes_data["src"].append(like_obj)
    
    return JsonResponse(likes_data)


def comment_likes_by_fqid_api(request, author_id, post_id, comment_fqid):
    """
    GET /api/authors/{AUTHOR_SERIAL}/entries/{ENTRY_SERIAL}/comments/{COMMENT_FQID}/likes
    [local, remote] Get likes on specific comment
    """
    try:
        # Parse comment FQID to extract comment ID
        if '/commented/' in comment_fqid:
            comment_id = comment_fqid.split('/commented/')[-1]
            comment = get_object_or_404(Comment, pk=comment_id)
        else:
            return JsonResponse({'error': 'Invalid comment FQID format'}, status=400)
    except Exception:
        return JsonResponse({'error': 'Comment not found'}, status=404)
    
    likes = comment.likes.filter(is_deleted=False).order_by('-published')[:5]
    
    likes_data = {
        "type": "likes",
        "id": f"{comment.get_url()}/likes",
        "web": f"{comment.get_web_url()}/likes",
        "page_number": 1,
        "size": 50,
        "count": comment.likes.filter(is_deleted=False).count(),
        "src": []
    }
    
    for like in likes:
        like_obj = {
            "type": "like",
            "author": AuthorSerializer(like.author).data,
            "published": like.published.isoformat(),
            "id": like.get_url(),
            "object": like.comment.get_url()
        }
        likes_data["src"].append(like_obj)
    
    return JsonResponse(likes_data)


def liked_by_fqid_api(request, author_fqid):
    """
    GET /api/authors/{AUTHOR_FQID}/liked
    [local] Get likes by author FQID
    """
    try:
        # Parse author FQID to extract author ID
        if '/authors/' in author_fqid:
            author_id = author_fqid.split('/authors/')[-1]
            author = get_object_or_404(Author, pk=author_id)
        else:
            return JsonResponse({'error': 'Invalid author FQID format'}, status=400)
    except Exception:
        return JsonResponse({'error': 'Author not found'}, status=404)
    
    likes = Like.objects.filter(author=author, is_deleted=False).order_by('-published')[:5]
    
    likes_data = {
        "type": "likes",
        "id": f"{author.get_url()}/liked",
        "web": f"{author.node_url}/authors/{author.author_name}/liked",
        "page_number": 1,
        "size": 50,
        "count": Like.objects.filter(author=author, is_deleted=False).count(),
        "src": []
    }
    
    for like in likes:
        like_obj = {
            "type": "like",
            "author": AuthorSerializer(like.author).data,
            "published": like.published.isoformat(),
            "id": like.get_url(),
            "object": like.get_object_url()
        }
        likes_data["src"].append(like_obj)
    
    return JsonResponse(likes_data)


def like_detail_by_fqid_api(request, like_fqid):
    """
    GET /api/liked/{LIKE_FQID}
    [local] Get like by FQID
    """
    try:
        # Parse like FQID to extract like ID
        if '/liked/' in like_fqid:
            like_id = like_fqid.split('/liked/')[-1]
            like = get_object_or_404(Like, pk=like_id)
            
            like_data = {
                "type": "like",
                "author": AuthorSerializer(like.author).data,
                "published": like.published.isoformat(),
                "id": like.get_url(),
                "object": like.get_object_url()
            }
            
            return JsonResponse(like_data)
        else:
            return JsonResponse({'error': 'Invalid like FQID format'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=404)


@csrf_exempt
@require_POST
def inbox_api(request, author_id):
    """
    POST /api/authors/{AUTHOR_SERIAL}/inbox
    [remote] Receive activities (entry, comment, like, follow) for an author
    
    The inbox receives:
    - entries: new posts from authors you follow
    - comments: comments on your posts
    - likes: likes on your posts/comments
    - follow: follow requests
    """
    import json
    import re
    
    remote_node, allowed = _authenticate_remote_node(request)

    if remote_node is None:
        response = JsonResponse({'error': 'Unauthorized'}, status=401)
        response['WWW-Authenticate'] = 'Basic realm="Node Inbox"'
        return response

    if not allowed:
        return JsonResponse({'error': 'Remote node access disabled'}, status=403)
    
    try:
        # Get the target author
        author = get_object_or_404(Author, pk=author_id)
    except Exception:
        return JsonResponse({'error': 'Author not found'}, status=404)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    
    activity_type = data.get('type', '').lower()
    
    if not activity_type:
        return JsonResponse({'error': 'Missing type field'}, status=400)
    
    # Process based on type and create normalized inbox entry
    try:
        if activity_type == 'post' or activity_type == 'entry':
            # Handle entry/post
            result, created_obj = _process_entry_inbox(author, data, remote_node)
            if result.status_code == 200 and created_obj:
                Inbox.objects.create(
                    author=author,
                    activity_type='entry',
                    related_post=created_obj,
                    processed=True,
                    source_node=remote_node
                )
            return result
        
        elif activity_type == 'comment':
            # Handle comment
            result, created_obj = _process_comment_inbox(author, data, remote_node)
            if result.status_code == 200 and created_obj:
                Inbox.objects.create(
                    author=author,
                    activity_type='comment',
                    related_comment=created_obj,
                    processed=True,
                    source_node=remote_node
                )
            return result
        
        elif activity_type == 'like':
            # Handle like
            result, created_obj = _process_like_inbox(author, data, remote_node)
            if result.status_code == 200 and created_obj:
                Inbox.objects.create(
                    author=author,
                    activity_type='like',
                    related_like=created_obj,
                    processed=True,
                    source_node=remote_node
                )
            return result
        
        elif activity_type == 'follow':
            # Handle follow request
            result, created_obj = _process_follow_inbox(author, data, remote_node)
            if result.status_code == 200 and created_obj:
                Inbox.objects.create(
                    author=author,
                    activity_type='follow',
                    related_follow=created_obj,
                    processed=True,
                    source_node=remote_node
                )
            return result
        
        else:
            return JsonResponse({'error': f'Unknown activity type: {activity_type}'}, status=400)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def _get_or_create_remote_author(author_data):
    """
    Get or create an author from remote author data.
    Returns the Author object.
    """
    author_id = author_data.get('id', '')
    
    # Extract author ID from FQID if it's a full URL
    if '/authors/' in author_id:
        # Extract UUID from URL like http://node/api/authors/{uuid}
        match = re.search(r'/authors/([a-f0-9\-]{36})', author_id)
        if match:
            author_id = match.group(1)
        else:
            # Try to extract from end of URL
            author_id = author_id.split('/authors/')[-1].rstrip('/')
    
    try:
        # Try to get existing author
        author = Author.objects.get(pk=author_id)
        return author
    except Author.DoesNotExist:
        # Create new remote author
        # Extract node URL from author ID
        node_url = author_id
        if 'http://' in author_id or 'https://' in author_id:
            # Extract base URL
            match = re.match(r'(https?://[^/]+)', author_id)
            if match:
                node_url = match.group(1)
            else:
                node_url = "http://127.0.0.1:8000"
        else:
            node_url = "http://127.0.0.1:8000"
        
        author = Author.objects.create(
            id=author_id,
            author_name=author_data.get('displayName', author_data.get('author_name', 'Unknown')),
            node_url=node_url,
            github=author_data.get('github'),
            profile_image=author_data.get('profileImage'),
            description=author_data.get('description', ''),
            user=None  # Remote authors don't have local users
        )
        return author


def _process_entry_inbox(recipient_author, data, remote_node):
    """Process an entry/post sent to inbox. Returns (response, created_object)."""
    try:
        # Get or create the post author
        author_data = data.get('author', {})
        if not author_data:
            return JsonResponse({'error': 'Missing author field'}, status=400), None
        
        post_author = _get_or_create_remote_author(author_data)
        
        # Get post ID from data
        post_id = data.get('id', '')
        if '/entries/' in post_id or '/posts/' in post_id:
            # Extract UUID from URL
            match = re.search(r'/(?:entries|posts)/([a-f0-9\-]{36})', post_id)
            if match:
                post_id = match.group(1)
            else:
                post_id = post_id.split('/')[-1]
        else:
            # Assume it's already a UUID
            post_id = post_id
        
        # Check if post already exists
        try:
            post = Post.objects.get(pk=post_id)
            # Update existing post
            post.title = data.get('title', post.title)
            post.content = data.get('content', post.content)
            post.content_type = data.get('contentType', post.content_type)
            post.visibility = data.get('visibility', post.visibility)
            if 'published' in data:
                try:
                    post.published = datetime.fromisoformat(data['published'].replace('Z', '+00:00'))
                except:
                    pass
            post.save()
        except Post.DoesNotExist:
            # Create new post
            published_time = timezone.now()
            if 'published' in data:
                try:
                    published_time = datetime.fromisoformat(data['published'].replace('Z', '+00:00'))
                    if timezone.is_naive(published_time):
                        published_time = timezone.make_aware(published_time)
                except:
                    pass
            
            post = Post.objects.create(
                id=post_id,
                author=post_author,
                title=data.get('title', ''),
                content=data.get('content', ''),
                content_type=data.get('contentType', 'text/plain'),
                visibility=data.get('visibility', Post.PUBLIC),
                published=published_time,
                description=data.get('description', '')
            )
        
        return JsonResponse({'success': True, 'message': 'Entry processed'}, status=200), post
    
    except Exception as e:
        return JsonResponse({'error': f'Error processing entry: {str(e)}'}, status=500), None


def _process_comment_inbox(recipient_author, data, remote_node):
    """Process a comment sent to inbox. Returns (response, created_object)."""
    try:
        # Get or create comment author
        author_data = data.get('author', {})
        if not author_data:
            return JsonResponse({'error': 'Missing author field'}, status=400), None
        
        comment_author = _get_or_create_remote_author(author_data)
        
        # Get entry/post URL
        entry_url = data.get('entry', '')
        if not entry_url:
            return JsonResponse({'error': 'Missing entry field'}, status=400), None
        
        # Extract post ID from entry URL
        if '/entries/' in entry_url or '/posts/' in entry_url:
            match = re.search(r'/(?:entries|posts)/([a-f0-9\-]{36})', entry_url)
            if match:
                post_id = match.group(1)
            else:
                return JsonResponse({'error': 'Invalid entry URL format'}, status=400), None
        else:
            return JsonResponse({'error': 'Invalid entry URL format'}, status=400), None
        
        try:
            post = Post.objects.get(pk=post_id)
        except Post.DoesNotExist:
            return JsonResponse({'error': 'Post not found'}, status=404), None
        
        # Get comment ID
        comment_id = data.get('id', '')
        if '/commented/' in comment_id:
            match = re.search(r'/commented/([a-f0-9\-]{36})', comment_id)
            if match:
                comment_id = match.group(1)
            else:
                comment_id = comment_id.split('/commented/')[-1]
        
        # Check if comment already exists
        try:
            comment = Comment.objects.get(pk=comment_id)
            # Update existing comment
            comment.comment = data.get('comment', comment.comment)
            comment.content_type = data.get('contentType', comment.content_type)
            if 'published' in data:
                try:
                    comment.published = datetime.fromisoformat(data['published'].replace('Z', '+00:00'))
                    if timezone.is_naive(comment.published):
                        comment.published = timezone.make_aware(comment.published)
                except:
                    pass
            comment.save()
        except Comment.DoesNotExist:
            # Create new comment
            published_time = timezone.now()
            if 'published' in data:
                try:
                    published_time = datetime.fromisoformat(data['published'].replace('Z', '+00:00'))
                    if timezone.is_naive(published_time):
                        published_time = timezone.make_aware(published_time)
                except:
                    pass
            
            comment = Comment.objects.create(
                id=comment_id,
                author=comment_author,
                post=post,
                comment=data.get('comment', ''),
                content_type=data.get('contentType', 'text/plain'),
                published=published_time
            )
        
        return JsonResponse({'success': True, 'message': 'Comment processed'}, status=200), comment
    
    except Exception as e:
        return JsonResponse({'error': f'Error processing comment: {str(e)}'}, status=500), None


def _process_like_inbox(recipient_author, data, remote_node):
    """Process a like sent to inbox. Returns (response, created_object)."""
    try:
        # Get or create like author
        author_data = data.get('author', {})
        if not author_data:
            return JsonResponse({'error': 'Missing author field'}, status=400), None
        
        like_author = _get_or_create_remote_author(author_data)
        
        # Get object URL (what was liked)
        object_url = data.get('object', '')
        if not object_url:
            return JsonResponse({'error': 'Missing object field'}, status=400), None
        
        # Determine if it's a post or comment like
        post = None
        comment = None
        
        if '/entries/' in object_url or '/posts/' in object_url:
            # Liked a post
            match = re.search(r'/(?:entries|posts)/([a-f0-9\-]{36})', object_url)
            if match:
                post_id = match.group(1)
                try:
                    post = Post.objects.get(pk=post_id)
                except Post.DoesNotExist:
                    return JsonResponse({'error': 'Post not found'}, status=404), None
            else:
                return JsonResponse({'error': 'Invalid object URL format'}, status=400), None
        
        elif '/comments/' in object_url or '/commented/' in object_url:
            # Liked a comment
            match = re.search(r'/(?:comments|commented)/([a-f0-9\-]{36})', object_url)
            if match:
                comment_id = match.group(1)
                try:
                    comment = Comment.objects.get(pk=comment_id)
                    post = comment.post
                except Comment.DoesNotExist:
                    return JsonResponse({'error': 'Comment not found'}, status=404), None
            else:
                return JsonResponse({'error': 'Invalid object URL format'}, status=400), None
        
        if not post and not comment:
            return JsonResponse({'error': 'Could not determine liked object'}, status=400), None
        
        # Get like ID
        like_id = data.get('id', '')
        if '/liked/' in like_id:
            match = re.search(r'/liked/([a-f0-9\-]{36})', like_id)
            if match:
                like_id = match.group(1)
            else:
                like_id = like_id.split('/liked/')[-1]
        
        # Check if like already exists
        if post:
            existing_like = Like.objects.filter(author=like_author, post=post).first()
        else:
            existing_like = Like.objects.filter(author=like_author, comment=comment).first()
        
        if existing_like:
            # Like already exists, update if needed
            published_time = timezone.now()
            if 'published' in data:
                try:
                    published_time = datetime.fromisoformat(data['published'].replace('Z', '+00:00'))
                    if timezone.is_naive(published_time):
                        published_time = timezone.make_aware(published_time)
                except:
                    pass
            existing_like.published = published_time
            existing_like.save()
            like = existing_like
        else:
            # Create new like
            published_time = timezone.now()
            if 'published' in data:
                try:
                    published_time = datetime.fromisoformat(data['published'].replace('Z', '+00:00'))
                    if timezone.is_naive(published_time):
                        published_time = timezone.make_aware(published_time)
                except:
                    pass
            
            like = Like.objects.create(
                id=like_id if like_id else None,
                author=like_author,
                post=post,
                comment=comment,
                published=published_time
            )
        
        return JsonResponse({'success': True, 'message': 'Like processed'}, status=200), like
    
    except Exception as e:
        return JsonResponse({'error': f'Error processing like: {str(e)}'}, status=500), None


def _process_follow_inbox(recipient_author, data, remote_node):
    """Process a follow request sent to inbox. Returns (response, created_object)."""
    try:
        # Get or create follower author
        # The follower is typically in the "actor" or "author" field
        follower_data = data.get('actor', data.get('author', {}))
        if not follower_data:
            return JsonResponse({'error': 'Missing actor/author field'}, status=400), None
        
        follower = _get_or_create_remote_author(follower_data)
        
        # Get followee (object field or recipient)
        followee_data = data.get('object', {})
        if isinstance(followee_data, dict):
            followee = _get_or_create_remote_author(followee_data)
        else:
            # Object might be a URL
            if '/authors/' in str(followee_data):
                match = re.search(r'/authors/([a-f0-9\-]{36})', str(followee_data))
                if match:
                    followee_id = match.group(1)
                    try:
                        followee = Author.objects.get(pk=followee_id)
                    except Author.DoesNotExist:
                        followee = recipient_author  # Fallback to recipient
                else:
                    followee = recipient_author
            else:
                followee = recipient_author
        
        # Verify the followee matches the recipient
        if followee.id != recipient_author.id:
            followee = recipient_author
        
        # Check if following relationship already exists
        following, created = Following.objects.get_or_create(
            follower=follower,
            followee=followee,
            defaults={'status': 'pending'}
        )
        
        if not created:
            # Update existing relationship if needed
            if following.status != 'pending':
                following.status = 'pending'
                following.save()
        
        return JsonResponse({'success': True, 'message': 'Follow request processed'}, status=200), following
    
    except Exception as e:
        return JsonResponse({'error': f'Error processing follow: {str(e)}'}, status=500), None


# ========== OUTBOUND PUSH TO REMOTE INBOXES ==========

def _push_to_remote_inbox(remote_author, activity_data, activity_type="entry"):
    """
    Push an activity (entry, like, comment, follow) to a remote author's inbox.
    
    Args:
        remote_author: The Author object to send to
        activity_data: The activity object data (dict)
        activity_type: Type of activity (entry, like, comment, follow)
    
    Returns:
        (success: bool, message: str)
    """
    import requests
    import json
    
    # Don't push to local authors
    if not remote_author.node_url or remote_author.user is not None:
        return True, "Local author, no push needed"
    
    # Get the remote node credentials
    try:
        remote_node = RemoteNode.objects.get(base_url__istartswith=remote_author.node_url)
    except RemoteNode.DoesNotExist:
        return False, f"No remote node configured for {remote_author.node_url}"
    
    if not remote_node.enabled:
        return False, f"Remote node {remote_node.display_name} is disabled"
    
    # Build the inbox URL
    inbox_url = f"{remote_author.node_url.rstrip('/')}/api/authors/{remote_author.id}/inbox/"
    
    try:
        response = requests.post(
            inbox_url,
            auth=(remote_node.username, remote_node.password),
            headers={'Content-Type': 'application/json'},
            json=activity_data,
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            return True, f"Successfully sent {activity_type} to {remote_author.author_name}"
        else:
            return False, f"Remote inbox returned {response.status_code}: {response.text[:100]}"
    
    except requests.exceptions.RequestException as e:
        return False, f"Failed to reach remote inbox: {str(e)}"


def push_entry_to_followers(post):
    """
    Push a newly created entry to all followers' inboxes.
    Called after creating a POST or PUBLIC/FRIENDS entry.
    """
    import requests
    from .serializers import PostSerializer, AuthorSerializer
    
    # Only push PUBLIC and FRIENDS entries
    if post.visibility not in ['PUBLIC', 'FRIENDS']:
        return
    
    # Get all accepted followers
    followers = Following.objects.filter(
        followee=post.author,
        status='accepted'
    ).select_related('follower')
    
    # Serialize the post
    post_data = PostSerializer(post).data
    
    for following in followers:
        follower = following.follower
        
        # For FRIENDS visibility, only send to actual friends (mutual follows)
        if post.visibility == 'FRIENDS':
            is_friend = Following.objects.filter(
                follower=post.author,
                followee=follower,
                status='accepted'
            ).exists()
            if not is_friend:
                continue
        
        # Push to remote author's inbox
        success, message = _push_to_remote_inbox(follower, post_data, "entry")
        if not success:
            print(f"[Outbound] {message}")  # Log errors but don't fail the request


def push_like_to_author(like):
    """
    Push a like to the entry/comment author's inbox.
    """
    from .serializers import LikeSerializer
    
    # Determine who should receive the like
    if like.post:
        recipient = like.post.author
    elif like.comment:
        recipient = like.comment.author
    else:
        return  # No recipient
    
    # Don't push to self
    if recipient == like.author:
        return
    
    # Serialize the like
    like_data = LikeSerializer(like).data
    
    # Push to recipient's inbox
    success, message = _push_to_remote_inbox(recipient, like_data, "like")
    if not success:
        print(f"[Outbound] {message}")


def push_comment_to_author(comment):
    """
    Push a comment to the entry author's inbox.
    """
    from .serializers import CommentSerializer
    
    recipient = comment.post.author
    
    # Don't push to self
    if recipient == comment.author:
        return
    
    # Serialize the comment
    comment_data = CommentSerializer(comment).data
    
    # Push to recipient's inbox
    success, message = _push_to_remote_inbox(recipient, comment_data, "comment")
    if not success:
        print(f"[Outbound] {message}")


def push_follow_to_author(following):
    """
    Push a follow request to the followee's inbox.
    """
    followee = following.followee
    follower = following.follower
    
    # Build follow activity data
    follow_data = {
        "type": "follow",
        "actor": {
            "type": "author",
            "id": follower.get_url(),
            "displayName": follower.author_name,
            "web": follower.get_web_url()
        },
        "object": {
            "type": "author",
            "id": followee.get_url(),
            "displayName": followee.author_name,
            "web": followee.get_web_url()
        }
    }
    
    # Push to followee's inbox
    success, message = _push_to_remote_inbox(followee, follow_data, "follow")
    if not success:
        print(f"[Outbound] {message}")


# ========== ADMIN API ENDPOINTS FOR NODE MANAGEMENT ==========

class AuthorAdminListView(generics.ListAPIView):
    """
    GET /api/admin/authors/
    List all authors with admin details including approval status.
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        queryset = Author.objects.all().select_related('user')
        
        # Filter by approval status if provided
        is_approved = self.request.query_params.get('is_approved', None)
        if is_approved is not None:
            is_approved = is_approved.lower() == 'true'
            queryset = queryset.filter(is_approved=is_approved)
        
        return queryset.order_by('-created_at')


class AuthorAdminDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET /api/admin/authors/{id}/
    Retrieve author details for admin.
    
    PATCH /api/admin/authors/{id}/
    Update author approval status and other admin fields.
    
    DELETE /api/admin/authors/{id}/
    Delete author (cascades to posts, comments, etc.).
    
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        return Author.objects.all().select_related('user')


class AuthorBatchApproveView(generics.CreateAPIView):
    """
    POST /api/admin/authors/batch-approve/
    Batch approve multiple authors.
    
    Request body:
    {
        "author_ids": ["uuid1", "uuid2", ...]
    }
    
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorApprovalSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def create(self, request, *args, **kwargs):
        author_ids = request.data.get('author_ids', [])
        if not author_ids:
            return Response({'error': 'No author_ids provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate author IDs and filter existing ones
        try:
            authors = Author.objects.filter(id__in=author_ids)
            count = authors.update(is_approved=True)
            
            return Response({
                'success': True,
                'message': f'Successfully approved {count} author(s)',
                'approved_count': count
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AuthorBatchRejectView(generics.CreateAPIView):
    """
    POST /api/admin/authors/batch-reject/
    Batch reject (unapprove) multiple authors.
    
    Request body:
    {
        "author_ids": ["uuid1", "uuid2", ...]
    }
    
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorApprovalSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def create(self, request, *args, **kwargs):
        author_ids = request.data.get('author_ids', [])
        if not author_ids:
            return Response({'error': 'No author_ids provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            authors = Author.objects.filter(id__in=author_ids)
            count = authors.update(is_approved=False)
            
            return Response({
                'success': True,
                'message': f'Successfully rejected {count} author(s)',
                'rejected_count': count
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AuthorAdminCreateView(generics.CreateAPIView):
    """
    POST /api/admin/authors/create/
    Create a new author (admin only).
    Optionally creates associated User account.
    
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        
        # Create User if username and password provided
        user = None
        if 'username' in data and 'password' in data:
            username = data.pop('username')
            password = data.pop('password')
            email = data.pop('email', '')
            
            if User.objects.filter(username=username).exists():
                return Response(
                    {'error': f'User with username "{username}" already exists'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            data['user'] = user.id
        
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        author = serializer.save()
        
        return Response(
            AuthorAdminSerializer(author).data,
            status=status.HTTP_201_CREATED
        )


class AuthorApproveView(generics.UpdateAPIView):
    """
    PATCH /api/admin/authors/{id}/approve/
    Approve a single author.
    
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        return Author.objects.all()
    
    def update(self, request, *args, **kwargs):
        author = self.get_object()
        author.is_approved = True
        author.save()
        
        return Response(
            AuthorAdminSerializer(author).data,
            status=status.HTTP_200_OK
        )


class AuthorRejectView(generics.UpdateAPIView):
    """
    PATCH /api/admin/authors/{id}/reject/
    Reject (unapprove) a single author.
    
    Requires admin (superuser) authentication.
    """
    serializer_class = AuthorAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        return Author.objects.all()
    
    def update(self, request, *args, **kwargs):
        author = self.get_object()
        author.is_approved = False
        author.save()
        
        return Response(
            AuthorAdminSerializer(author).data,
            status=status.HTTP_200_OK
        )


# ========== IMAGE MANAGEMENT API ==========

class ImageAdminListView(generics.ListCreateAPIView):
    """
    GET /api/admin/images/
    List all uploaded images on the node.
    
    POST /api/admin/images/
    Upload a new image for node hosting (multipart/form-data).
    
    Requires admin (superuser) authentication.
    """
    serializer_class = UploadedImageSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        queryset = UploadedImage.objects.all().select_related('author')
        
        # Filter by author if provided
        author_id = self.request.query_params.get('author_id', None)
        if author_id:
            queryset = queryset.filter(author_id=author_id)
        
        return queryset.order_by('-uploaded_at')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def create(self, request, *args, **kwargs):
        """Handle image upload"""
        if 'image' not in request.FILES:
            return Response(
                {'error': 'No image file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        image_file = request.FILES['image']
        
        # Validate file size (max 10MB)
        if image_file.size > 10 * 1024 * 1024:
            return Response(
                {'error': 'Image file too large. Maximum size is 10MB'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate file type
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if image_file.content_type not in allowed_types:
            return Response(
                {'error': f'Invalid file type. Allowed types: {", ".join(allowed_types)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create UploadedImage
        uploaded_image = UploadedImage.objects.create(
            image=image_file,
            original_filename=image_file.name,
            file_size=image_file.size,
            author_id=request.data.get('author_id')  # Optional, can be None for admin uploads
        )
        
        serializer = UploadedImageSerializer(uploaded_image, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ImageAdminDetailView(generics.RetrieveDestroyAPIView):
    """
    GET /api/admin/images/{id}/
    Get image details.
    
    DELETE /api/admin/images/{id}/
    Delete an uploaded image.
    
    Requires admin (superuser) authentication.
    """
    serializer_class = UploadedImageSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = UploadedImage.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


# ========== REMOTE NODE MANAGEMENT API ==========

class RemoteNodeListView(generics.ListCreateAPIView):
    """
    GET /api/admin/nodes/
    List all configured remote nodes.
    
    POST /api/admin/nodes/
    Create a new remote node configuration.
    
    Requires admin (superuser) authentication.
    """
    serializer_class = RemoteNodeSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = RemoteNode.objects.all()


class RemoteNodeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET /api/admin/nodes/{id}/
    Get remote node details.
    
    PUT /api/admin/nodes/{id}/
    PATCH /api/admin/nodes/{id}/
    Update remote node configuration.
    
    DELETE /api/admin/nodes/{id}/
    Delete remote node configuration.
    
    Requires admin (superuser) authentication.
    """
    serializer_class = RemoteNodeSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = RemoteNode.objects.all()


# ========== NODE STATISTICS API ==========

class NodeStatisticsView(generics.RetrieveAPIView):
    """
    GET /api/admin/statistics/
    Get node statistics and management information.
    
    Returns:
    - Total authors, approved authors, pending authors
    - Total posts, comments, likes
    - Total uploaded images
    - Remote nodes count and status
    
    Requires admin (superuser) authentication.
    """
    permission_classes = [permissions.IsAdminUser]
    
    def get(self, request, *args, **kwargs):
        stats = {
            'total_authors': Author.objects.count(),
            'approved_authors': Author.objects.filter(is_approved=True).count(),
            'pending_authors': Author.objects.filter(is_approved=False).count(),
            'total_posts': Post.objects.count(),
            'total_comments': Comment.objects.count(),
            'total_likes': Like.objects.count(),
            'total_uploaded_images': UploadedImage.objects.count(),
            'remote_nodes_count': RemoteNode.objects.count(),
            'enabled_remote_nodes': RemoteNode.objects.filter(enabled=True).count(),
        }
        
        serializer = NodeStatisticsSerializer(stats)
        return Response(serializer.data, status=status.HTTP_200_OK)

        