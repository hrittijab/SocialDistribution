from django.test import TestCase, Client
from django.urls import reverse
from .models import Author, Following

# Create your tests here.


# Test for following
class FollowRequestTestCase(TestCase):

    def setUp(self):
        # Create two authors
        self.follower = Author.objects.create(author_name="Follower User", node_url="http://127.0.0.1:8000")
        self.followee = Author.objects.create(author_name="Followee User", node_url="http://127.0.0.1:8000")

        # Create a client and log in if needed (depends on your auth setup)
        self.client = Client()

        # Create a pending follow request
        self.follow_request = Following.objects.create(follower=self.follower, followee=self.followee)

    def test_follow_request_created(self):
        """Test that the follow request is created and has status pending."""
        fr = Following.objects.get(follower=self.follower, followee=self.followee)
        self.assertEqual(fr.status, "pending")

    def test_accept_follow_request_view(self):
        """Test accepting a follow request via your view."""
        url = reverse('accept-follow-request', kwargs={'pk': self.follow_request.id})
        response = self.client.post(url)
        
        # Refresh from DB
        self.follow_request.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.follow_request.status, "accepted")

    def test_reject_follow_request_view(self):
        """Test rejecting a follow request via your view."""
        url = reverse('reject-follow-request', kwargs={'pk': self.follow_request.id})
        response = self.client.post(url)
        
        self.follow_request.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.follow_request.status, "rejected")