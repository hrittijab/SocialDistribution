from django.urls import path
from . import views

urlpatterns = [
    
    # ========== Authentication URLs ==========
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # ========== Frontend/Template URLs ==========
    path('stream/', views.stream_view, name='stream'),
    path('authors/list/', views.authors_list_view, name='authors-list'),
    path('authors/<uuid:author_id>/profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit_view, name='profile-edit'),
    
    # Entry/Post frontend URLs
    path('entries/create/', views.entry_create_view, name='entry-create'),
    path('authors/<uuid:author_id>/posts/<uuid:post_id>/', views.entry_detail_view, name='entry-detail'),
    path('authors/<uuid:author_id>/posts/<uuid:post_id>/edit/', views.entry_edit_view, name='entry-edit'),
    path('authors/<uuid:author_id>/posts/<uuid:post_id>/comment/', views.add_comment_view, name='add-comment'),

    # Following URLs
    path("follow-requests/", views.followReqs, name="follow-requests"),
    path("follow-requests/<uuid:pk>/accept/", views.accept_follow_request, name="accept-follow-request"),
    path("follow-requests/<uuid:pk>/reject/", views.reject_follow_request, name="reject-follow-request"),
    path("follow-requests/<uuid:pk>/unfollow/", views.unfollow, name="unfollow"),

    
    # ========== API URLs ==========
    # Authors API
    path('api/authors/', views.AuthorListView.as_view(), name='authors-api'),
    path('api/authors/<uuid:pk>/', views.AuthorDetailView.as_view(), name='author-detail-api'),
    
    # Posts/Entries API
    path('api/authors/<uuid:author_id>/posts/', views.PostListCreateView.as_view(), name='posts-list-api'),
    path('api/authors/<uuid:author_id>/posts/<uuid:pk>/', views.PostDetailView.as_view(), name='posts-detail-api'),
    path('api/authors/<uuid:author_id>/entries/', views.VisibleEntriesView.as_view(), name='visible-entries-api'),
    
    # Comments API
    path('api/authors/<uuid:author_id>/posts/<uuid:post_id>/comments/', views.CommentListView.as_view(), name='comments-list-api'),
    path('api/authors/<uuid:author_id>/posts/<uuid:post_id>/comments/create/', views.CommentCreateView.as_view(), name='comment-create-api'),
    path('api/posts/<uuid:post_id>/comments/', views.CommentListView.as_view(), name='post-comments-api'),
    path('api/comments/create/', views.create_comment_api, name='create-comment-api'),
    path('api/comments/<uuid:comment_id>/delete/', views.delete_comment_api, name='delete-comment-api'),
    
    # Likes API
    path('api/authors/<uuid:author_id>/posts/<uuid:post_id>/likes/', views.PostLikesView.as_view(), name='post-likes-api'),
    path('api/authors/<uuid:author_id>/liked/create/', views.LikeCreateView.as_view(), name='like-create-api'),
    path('api/likes/', views.like_post_api, name='like-post-api'),

    # Following API
    path("follow-requests/create", views.FollowingListView.as_view(), name="create-follow-requests"),
    path('api/follow/', views.follow_author_api, name='follow-author-api'),
]
