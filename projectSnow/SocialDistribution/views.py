<<<<<<< Updated upstream
"""
Responses taken from ChatGPT: The follow button doesnt work and no follow requests are being sent through even with the follow model already implemented, add the necessary fixes.
Responses taken from ChatGPT: view all comments doesnt work after the latest pull
Responses taken from ChatGPT: post like seem to work but the comment like doesnt. 
Responses taken from ChatGPT: check that the front end is talking to the apis and remove/edit duplications

"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.contrib import messages
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.http import JsonResponse
from .models import Author, Post, Comment, Like, Following
from .serializers import AuthorSerializer, PostSerializer, EntrySerializer, CommentSerializer, LikeSerializer, FollowingSerializer, CommentsSerializer, LikesSerializer
from .visibility_utils import get_visible_entries


# ========== Authentication Views ==========

def login_view(request):
    """Handle user login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('stream')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'login.html')


def signup_view(request):
    """Handle user registration"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        display_name = request.POST.get('display_name', username)
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            # Create associated Author
            Author.objects.create(
                author_name=display_name,
                user=user
            )
            login(request, user)
            return redirect('stream')
    
    return render(request, 'signup.html')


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
        'comment_count': Comment.objects.count(),
        'like_count': Like.objects.count(),
        'recent_posts': Post.objects.all().order_by('-published')[:5]
    }
    
    return render(request, 'home.html', context)


@login_required
def stream_view(request):
    """Render the stream/feed page with filtering options."""
    viewer = request.user.author
    filter_type = request.GET.get("filter", "all")

    if request.user.is_superuser:
        posts = Post.objects.all().exclude(visibility=Post.DELETED)

    else:
        posts = Post.objects.none()
        my_posts = Post.objects.filter(author=viewer).exclude(visibility=Post.DELETED)
        posts |= my_posts

        if filter_type == "public":
            posts |= Post.objects.filter(visibility=Post.PUBLIC)

        elif filter_type == "friends":
            for author in Author.objects.exclude(id=viewer.id):
                visible_posts = get_visible_entries(request.user, author).filter(visibility=Post.FRIENDS)
                posts |= visible_posts

        elif filter_type == "images":
            posts |= Post.objects.filter(
                author=viewer,
                image__isnull=False
            ).exclude(image="")

        else: 
            for author in Author.objects.exclude(id=viewer.id):
                visible_posts = get_visible_entries(request.user, author)
                posts |= visible_posts
    posts = posts.exclude(visibility=Post.DELETED).order_by("-published").distinct()

    for post in posts:
        post.comments_count = post.comments.count()
        post.likes_count = post.likes.count()

    return render(request, "stream.html", {
        "posts": posts,
        "current_filter": filter_type
    })


@login_required
def profile_view(request, author_id):
    """Render author profile page"""
    author = get_object_or_404(Author, pk=author_id)
    if request.user.is_superuser:
        posts = Post.objects.filter(author=author).order_by('-published')
    else:
        posts = Post.objects.filter(author=author).exclude(visibility="DELETED").order_by('-published')
    
    
    for post in posts:
        post.comments_count = post.comments.count()
        post.likes_count = post.likes.count()
    
    follow_status = None
    if request.user.is_authenticated and hasattr(request.user, 'author'):
        following = Following.objects.filter(
            follower=request.user.author,
            followee=author
        ).first()
        if following:
            follow_status = following.status
    
    followers_count = Following.objects.filter(
        followee=author,
        status='accepted'
    ).count()
    
    following_count = Following.objects.filter(
        follower=author,
        status='accepted'
    ).count()
    
    return render(request, 'profile.html', {
        'profile_author': author,
        'posts': posts,
        'follow_status': follow_status,
        'followers_count': followers_count,
        'following_count': following_count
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
        return render(request, "entry_detail.html", {"post": entry, "author": author})

    visible_entries = get_visible_entries(request.user, author)
    if entry not in visible_entries:
        messages.error(request, "You don't have permission to view this entry.")
        return redirect("stream")

    comments = entry.comments.all().order_by("-published").prefetch_related('likes')
    entry.comments_count = comments.count()
    entry.likes_count = entry.likes.count()

    return render(request, "entry_detail.html", {
        "post": entry,
        "author": author,
        "comments": comments,
    })


def share_view(request, author_id, post_id):
    """View for shared posts, accessible without login for p/unlisted posts"""
    author = get_object_or_404(Author, pk=author_id)
    entry = get_object_or_404(Post, pk=post_id, author=author)
    
    # public or unlisted posts
    if entry.visibility not in [Post.PUBLIC, Post.UNLISTED]:
        return render(request, "404.html", status=404)
    
    # Show
    return render(request, "shared.html", {
        "post": entry,
        "author": author,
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


# ========== API Views ==========

class AuthorListView(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class AuthorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

'''
    PostListCreateView:
    - Ensures all post creation and retrieval is scoped to a specific author.
    - Prevents corss-author data leaks by always filtering through the URL's author_id.
    - Centralizes author-post ownership logic to maintain consistent behaviour.
'''
class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author).order_by('-published')

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        serializer.save(author=author)

'''
    PostDetailView:
    Provides controlled access to individual posts while preserving data integrity.
    Implements soft-deletion for regular users to keep references valid, 
    while allowing superusers to fully remove posts when required.
'''
class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author)
    
    def perform_destroy(self, instance):
        if self.request.user.is_superuser:
            instance.delete()
        else:
            instance.visibility = 'DELETED'
            instance.save(update_fields=['visibility'])
        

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
        return Comment.objects.filter(post=post).order_by('-published')


class CommentCreateView(generics.CreateAPIView):
    """Create a comment on a post"""
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        serializer.save(author=author, post=post)


# Like API Views  
class PostLikesView(generics.ListAPIView):
    """Get all likes on a post"""
    serializer_class = LikeSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        post = get_object_or_404(Post, pk=self.kwargs['post_id'], author=author)
        return Like.objects.filter(post=post).order_by('-published')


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
            serializer.save(author=author, post=post)
        elif comment_id:
            comment = get_object_or_404(Comment, pk=comment_id)
            serializer.save(author=author, comment=comment)
        else:
            raise ValueError("Must specify either post_id or comment_id")
        

# Following API views
class FollowingListView(generics.ListCreateAPIView):
    queryset = Following.objects.all()
    serializer_class = FollowingSerializer

@login_required
@require_POST
def like_post_api(request):
    import json
    try:
        data = json.loads(request.body)
        post_id = data.get('post_id')
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        post = get_object_or_404(Post, pk=post_id)
        author = request.user.author
        
        like, created = Like.objects.get_or_create(
            author=author,
            post=post
        )
        
        if not created:
            like.delete()
            new_count = post.likes.count()
            return JsonResponse({'success': True, 'action': 'unliked', 'like_count': new_count})
        
        new_count = post.likes.count()
        return JsonResponse({'success': True, 'action': 'liked', 'like_count': new_count})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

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
        post_id = data.get('post_id')
        comment_text = data.get('comment')
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        if not post_id or not comment_text:
            return JsonResponse({'success': False, 'message': 'Missing post_id or comment'})
        
        post = get_object_or_404(Post, pk=post_id)
        author = request.user.author
        
        comment = Comment.objects.create(
            author=author,
            post=post,
            comment=comment_text,
            content_type='text/plain'
        )
        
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
            'new_comment_count': post.comments.count()
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@login_required
def delete_comment_api(request, comment_id):
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'message': 'Invalid method'})
    
    try:
        comment = get_object_or_404(Comment, pk=comment_id)
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        if comment.author != request.user.author:
            return JsonResponse({'success': False, 'message': 'Permission denied'})
        
        comment.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})


@login_required
@require_POST
def like_comment_api(request, comment_id):
    """Like a comment"""
    try:
        print(f"Like comment API called - User: {request.user}, Comment ID: {comment_id}")
        
        if not hasattr(request.user, 'author'):
            print("User has no author profile")
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        comment = get_object_or_404(Comment, pk=comment_id)
        print(f"Comment found: {comment.id}")
        
        # Check if already liked
        existing_like = Like.objects.filter(author=request.user.author, comment=comment).first()
        if existing_like:
            print("Already liked this comment")
            return JsonResponse({'success': False, 'message': 'Already liked this comment'})
        
        # Create new like
        like = Like.objects.create(
            author=request.user.author,
            comment=comment
        )
        print(f"Like created: {like.id}")
        
        new_count = comment.likes.count()
        return JsonResponse({'success': True, 'like_id': str(like.id), 'like_count': new_count, 'message': 'Comment liked successfully'})
    except Exception as e:
        print(f"Error liking comment: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'message': str(e)})


def comment_likes_api(request, author_id, post_id, comment_fqid):
    """Get likes for a specific comment - CMPUT 404 spec endpoint"""
    try:
        # Decode the comment FQID (URL encoded)
        import urllib.parse
        comment_url = urllib.parse.unquote(comment_fqid)
        
        # Find the comment by its URL
        comment = Comment.objects.filter(
            author__node_url__in=[comment_url.split('/api/authors/')[0] + '/api/'],
            id__in=[comment_url.split('/commented/')[-1]]
        ).first()
        
        if not comment:
            return JsonResponse({'error': 'Comment not found'}, status=404)
        
        # Get likes for this comment
        likes = comment.likes.all()[:5]  # Return first 5 likes as per spec
        
        likes_data = {
            "type": "likes",
            "id": f"{comment.get_url()}/likes",
            "web": f"{comment.get_web_url()}/likes",
            "page_number": 1,
            "size": 50,
            "count": comment.likes.count(),
            "src": []
        }
        
        for like in likes:
            likes_data["src"].append({
                "type": "like",
                "author": AuthorSerializer(like.author).data,
                "published": like.published.isoformat(),
                "id": like.get_url(),
                "object": comment.get_url()
            })
        
        return JsonResponse(likes_data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


         

=======
"""
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
"""
"""
The following written with completion assistance from Anysphere, Cursor: The follow button doesnt work and no follow requests are being sent through even with the follow model already implemented, add the necessary fixes.
The following written with completion assistance from Anysphere, Cursor: view all comments doesnt work after the latest pull
The following written with completion assistance from Anysphere, Cursor: post like seem to work but the comment like doesnt. 
The following written with completion assistance from Anysphere, Cursor: check that the front end is talking to the apis and remove/edit duplications

"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.contrib import messages
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.http import JsonResponse
from .models import Author, Post, Comment, Like, Following
from .serializers import AuthorSerializer, PostSerializer, EntrySerializer, CommentSerializer, LikeSerializer, FollowingSerializer, CommentsSerializer, LikesSerializer
from .visibility_utils import get_visible_entries


# ========== Authentication Views ==========

def login_view(request):
    """Handle user login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('stream')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'login.html')


def signup_view(request):
    """Handle user registration"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        display_name = request.POST.get('display_name', username)
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            # Create associated Author
            Author.objects.create(
                author_name=display_name,
                user=user
            )
            login(request, user)
            return redirect('stream')
    
    return render(request, 'signup.html')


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
        'comment_count': Comment.objects.count(),
        'like_count': Like.objects.count(),
        'recent_posts': Post.objects.all().order_by('-published')[:5]
    }
    
    return render(request, 'home.html', context)


@login_required
def stream_view(request):
    """Render the stream/feed page with filtering options."""
    viewer = request.user.author
    filter_type = request.GET.get("filter", "all")

    if request.user.is_superuser:
        posts = Post.objects.all()
    else:
        my_posts = Post.objects.filter(author=viewer).exclude(visibility="DELETED")
        public_posts = Post.objects.filter(visibility="PUBLIC").exclude(author=viewer).exclude(visibility="DELETED")
        posts = (my_posts | public_posts).distinct()

    if filter_type == "public":
        posts = posts.filter(visibility="PUBLIC")
    elif filter_type == "friends":
        posts = posts.filter(visibility="FRIENDS")
    elif filter_type == "images":
        posts = posts.filter(image__isnull=False).exclude(image="")

    posts = posts.order_by("-published")

    for post in posts:
        post.comments_count = post.comments.count()
        post.likes_count = post.likes.count()

    return render(request, "stream.html", {
        "posts": posts,
        "current_filter": filter_type
    })


@login_required
def profile_view(request, author_id):
    """Render author profile page"""
    author = get_object_or_404(Author, pk=author_id)
    if request.user.is_superuser:
        posts = Post.objects.filter(author=author).order_by('-published')
    else:
        posts = Post.objects.filter(author=author).exclude(visibility="DELETED").order_by('-published')
    
    
    for post in posts:
        post.comments_count = post.comments.count()
        post.likes_count = post.likes.count()
    
    follow_status = None
    if request.user.is_authenticated and hasattr(request.user, 'author'):
        following = Following.objects.filter(
            follower=request.user.author,
            followee=author
        ).first()
        if following:
            follow_status = following.status
    
    followers_count = Following.objects.filter(
        followee=author,
        status='accepted'
    ).count()
    
    following_count = Following.objects.filter(
        follower=author,
        status='accepted'
    ).count()
    
    return render(request, 'profile.html', {
        'profile_author': author,
        'posts': posts,
        'follow_status': follow_status,
        'followers_count': followers_count,
        'following_count': following_count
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
        return render(request, "entry_detail.html", {"post": entry, "author": author})

    visible_entries = get_visible_entries(request.user, author)
    if entry not in visible_entries:
        messages.error(request, "You don't have permission to view this entry.")
        return redirect("stream")

    comments = entry.comments.all().order_by("-published").prefetch_related('likes')
    entry.comments_count = comments.count()
    entry.likes_count = entry.likes.count()

    return render(request, "entry_detail.html", {
        "post": entry,
        "author": author,
        "comments": comments,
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


# ========== API Views ==========

class AuthorListView(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class AuthorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

'''
    PostListCreateView:
    - Ensures all post creation and retrieval is scoped to a specific author.
    - Prevents corss-author data leaks by always filtering through the URL's author_id.
    - Centralizes author-post ownership logic to maintain consistent behaviour.
'''
class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author).order_by('-published')

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        serializer.save(author=author)

'''
    PostDetailView:
    Provides controlled access to individual posts while preserving data integrity.
    Implements soft-deletion for regular users to keep references valid, 
    while allowing superusers to fully remove posts when required.
'''
class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        return Post.objects.filter(author=author)
    
    def perform_destroy(self, instance):
        if self.request.user.is_superuser:
            instance.delete()
        else:
            instance.visibility = 'DELETED'
            instance.save(update_fields=['visibility'])
        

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
        return Comment.objects.filter(post=post).order_by('-published')


class CommentCreateView(generics.CreateAPIView):
    """Create a comment on a post"""
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        serializer.save(author=author, post=post)


# Like API Views  
class PostLikesView(generics.ListAPIView):
    """Get all likes on a post"""
    serializer_class = LikeSerializer

    def get_queryset(self):
        author = get_object_or_404(Author, pk=self.kwargs['author_id'])
        post = get_object_or_404(Post, pk=self.kwargs['post_id'], author=author)
        return Like.objects.filter(post=post).order_by('-published')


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
            serializer.save(author=author, post=post)
        elif comment_id:
            comment = get_object_or_404(Comment, pk=comment_id)
            serializer.save(author=author, comment=comment)
        else:
            raise ValueError("Must specify either post_id or comment_id")
        

# Following API views
class FollowingListView(generics.ListCreateAPIView):
    queryset = Following.objects.all()
    serializer_class = FollowingSerializer

@login_required
@require_POST
def like_post_api(request):
    import json
    try:
        data = json.loads(request.body)
        post_id = data.get('post_id')
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        post = get_object_or_404(Post, pk=post_id)
        author = request.user.author
        
        like, created = Like.objects.get_or_create(
            author=author,
            post=post
        )
        
        if not created:
            like.delete()
            new_count = post.likes.count()
            return JsonResponse({'success': True, 'action': 'unliked', 'like_count': new_count})
        
        new_count = post.likes.count()
        return JsonResponse({'success': True, 'action': 'liked', 'like_count': new_count})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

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
        post_id = data.get('post_id')
        comment_text = data.get('comment')
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        if not post_id or not comment_text:
            return JsonResponse({'success': False, 'message': 'Missing post_id or comment'})
        
        post = get_object_or_404(Post, pk=post_id)
        author = request.user.author
        
        comment = Comment.objects.create(
            author=author,
            post=post,
            comment=comment_text,
            content_type='text/plain'
        )
        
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
            'new_comment_count': post.comments.count()
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@login_required
def delete_comment_api(request, comment_id):
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'message': 'Invalid method'})
    
    try:
        comment = get_object_or_404(Comment, pk=comment_id)
        
        if not hasattr(request.user, 'author'):
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        if comment.author != request.user.author:
            return JsonResponse({'success': False, 'message': 'Permission denied'})
        
        comment.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})


@login_required
@require_POST
def like_comment_api(request, comment_id):
    """Like a comment"""
    try:
        print(f"Like comment API called - User: {request.user}, Comment ID: {comment_id}")
        
        if not hasattr(request.user, 'author'):
            print("User has no author profile")
            return JsonResponse({'success': False, 'message': 'Author profile required'})
        
        comment = get_object_or_404(Comment, pk=comment_id)
        print(f"Comment found: {comment.id}")
        
        # Check if already liked
        existing_like = Like.objects.filter(author=request.user.author, comment=comment).first()
        if existing_like:
            print("Already liked this comment")
            return JsonResponse({'success': False, 'message': 'Already liked this comment'})
        
        # Create new like
        like = Like.objects.create(
            author=request.user.author,
            comment=comment
        )
        print(f"Like created: {like.id}")
        
        new_count = comment.likes.count()
        return JsonResponse({'success': True, 'like_id': str(like.id), 'like_count': new_count, 'message': 'Comment liked successfully'})
    except Exception as e:
        print(f"Error liking comment: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'message': str(e)})


def comment_likes_api(request, author_id, post_id, comment_fqid):
    """Get likes for a specific comment - CMPUT 404 spec endpoint"""
    try:
        # Decode the comment FQID (URL encoded)
        import urllib.parse
        comment_url = urllib.parse.unquote(comment_fqid)
        
        # Find the comment by its URL
        comment = Comment.objects.filter(
            author__node_url__in=[comment_url.split('/api/authors/')[0] + '/api/'],
            id__in=[comment_url.split('/commented/')[-1]]
        ).first()
        
        if not comment:
            return JsonResponse({'error': 'Comment not found'}, status=404)
        
        # Get likes for this comment
        likes = comment.likes.all()[:5]  # Return first 5 likes as per spec
        
        likes_data = {
            "type": "likes",
            "id": f"{comment.get_url()}/likes",
            "web": f"{comment.get_web_url()}/likes",
            "page_number": 1,
            "size": 50,
            "count": comment.likes.count(),
            "src": []
        }
        
        for like in likes:
            likes_data["src"].append({
                "type": "like",
                "author": AuthorSerializer(like.author).data,
                "published": like.published.isoformat(),
                "id": like.get_url(),
                "object": comment.get_url()
            })
        
        return JsonResponse(likes_data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


         

>>>>>>> Stashed changes
        