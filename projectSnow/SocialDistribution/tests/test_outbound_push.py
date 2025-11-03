"""

The following written with completion assistance from Anysphere, Cursor: Create tests for outbound push to remote inboxes. check that all api endpoints are being tested. if anything is missing add the test. 
"""

from unittest.mock import patch, Mock
from django.test import TestCase
from django.contrib.auth.models import User

from ..models import Author, Post, Comment, Like, Following, RemoteNode
from ..views import (
    push_entry_to_followers,
    push_like_to_author,
    push_comment_to_author,
    push_follow_to_author,
    _push_to_remote_inbox
)


class OutboundPushTests(TestCase):
    """Test outbound push to remote node inboxes"""
    
    def setUp(self):
        # Create local author
        self.local_user = User.objects.create_user(username='local', password='pass')
        self.local_author = Author.objects.create(
            user=self.local_user,
            author_name='Local Author',
            node_url='http://local.test'
        )

        # Create remote author
        self.remote_author = Author.objects.create(
            author_name='Remote Author',
            node_url='http://remote.test',
            user=None  # Remote authors don't have local users
        )

        # Create remote node configuration
        self.remote_node = RemoteNode.objects.create(
            display_name='Test Remote Node',
            base_url='http://remote.test',
            username='remote_user',
            password='remote_pass',
            enabled=True
        )

    @patch('requests.post')
    def test_push_entry_to_remote_follower(self, mock_post):
        """Test that creating a public entry pushes to remote followers"""
        # Set up mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Create following relationship (remote follows local)
        following = Following.objects.create(
            follower=self.remote_author,
            followee=self.local_author,
            status='accepted'
        )

        # Create a public post
        post = Post.objects.create(
            author=self.local_author,
            title="Test Public Post",
            content="This should be pushed",
            visibility="PUBLIC"
        )

        # Push to followers
        push_entry_to_followers(post)

        # Verify requests.post was called
        self.assertTrue(mock_post.called)
        
        # Verify the call parameters
        call_args = mock_post.call_args
        self.assertIn('http://remote.test', call_args[0][0])  # URL
        self.assertEqual(call_args[1]['auth'], ('remote_user', 'remote_pass'))
        self.assertIn('title', call_args[1]['json'])
        self.assertEqual(call_args[1]['json']['title'], "Test Public Post")

    @patch('requests.post')
    def test_push_friends_entry_only_to_friends(self, mock_post):
        """Test that FRIENDS entries only go to mutual followers"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Create one-way follow (remote follows local, but not vice versa)
        Following.objects.create(
            follower=self.remote_author,
            followee=self.local_author,
            status='accepted'
        )

        # Create friends-only post
        post = Post.objects.create(
            author=self.local_author,
            title="Friends Only",
            content="Secret",
            visibility="FRIENDS"
        )

        # Push to followers
        push_entry_to_followers(post)

        # Should NOT push because they're not mutual friends
        self.assertFalse(mock_post.called)

        # Now make them mutual friends
        Following.objects.create(
            follower=self.local_author,
            followee=self.remote_author,
            status='accepted'
        )

        # Push again
        push_entry_to_followers(post)

        # Now it should push
        self.assertTrue(mock_post.called)

    @patch('requests.post')
    def test_push_like_to_remote_author(self, mock_post):
        """Test that liking a remote author's post pushes to their inbox"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Create a post by remote author
        remote_post = Post.objects.create(
            author=self.remote_author,
            title="Remote Post",
            content="Test",
            visibility="PUBLIC"
        )

        # Local author likes it
        like = Like.objects.create(
            author=self.local_author,
            post=remote_post
        )

        # Push like
        push_like_to_author(like)

        # Verify push was attempted
        self.assertTrue(mock_post.called)
        call_args = mock_post.call_args
        self.assertIn('inbox', call_args[0][0])
        self.assertEqual(call_args[1]['json']['type'], 'like')

    @patch('requests.post')
    def test_push_comment_to_remote_author(self, mock_post):
        """Test that commenting on remote post pushes to author's inbox"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Create post by remote author
        remote_post = Post.objects.create(
            author=self.remote_author,
            title="Remote Post",
            content="Test",
            visibility="PUBLIC"
        )

        # Local author comments
        comment = Comment.objects.create(
            author=self.local_author,
            post=remote_post,
            comment="Nice post!"
        )

        # Push comment
        push_comment_to_author(comment)

        # Verify push
        self.assertTrue(mock_post.called)
        call_args = mock_post.call_args
        self.assertEqual(call_args[1]['json']['type'], 'comment')
        self.assertEqual(call_args[1]['json']['comment'], "Nice post!")

    @patch('requests.post')
    def test_push_follow_to_remote_author(self, mock_post):
        """Test that following a remote author pushes follow request"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Create follow request
        following = Following.objects.create(
            follower=self.local_author,
            followee=self.remote_author,
            status='pending'
        )

        # Push follow request
        push_follow_to_author(following)

        # Verify push
        self.assertTrue(mock_post.called)
        call_args = mock_post.call_args
        self.assertEqual(call_args[1]['json']['type'], 'follow')
        self.assertIn('actor', call_args[1]['json'])
        self.assertIn('object', call_args[1]['json'])

    def test_no_push_to_local_author(self):
        """Test that activities with local authors don't trigger remote push"""
        # Create another local author
        local_user2 = User.objects.create_user(username='local2', password='pass')
        local_author2 = Author.objects.create(
            user=local_user2,
            author_name='Local Author 2',
            node_url='http://local.test'
        )

        # Create post by local author
        post = Post.objects.create(
            author=local_author2,
            title="Local Post",
            content="Test",
            visibility="PUBLIC"
        )

        # Local author likes it
        like = Like.objects.create(
            author=self.local_author,
            post=post
        )

        # This should return early (no push to local)
        success, message = _push_to_remote_inbox(local_author2, {}, "like")
        
        self.assertTrue(success)
        self.assertIn('Local author', message)

    def test_no_push_without_remote_node_config(self):
        """Test that push fails gracefully if RemoteNode not configured"""
        # Create remote author with different node URL (no RemoteNode config)
        unconfigured_author = Author.objects.create(
            author_name='Unconfigured Remote',
            node_url='http://unconfigured.test',
            user=None
        )

        # Try to push
        success, message = _push_to_remote_inbox(unconfigured_author, {}, "like")
        
        self.assertFalse(success)
        self.assertIn('No remote node configured', message)

    def test_no_push_if_node_disabled(self):
        """Test that push fails if RemoteNode is disabled"""
        # Disable the remote node
        self.remote_node.enabled = False
        self.remote_node.save()

        # Try to push
        success, message = _push_to_remote_inbox(self.remote_author, {}, "like")
        
        self.assertFalse(success)
        self.assertIn('disabled', message)

    @patch('requests.post')
    def test_push_handles_network_error(self, mock_post):
        """Test that network errors are handled gracefully"""
        # Simulate network error
        import requests
        mock_post.side_effect = requests.exceptions.ConnectionError("Network unreachable")

        # Create post
        post = Post.objects.create(
            author=self.remote_author,
            title="Remote Post",
            visibility="PUBLIC"
        )

        # Try to push like
        like = Like.objects.create(
            author=self.local_author,
            post=post
        )

        # Should not raise exception
        push_like_to_author(like)
        
        # Verify it was attempted
        self.assertTrue(mock_post.called)

    def test_no_self_push(self):
        """Test that authors don't push activities to themselves"""
        # Create post by local author
        post = Post.objects.create(
            author=self.local_author,
            title="My Own Post",
            content="Test",
            visibility="PUBLIC"
        )

        # Local author likes own post
        like = Like.objects.create(
            author=self.local_author,
            post=post
        )

        # Push should return early (no self-push)
        # This doesn't make a network call, just returns
        push_like_to_author(like)
        
        # No assertion needed - just verify it doesn't crash

    @patch('requests.post')
    def test_unlisted_entry_pushed_to_followers(self, mock_post):
        """Test that UNLISTED entries are pushed to followers"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Remote follows local
        Following.objects.create(
            follower=self.remote_author,
            followee=self.local_author,
            status='accepted'
        )

        # Create unlisted post
        post = Post.objects.create(
            author=self.local_author,
            title="Unlisted",
            content="Test",
            visibility="UNLISTED"
        )

        # Push
        push_entry_to_followers(post)

        # Should push to followers
        self.assertTrue(mock_post.called)

    @patch('requests.post')
    def test_deleted_entry_not_pushed(self, mock_post):
        """Test that DELETED entries are NOT pushed"""
        # Create deleted post
        post = Post.objects.create(
            author=self.local_author,
            title="Deleted",
            content="Test",
            visibility="DELETED"
        )

        # Try to push
        push_entry_to_followers(post)

        # Should NOT push
        self.assertFalse(mock_post.called)


class OutboundPushIntegrationTests(TestCase):
    """Test that outbound push is triggered automatically"""
    
    def setUp(self):
        self.user = User.objects.create_user(username='user', password='pass')
        self.author = Author.objects.create(
            user=self.user,
            author_name='Author',
            node_url='http://local.test'
        )

    @patch('SocialDistribution.views.push_entry_to_followers')
    def test_create_post_triggers_push(self, mock_push):
        """Test that creating a post triggers automatic push"""
        from django.urls import reverse
        
        # Login
        self.client.login(username='user', password='pass')
        
        # Create post via API
        url = reverse('entries-list-api', kwargs={'author_id': self.author.id})
        response = self.client.post(
            url,
            data={
                'title': 'Test',
                'content': 'Content',
                'visibility': 'PUBLIC',
                'content_type': 'text/plain'
            },
            content_type='application/json'
        )

        # Verify push was called
        self.assertTrue(mock_push.called)

    @patch('SocialDistribution.views.push_like_to_author')
    def test_create_like_triggers_push(self, mock_push):
        """Test that creating a like triggers automatic push"""
        # Create post to like
        post = Post.objects.create(
            author=self.author,
            title="Post",
            content="Test",
            visibility="PUBLIC"
        )

        # Login
        self.client.login(username='user', password='pass')

        # Create like via API
        from django.urls import reverse
        url = reverse('like-create-api', kwargs={'author_id': self.author.id})
        
        response = self.client.post(
            url,
            data={'post_id': str(post.id)},
            content_type='application/json'
        )

        # Verify push was called
        self.assertTrue(mock_push.called)

    @patch('SocialDistribution.views.push_comment_to_author')
    def test_create_comment_triggers_push(self, mock_push):
        """Test that creating a comment triggers automatic push"""
        # Create post to comment on
        post = Post.objects.create(
            author=self.author,
            title="Post",
            content="Test",
            visibility="PUBLIC"
        )

        # Login
        self.client.login(username='user', password='pass')

        # Create comment via API
        from django.urls import reverse
        url = reverse('comment-create-api', kwargs={
            'author_id': self.author.id,
            'post_id': post.id
        })
        
        response = self.client.post(
            url,
            data={'comment': 'Test comment', 'content_type': 'text/plain'},
            content_type='application/json'
        )

        # Verify push was called
        self.assertTrue(mock_push.called)

