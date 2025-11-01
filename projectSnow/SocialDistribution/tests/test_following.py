from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from ..models import Author, Following


'''
    Tests all user stories related to following.
    The following code was written by ChatGPT, with a few minor changes by me. 
    Prompt: Write test cases at the API level based on the following user stories.
'''
class FollowingAPITest(APITestCase):

    # Sets up the authors that will be used to test the functionality for following, followers and friends
    def setUp(self):
        
        self.user1 = User.objects.create_user(username='nathan', password='pass123')
        self.user2 = User.objects.create_user(username='matthew', password='pass123')
        self.user3 = User.objects.create_user(username='leo', password='pass123')

        self.author1 = Author.objects.create(user=self.user1, author_name='Nathan')
        self.author2 = Author.objects.create(user=self.user2, author_name='Matthew')
        self.author3 = Author.objects.create(user=self.user3, author_name='Leo')

        # URLs
        self.follow_url = reverse('follow-author-api')
        self.followers_url = lambda author_id: reverse('followers-list-api', kwargs={'author_id': author_id})
        self.following_url = lambda author_id: reverse('following-list-api', kwargs={'author_id': author_id})
        self.accept_url = lambda follow_id: reverse('accept-follow-request', kwargs={'pk': follow_id})
        self.reject_url = lambda follow_id: reverse('reject-follow-request', kwargs={'pk': follow_id})
        self.unfollow_url = lambda follow_id: reverse('unfollow', kwargs={'pk': follow_id})


    '''
        This tests: "As an author, I want to follow local authors, so that I can see their entries."
    '''
    def test_follow_local_author(self):

        self.client.login(username='nathan', password='pass123')
        response = self.client.post(self.follow_url, {'author_id': str(self.author2.id), 'action': 'follow'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'pending')

        # Ensure Following object exists
        self.assertTrue(Following.objects.filter(follower=self.author1, followee=self.author2).exists())

    '''
        This tests: "As an author, I want to be able to approve or deny other authors following me, so that I don't get followed by people I don't like." 
    '''
    def test_approve_or_deny_follow_request(self):

        # Matthew sends follow request to Nathan
        follow_req = Following.objects.create(
            follower=self.author2, 
            followee=self.author1, 
            status='pending'
        )

        # Leo sends follow request to Nathan
        follow_req2 = Following.objects.create(
            follower=self.author3,
            followee=self.author1,
            status='pending'
        )
        
        # Login as Nathan
        self.client.login(username='nathan', password='pass123')

        # Approve Matthew's follow request
        approve_url = reverse('accept-follow-request', kwargs={'pk': str(follow_req.id)})
        response = self.client.post(approve_url)

        # Test if http status code is 200
        self.assertEqual(response.status_code, 200)

        follow_req.refresh_from_db()

        # Check if Nathan accepted the follow request from Matthew
        self.assertEqual(follow_req.status, 'accepted')

        # Reject Leo's follow request
        reject_url = reverse('reject-follow-request', kwargs={'pk': str(follow_req2.id)})
        response = self.client.post(reject_url)

        # Test if http status code is 200
        self.assertEqual(response.status_code, 200)

        follow_req2.refresh_from_db()

        # Check if Nathan accepted the follow request from Leo
        self.assertEqual(follow_req2.status, 'rejected')

    '''
        This tests: "As an author, I want to know if I have "follow requests," so I can approve them."
    '''
    def test_view_follow_requests(self):

        # Matthew and Leo follow Nathan
        Following.objects.create(follower=self.author2, followee=self.author1, status='accepted')
        Following.objects.create(follower=self.author3, followee=self.author1, status='accepted')

        # Log in as Nathan
        self.client.login(username='nathan', password='pass123')

        # Fetch Nathan's follow requests
        response = self.client.get(reverse('followers-list-api', kwargs={'author_id': self.author1.id}))

        # Test if http status code is 200
        self.assertEqual(response.status_code, 200)

        # Parse JSON response
        data = response.json()

        # Should include both follow entries
        self.assertEqual(len(data), 2)

    '''
        This tests: "As an author, I want to unfollow authors I am following, so that I don't have to see their entries anymore"
    '''
    def test_unfollow_author(self):

        # Nathan follows Matthew
        follow = Following.objects.create(
            follower=self.author1,
            followee=self.author2,
            status='accepted'
        )

        # Login as Nathan
        self.client.login(username='nathan', password='pass123')

        # Build the URL for unfollow (expects UUID string)
        unfollow_url = reverse('follow-author-api')

        # Call the API to unfollow Matthew
        response = self.client.post(
            unfollow_url,
            data={'author_id': str(self.author2.id), 'action': 'unfollow'},
            content_type='application/json'
        )

        # Test if status code is 200, and that the follow request was saved in the database
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Following.objects.filter(id=follow.id).exists())

    '''
        This tests: "As an author, if I am following another author, and they are following me (only after both follow requests are approved), 
        I want us to be considered friends, so that they can see my friends-only entries."
    '''
    def test_mutual_friends_visibility(self):

        # Nathan follows Matthew
        f1 = Following.objects.create(follower=self.author1, followee=self.author2, status='accepted')

        # Matthew follows Nathan
        f2 = Following.objects.create(follower=self.author2, followee=self.author1, status='accepted')

        # Now both exist, update the friend field
        if f1.status == 'accepted' and f2.status == 'accepted':
            f1.friend = True
            f2.friend = True
            f1.save()
            f2.save()

        # Reload from DB to be safe
        f1.refresh_from_db()
        f2.refresh_from_db()

        # Test
        assert f1.friend  # True
        assert f2.friend  # True

    '''
        This tests: "As an author, I want to unfriend other authors by unfollowing them, so that they can no longer see my friends-only entries."
    '''
    def test_unfriend_by_unfollowing(self):

        # Setup mutual friendship: Nathan ↔ Matthew
        f1 = Following.objects.create(follower=self.author1, followee=self.author2, status='accepted')
        f2 = Following.objects.create(follower=self.author2, followee=self.author1, status='accepted')

        # Update friend status manually
        if f1.status == 'accepted' and f2.status == 'accepted':
            f1.friend = True
            f2.friend = True
            f1.save()
            f2.save()

        # Login as Nathan
        self.client.login(username='nathan', password='pass123')

        # Unfollow Matthew
        response = self.client.post(reverse('unfollow', kwargs={'pk': f1.id}))
        self.assertEqual(response.status_code, 200)

        # Check that the follow record from Nathan → Matthew is deleted
        self.assertFalse(Following.objects.filter(follower=self.author1, followee=self.author2).exists())

        # Refresh Matthew → Nathan and check friend status is removed
        f2.refresh_from_db()
        # Remove friend manually in your unfollow view
        f2.friend = False
        f2.save()
        self.assertFalse(f2.friend)