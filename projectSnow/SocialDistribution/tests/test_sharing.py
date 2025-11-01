from django.test import TestCase, Client
from django.urls import reverse
from SocialDistribution.models import Author, Post
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class ShareViewTest(TestCase):
    """this tests includes setup, visibility checks, and template rendering."""
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.author = Author.objects.create(
            user=self.user,
            author_name='test',
            node_url='http://127.0.0.1:8000'
        )
        self.public_post = Post.objects.create(
            author=self.author,
            title='public post',
            content='public post',
            visibility=Post.PUBLIC
        )
        self.unlisted_post = Post.objects.create(
            author=self.author,
            title='unlisted post',
            content='unlisted post',
            visibility=Post.UNLISTED
        )
        self.friends_only_post = Post.objects.create(
            author=self.author,
            title='friends-only post',
            content='friends-only post',
            visibility=Post.FRIENDS
        )

    def test_share_public(self):
        """
        Test that a public post is accessible without login.
        """
        response = self.client.get(reverse('share', args=[self.author.id, self.public_post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shared.html')
        self.assertContains(response, 'shared post')
        self.assertContains(response, self.public_post.title)
        self.assertContains(response, self.public_post.content)

    def test_share_unlisted(self):
        """
        Test that an unlisted post is accessible without login.
        """
        response = self.client.get(reverse('share', args=[self.author.id, self.unlisted_post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shared.html')
        self.assertContains(response, 'shared post')
        self.assertContains(response, self.unlisted_post.title)
        self.assertContains(response, self.unlisted_post.content)

    def test_share_friends_only(self):
        """
        Test that a friends-only post is NOT accessible.
        It should return a 404.
        """
        response = self.client.get(reverse('share', args=[self.author.id, self.friends_only_post.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_share_non_existent_post(self):
        """
        Test invalid or random post id in copied url.
        """
        non_existent_post_id = uuid.uuid4()
        response = self.client.get(reverse('share', args=[self.author.id, non_existent_post_id]))
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_share_non_existent_author(self):
        """
        Test invalid or random author id in copied url.
        """
        non_existent_author_id = uuid.uuid4()
        response = self.client.get(reverse('share', args=[non_existent_author_id, self.public_post.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_share_template_context(self):
        """
        This is a basic test to ensure the template displays correctly.
        """
        response = self.client.get(reverse('share', args=[self.author.id, self.public_post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertIn('post', response.context)
        self.assertEqual(response.context['post'], self.public_post)
        self.assertIn('author', response.context)
        self.assertEqual(response.context['author'], self.author)
        self.assertIn('is_shared', response.context)
        self.assertTrue(response.context['is_shared'])

    def test_url_validity(self):
        """
        Test generated share url is valid and accessible.
        """
        # Generate the share URL using reverse
        share_url = reverse('share', args=[self.author.id, self.public_post.id])
        
        # Verify URL format
        expected_url_pattern = f'/entry/{self.author.id}/{self.public_post.id}/'
        self.assertEqual(share_url, expected_url_pattern)
        
        # Test generated url is accessible
        response = self.client.get(share_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shared.html')
        
        # Test contains the correct post content
        self.assertContains(response, self.public_post.title)
        self.assertContains(response, self.public_post.content)
        self.assertContains(response, self.author.author_name)

    def test_different_post_types(self):
        """
        Test generated url for different post visibility types.
        """
        # Test public post URL
        public_url = reverse('share', args=[self.author.id, self.public_post.id])
        response = self.client.get(public_url)
        self.assertEqual(response.status_code, 200)
        
        # Test unlisted post URL
        unlisted_url = reverse('share', args=[self.author.id, self.unlisted_post.id])
        response = self.client.get(unlisted_url)
        self.assertEqual(response.status_code, 200)
        
        # Test friends-only post URL (should return 404)
        friends_url = reverse('share', args=[self.author.id, self.friends_only_post.id])
        response = self.client.get(friends_url)
        self.assertEqual(response.status_code, 404)
