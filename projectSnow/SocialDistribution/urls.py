from django.urls import path
from . import views

urlpatterns = [
    path("following/", views.followReqs, name="following"),

    # Home path
    path("", views.home, name="home"), 

    # Stream path
    path("stream/", views.stream, name="stream"),

    path("login/", views.login, name="login"),
    path("signup/", views.signup, name="signup"),

    # Author urls
    path('authors/', views.AuthorListView.as_view(), name='authors'),
    path('authors/<uuid:pk>/', views.AuthorDetailView.as_view(), name='author-detail'),
    path('authors/<uuid:author_id>/posts/', views.PostListCreateView.as_view(), name='posts-list'),
    path('authors/<uuid:author_id>/posts/<uuid:pk>/', views.PostDetailView.as_view(), name='posts-detail'),


    # Following urls
    path("follow-requests/", views.followReqs, name="follow-requests"),
    path("follow-requests/create", views.FollowingListView.as_view(), name="create-follow-requests"),
    path("follow-requests/<uuid:pk>/accept/", views.accept_follow_request, name="accept-follow-request"),
    path("follow-requests/<uuid:pk>/reject/", views.reject_follow_request, name="reject-follow-request"),
    path("follow-requests/<uuid:pk>/unfollow/", views.unfollow, name="unfollow"),

    path("profile/", views.profile, name="profile"),
]

