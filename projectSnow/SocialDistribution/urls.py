from django.urls import path
from . import views

urlpatterns = [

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
    path('authors/<uuid:author_id>/entries/', views.VisibleEntriesView.as_view(), name='visible-entries'),

    # Following urls
    path("follow-requests/", views.followReqs, name="follow-requests"),

    path("profile/", views.profile, name="profile"),
]


