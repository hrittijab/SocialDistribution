'''
Chatgpt, OpenAI, I used it to see what kind of tests could be made and how to debug through them as well, 2025-10-19
'''

from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from ..models import Author, Post


class IdentityAPI(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Mike", password="pass123")
        self.author = Author.objects.create(
            user=self.user,
            author_name="Mike",
            node_url="http://127.0.0.1:8000",
        )
        self.post = Post.objects.create(
            author=self.author,
            title="Hello",
            content="World",
        )

    def test_author_endpoint_identity(self):
        url = reverse("author-detail-api", args=[self.author.id])

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(data["id"], self.author.get_url())
        self.assertEqual(data["web"], self.author.get_web_url())
        self.assertEqual(data["host"], self.author.node_url)


    def test_author_node_identity(self):
        url = reverse("entries-detail-api", args=[self.author.id, self.post.id])

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(data["id"], self.post.get_url())
        self.assertEqual(data["web"], self.post.get_web_url())
        self.assertEqual(data["author"]["id"], self.author.get_url())


class AuthorPublicProfile(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="midnight", password="pass123")
        self.author = Author.objects.create(
            user=self.user,
            author_name="midnight",
            node_url="http://127.0.0.1:8000",
        )

    def test_public_profile_without_login(self):
        url = reverse("author-public-profile", args=[self.author.id])

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["profile_author"], self.author)

    def test_public_profile_most_recent_first(self):
        now = timezone.now()
        public_new = Post.objects.create(
            author=self.author,
            title="Published right now",
            content="Latest post",
            published=now,
            visibility=Post.PUBLIC,
        )
        public_old = Post.objects.create(
            author=self.author,
            title="2018 post",
            content="very old content",
            published=now - timedelta(days=1),
            visibility=Post.PUBLIC,
        )
        Post.objects.create(
            author=self.author,
            title="Friends only",
            content="only for friends...",
            published=now - timedelta(days=2),
            visibility=Post.FRIENDS,
        )
        Post.objects.create(
            author=self.author,
            title="Deleted entry",
            content="not for you anymore...",
            published=now - timedelta(days=3),
            visibility=Post.DELETED,
        )

        url = reverse("author-public-profile", args=[self.author.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        posts = list(response.context["posts"])

        self.assertEqual(posts, [public_new, public_old])


class AuthorProfileEditAPI(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Thing", password="pass123")
        self.author = Author.objects.create(
            user=self.user,
            author_name="Thing",
            node_url="http://127.0.0.1:8000",
        )

    def test_author_update_profile(self):
        url = reverse("author-detail-api", args=[self.author.id])
        self.client.login(username="dave", password="pass123")

        body_data = {
            "author_name": "404 test",
            "profile_image": "https://cdn.example/404.png",
            "github": "https://github.com/404_Test",
            "description": "Testing right now",
        }

        response = self.client.patch(url, body_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.author.refresh_from_db()
        self.assertEqual(self.author.author_name, body_data["author_name"])
        self.assertEqual(self.author.description, body_data["description"])
        self.assertEqual(self.author.profile_image, body_data["profile_image"])
        self.assertEqual(self.author.github, body_data["github"])

        data = response.json()
        self.assertEqual(data["displayName"], body_data["author_name"])
        self.assertEqual(data["github"], body_data["github"])
        self.assertEqual(data["profileImage"], body_data["profile_image"])
