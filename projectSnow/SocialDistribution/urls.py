from django.urls import path
from . import views

urlpatterns = [
    path('authors/', views.AuthorListView.as_view(), name='authors'),
    path('authors/<uuid:pk>/', views.AuthorDetailView.as_view(), name='author-detail'),
    path('authors/<uuid:author_id>/posts/', views.PostListCreateView.as_view(), name='posts-list'),
    path('authors/<uuid:author_id>/posts/<uuid:pk>/', views.PostDetailView.as_view(), name='posts-detail'),
    path('authors/<uuid:author_id>/posts/create', views.CreatePostView.as_view(), name='create-post'),
]
