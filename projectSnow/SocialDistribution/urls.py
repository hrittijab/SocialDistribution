
from django.urls import path
from . import views

urlpatterns = [

    # ========== Authentication URLs ==========
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # ========== Frontend / Template URLs ==========
    path('stream/', views.stream_view, name='stream'),
    path('authors/list/', views.authors_list_view, name='authors-list'),
    # path('profile/', views.profile_view, name='me-profile'),
    path('profile/edit/', views.profile_edit_view, name='profile-edit'),
    path("profile/edit/", views.profile_update_view, name="profile-edit"),


    # Entries / Posts
    path('entries/create/', views.entry_create_view, name='entry-create'),
    path('authors/<uuid:author_id>/posts/<uuid:post_id>/', views.entry_detail_view, name='entry-detail'),
    path('authors/<uuid:author_id>/posts/<uuid:post_id>/edit/', views.entry_edit_view, name='entry-edit'),
    path('authors/<uuid:author_id>/posts/<uuid:post_id>/comment/', views.add_comment_view, name='add-comment'),
    path('authors/<uuid:author_id>/public/', views.author_public_profile, name='author-public-profile'),
    path('authors/<uuid:author_id>/profile/', views.profile_view, name='profile'),   


    path('entry/<uuid:author_id>/<uuid:post_id>/', views.share_view, name='share'),

    # ========== Follow Request / Following ==========
    path("follow/requests/", views.followReqs, name="followReqs"),
    path("follow-requests/<int:pk>/accept/", views.accept_follow_request, name="accept-follow"),
    path("follow-requests/<int:pk>/reject/", views.reject_follow_request, name="reject-follow"),
    path("follow-requests/<int:pk>/unfollow/", views.unfollow, name="unfollow-follow"),
    path('follow/accept/<int:pk>/', views.accept_follow_request, name='accept-follow-request'),
    path('follow/reject/<int:pk>/', views.reject_follow_request, name='reject-follow-request'),
    # ========== API URLs ==========
    # Authors
    path('api/authors/', views.AuthorListView.as_view(), name='authors-api'),
    path('api/authors/<uuid:pk>/', views.AuthorDetailView.as_view(), name='author-detail-api'),

    # Entries (spec-compliant)
    path('api/authors/<uuid:author_id>/entries/', views.PostListCreateView.as_view(), name='entries-list-api'),
    path('api/authors/<uuid:author_id>/entries/<uuid:pk>/', views.PostDetailView.as_view(), name='entries-detail-api'),

    # Comments (spec-compliant with "entries")
    path('api/authors/<uuid:author_id>/entries/<uuid:post_id>/comments/', views.CommentListView.as_view(), name='entry-comments-list-api'),
    
    # Local/custom comment endpoints
    path('api/comments/create/', views.create_comment_api, name='create-comment-api'),
    path('api/comments/<uuid:comment_id>/delete/', views.delete_comment_api, name='delete-comment-api'),
    path('api/comments/<uuid:comment_id>/like/', views.like_comment_api, name='like-comment-api'),

    # Likes (spec-compliant with "entries")
    path('api/authors/<uuid:author_id>/entries/<uuid:post_id>/likes/', views.PostLikesView.as_view(), name='entry-likes-api'),
    
    # Local/custom like endpoints
    path('api/authors/<uuid:author_id>/likes/create/', views.LikeCreateView.as_view(), name='like-create-api'),
    path('api/likes/', views.like_post_api, name='like-post-api'),

    # Following API
    path('api/authors/<uuid:author_id>/followers/', views.FollowersListView.as_view(), name='followers-list-api'),
    path('api/authors/<uuid:author_id>/following/', views.FollowingListView.as_view(), name='following-list-api'),
    path("api/follow/", views.follow_author_api, name="follow-author-api"), 
    path("api/follow/unfollow/<int:pk>/", views.unfollow, name="unfollow"),
    
    # Commented API (local endpoints - Part 1)
    path('api/authors/<uuid:author_id>/commented/', views.author_commented_list_api, name='author-commented-list-api'),
    path('api/authors/<uuid:author_id>/commented/<uuid:comment_id>/', views.author_commented_detail_api, name='author-commented-detail-api'),
    
    # Liked API (local endpoints - Part 1)
    path('api/authors/<uuid:author_id>/liked/', views.author_liked_list_api, name='author-liked-list-api'),
    path('api/authors/<uuid:author_id>/liked/<uuid:like_id>/', views.author_liked_detail_api, name='author-liked-detail-api'),
]
