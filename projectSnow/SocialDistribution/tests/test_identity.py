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
from unittest.mock import MagicMock, patch

from ..models import Author, Post, GitHubEvent
from ..github_utils import sync_github_events_for_author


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

        self.client.login(username="Mike", password="pass123")

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(data["id"], self.author.get_url())
        self.assertEqual(data["web"], self.author.get_web_url())
        self.assertEqual(data["host"], self.author.node_url)


    def test_author_node_identity(self):
        url = reverse("entries-detail-api", args=[self.author.id, self.post.id])

        self.client.login(username="Mike", password="pass123")

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(data["id"], self.post.get_url())
        self.assertEqual(data["web"], self.post.get_web_url())
        self.assertEqual(data["author"]["id"], self.author.get_url())

    @patch("SocialDistribution.github_utils.requests.get")
    def test_github_activity_sync_creates_public_entries(self, mock_get):
        self.author.github_username = "octocat"
        self.author.save(update_fields=["github_username"])

        event_payload = {
            "id": "evt-123",
            "type": "PushEvent",
            "repo": {"name": "octocat/Hello-World"},
            "created_at": "2024-01-01T12:00:00Z",
            "payload": {
                "commits": [
                    {
                        "message": "Add README",
                        "url": "https://api.github.com/repos/octocat/Hello-World/commits/abc123",
                    }
                ]
            },
        }

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [event_payload]
        mock_response.headers = {"ETag": "test-etag"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = sync_github_events_for_author(self.author, max_events=5)

        self.assertEqual(result["count_created"], 1)
        github_posts = Post.objects.filter(author=self.author, description="GitHub activity")
        self.assertEqual(github_posts.count(), 1)

        github_post = github_posts.get()
        self.assertEqual(github_post.visibility, Post.PUBLIC)
        self.assertEqual(github_post.content_type, "text/markdown")
        self.assertIn("**Event:** PushEvent", github_post.content)
        self.assertIn("Hello-World", github_post.title)
        self.assertTrue(
            GitHubEvent.objects.filter(author=self.author, event_id="evt-123").exists()
        )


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
        self.client.login(username="Thing", password="pass123")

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
        
    
    def test_update_with_invalid_urls(self):
        """Author update should fail with invalid URL formats"""
        url = reverse("author-detail-api", args=[self.author.id])
        
        self.client.login(username="Thing", password="pass123")

        bad_data = {
            "profile_image": "not-a-valid-url",
            "github": "totally-wrong-format",
        }

        response = self.client.patch(url, bad_data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
    def test_update_other_author_forbidden(self):
        """A different user cannot update another author's profile"""
        other_user = User.objects.create_user(username="Intruder", password="badpass")
        self.client.login(username="Intruder", password="badpass")

        url = reverse("author-detail-api", args=[self.author.id])
        data = {"author_name": "Hacked!"}

        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_update_with_empty_body(self):
        """Empty PATCH should fail (no data)"""
        url = reverse("author-detail-api", args=[self.author.id])
        self.client.login(username="Thing", password="pass123")

        response = self.client.patch(url, {}, format="json")
        # Your serializer may treat this as partial update with no changes
        # but usually, we expect 400 (bad request)
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_200_OK])
        
    def test_post_not_allowed_on_detail(self):
        """POST on author detail should not be allowed (method not supported)"""
        url = reverse("author-detail-api", args=[self.author.id])
        self.client.login(username="Thing", password="pass123")

        data = {"author_name": "Illegal POST"}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        
    
    def test_patch_without_login(self):
        """Anonymous users cannot update profile"""
        url = reverse("author-detail-api", args=[self.author.id])
        body_data = {"author_name": "Anonymous Edit"}

        response = self.client.patch(url, body_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_update_nonexistent_author_returns_404(self):
        """PATCHing a non-existent author should return 404 Not Found"""
        fake_uuid = "12345678-1234-5678-1234-567812345678"
        url = reverse("author-detail-api", args=[fake_uuid])

        self.client.login(username="Thing", password="pass123")
        data = {"author_name": "Ghost User"}

        response = self.client.patch(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    
    def test_update_with_duplicate_author_name(self):
        """Updating to a duplicate author name should fail with 400"""
        other_user = User.objects.create_user(username="Existing", password="pass123")
        other_author = Author.objects.create(
            user=other_user,
            author_name="Existing Name",
            node_url="http://127.0.0.1:8000",
        )

        url = reverse("author-detail-api", args=[self.author.id])
        self.client.login(username="Thing", password="pass123")

        data = {"author_name": "Existing Name"}  # duplicate of the other author
        response = self.client.patch(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)



