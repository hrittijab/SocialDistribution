"""
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
The following written with completion assistance from Anysphere, Cursor: check that all api endpoints are being tested. if anything is missing add the test.
"""
import json
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from ..models import Author, Post, Comment, Like


class LikeAPITest(APITestCase):
    """
    Tests all user stories related to likes.
    Tests every API endpoint, functionality, and method for likes.
    """

    def setUp(self):
        # Create users and authors
        self.user1 = User.objects.create_user(username='Charles', password='ferrari')
        self.user2 = User.objects.create_user(username='Carlos', password='ferrari2')
        self.user3 = User.objects.create_user(username='Max', password='redbull')

        self.author1 = Author.objects.create(user=self.user1, author_name='Charles')
        self.author2 = Author.objects.create(user=self.user2, author_name='Carlos')
        self.author3 = Author.objects.create(user=self.user3, author_name='Max')

        # Create posts
        self.public_post = Post.objects.create(
            author=self.author1,
            title='Public Post',
            content='This is a public post',
            visibility=Post.PUBLIC
        )
        
        self.friends_post = Post.objects.create(
            author=self.author1,
            title='Friends Post',
            content='This is a friends-only post',
            visibility=Post.FRIENDS
        )

        # Create comments
        self.comment1 = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='A comment to like'
        )
        
        self.comment2 = Comment.objects.create(
            author=self.author3,
            post=self.public_post,
            comment='Another comment'
        )

        # URLs
        self.like_post_url = reverse('like-post-api')
        self.like_comment_url = lambda comment_id: reverse('like-comment-api', kwargs={'comment_id': comment_id})
        self.post_likes_url = lambda author_id, post_id: reverse('entry-likes-api', kwargs={'author_id': author_id, 'post_id': post_id})
        self.author_liked_list_url = lambda author_id: reverse('author-liked-list-api', kwargs={'author_id': author_id})
        self.author_liked_detail_url = lambda author_id, like_id: reverse('author-liked-detail-api', kwargs={'author_id': author_id, 'like_id': like_id})
        self.like_create_url = lambda author_id: reverse('like-create-api', kwargs={'author_id': author_id})

    def test_like_post_success(self):
        """
        Test: "As an author, I want to like entries that I can access, so I can show my appreciation."
        Tests POST /api/likes/
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {'post_id': str(self.public_post.id)}
        
        response = self.client.post(self.like_post_url, data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(response.json()['action'], 'liked')
        self.assertEqual(response.json()['like_count'], 1)
        
        # Verify like was created
        like = Like.objects.get(post=self.public_post, author=self.author2)
        self.assertIsNotNone(like)

    def test_unlike_post_success(self):
        """
        Test: "As an author, I want to unlike entries, so that I can change my mind about liking content."
        Tests POST /api/likes/ (when already liked)
        """
        # Create existing like
        Like.objects.create(author=self.author2, post=self.public_post)
        
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {'post_id': str(self.public_post.id)}
        
        response = self.client.post(self.like_post_url, data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(response.json()['action'], 'unliked')
        self.assertEqual(response.json()['like_count'], 0)
        
        # Verify like was removed
        self.assertFalse(Like.objects.filter(post=self.public_post, author=self.author2).exists())

    def test_like_post_multiple_users(self):
        """
        Test multiple users liking the same post.
        """
        self.client.login(username='Carlos', password='ferrari2')
        data = {'post_id': str(self.public_post.id)}
        response = self.client.post(self.like_post_url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['like_count'], 1)
        
        self.client.login(username='Max', password='redbull')
        response = self.client.post(self.like_post_url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['like_count'], 2)
        
        # Verify both likes exist
        likes = Like.objects.filter(post=self.public_post)
        self.assertEqual(likes.count(), 2)

    def test_like_post_same_user_twice(self):
        """
        Test same user liking post twice (should toggle).
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {'post_id': str(self.public_post.id)}
        
        # First like
        response1 = self.client.post(self.like_post_url, data, format='json')
        self.assertEqual(response1.status_code, 200)
        self.assertEqual(response1.json()['action'], 'liked')
        self.assertEqual(response1.json()['like_count'], 1)
        
        # Second like (should unlike)
        response2 = self.client.post(self.like_post_url, data, format='json')
        self.assertEqual(response2.status_code, 200)
        self.assertEqual(response2.json()['action'], 'unliked')
        self.assertEqual(response2.json()['like_count'], 0)


    def test_like_comment_multiple_users(self):
        """
        Test multiple users liking the same comment.
        """
        self.client.login(username='Carlos', password='ferrari2')
        response = self.client.post(self.like_comment_url(self.comment1.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['like_count'], 1)
        
        self.client.login(username='Max', password='redbull')
        response = self.client.post(self.like_comment_url(self.comment1.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['like_count'], 2)
        
        # Verify both likes exist
        likes = Like.objects.filter(comment=self.comment1)
        self.assertEqual(likes.count(), 2)

    def test_like_create_post_success(self):
        """POST /api/authors/{AUTHOR_ID}/likes/create/ creates a like on a post."""
        self.client.login(username='Carlos', password='ferrari2')

        response = self.client.post(
            self.like_create_url(self.author2.id),
            data={'post_id': str(self.public_post.id)},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        payload = response.json()
        self.assertEqual(payload['type'], 'like')
        self.assertEqual(payload['author']['displayName'], 'Carlos')
        created_like = Like.objects.get(author=self.author2, post=self.public_post)
        self.assertEqual(payload['object'], created_like.get_object_url())

    def test_like_create_comment_success(self):
        """POST /api/authors/{AUTHOR_ID}/likes/create/ creates a like on a comment."""
        self.client.login(username='Carlos', password='ferrari2')

        response = self.client.post(
            self.like_create_url(self.author2.id),
            data={'comment_id': str(self.comment1.id)},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        payload = response.json()
        self.assertEqual(payload['type'], 'like')
        self.assertEqual(payload['author']['displayName'], 'Carlos')
        created_like = Like.objects.get(author=self.author2, comment=self.comment1)
        self.assertEqual(payload['object'], created_like.get_object_url())

    def test_get_post_likes_success(self):
        """
      
        Tests GET /api/authors/{author_id}/entries/{post_id}/likes/
        """
        # Create likes
        Like.objects.create(author=self.author2, post=self.public_post)
        Like.objects.create(author=self.author3, post=self.public_post)
        
        response = self.client.get(self.post_likes_url(self.author1.id, self.public_post.id))
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()

        # Verify wrapped response structure
        self.assertEqual(likes_data['type'], 'likes')
        self.assertEqual(likes_data['count'], 2)
        self.assertIsInstance(likes_data['src'], list)
        self.assertEqual(len(likes_data['src']), 2)

        like_authors = [like['author']['displayName'] for like in likes_data['src']]
        self.assertIn('Carlos', like_authors)
        self.assertIn('Max', like_authors)

    def test_get_post_likes_empty(self):
        """
        Test getting likes list for post with no likes.
        """
        response = self.client.get(self.post_likes_url(self.author1.id, self.public_post.id))
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()

        self.assertEqual(likes_data['type'], 'likes')
        self.assertEqual(likes_data['count'], 0)
        self.assertEqual(len(likes_data['src']), 0)

    def test_get_post_likes_nonexistent_post(self):
        """
        Test getting likes list for non-existent post.
        """
        response = self.client.get(self.post_likes_url(self.author1.id, '00000000-0000-0000-0000-000000000000'))
        self.assertEqual(response.status_code, 404)

    def test_get_post_likes_nonexistent_author(self):
        """
        Test getting likes list for non-existent author.
        """
        response = self.client.get(self.post_likes_url('00000000-0000-0000-0000-000000000000', self.public_post.id))
        self.assertEqual(response.status_code, 404)

    def test_like_post_on_different_visibility_posts(self):
        """
        Test liking posts with different visibility levels.
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        # Like public post (should work)
        data = {'post_id': str(self.public_post.id)}
        response = self.client.post(self.like_post_url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        
        # Like friends-only post (should work if user can see it)
        data = {'post_id': str(self.friends_post.id)}
        response = self.client.post(self.like_post_url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])

    def test_like_api_response_format(self):
        """
        Test that like API responses follow the expected format.
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {'post_id': str(self.public_post.id)}
        response = self.client.post(self.like_post_url, data, format='json')
        
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        
        # Check response structure
        self.assertIn('success', response_data)
        self.assertIn('action', response_data)
        self.assertIn('like_count', response_data)

    def test_like_comment_api_response_format(self):
        """
        Test that like comment API responses follow the expected format.
        """
        self.client.login(username='Max', password='redbull')
        
        response = self.client.post(self.like_comment_url(self.comment1.id))
        
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        
        # Check response structure
        self.assertIn('success', response_data)
        self.assertIn('like_count', response_data)
        self.assertIn('message', response_data)

    
    def test_author_liked_list(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/liked
        [local] "Things Liked By Author" - Get a list of likes by AUTHOR_SERIAL
        """
        # Create multiple likes by Carlos
        Like.objects.create(author=self.author2, post=self.public_post)
        Like.objects.create(author=self.author2, comment=self.comment1)
        Like.objects.create(author=self.author2, comment=self.comment2)
        
        response = self.client.get(self.author_liked_list_url(self.author2.id))
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        
        # Check response format
        self.assertEqual(likes_data['type'], 'likes')
        self.assertIn('id', likes_data)
        self.assertIn('page_number', likes_data)
        self.assertIn('size', likes_data)
        self.assertIn('count', likes_data)
        self.assertIn('src', likes_data)
        
        # Check counts
        self.assertEqual(likes_data['count'], 3)
        self.assertEqual(len(likes_data['src']), 3)
        
        # Verify all likes are by Carlos
        for like in likes_data['src']:
            self.assertEqual(like['type'], 'like')
            self.assertEqual(like['author']['displayName'], 'Carlos')
            self.assertIn('published', like)
            self.assertIn('id', like)
            self.assertIn('object', like)

    def test_author_liked_empty(self):
        """
        Test getting likes list for author who hasn't liked anything.
        """
        response = self.client.get(self.author_liked_list_url(self.author1.id))
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        
        self.assertEqual(likes_data['type'], 'likes')
        self.assertEqual(likes_data['count'], 0)
        self.assertEqual(len(likes_data['src']), 0)

    def test_author_liked_pagination(self):
        """
        Test that liked list is paginated (returns ~5 likes per request).
        """
        # Create 7 likes by Carlos
        for i in range(7):
            post = Post.objects.create(
                author=self.author1,
                title=f'Post {i}',
                content=f'Content {i}',
                visibility=Post.PUBLIC
            )
            Like.objects.create(author=self.author2, post=post)
        
        response = self.client.get(self.author_liked_list_url(self.author2.id))
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        
        # Should return first 5 likes
        self.assertEqual(likes_data['count'], 7)
        self.assertEqual(len(likes_data['src']), 5)

    def test_author_liked_detail(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/liked/{LIKE_SERIAL}
        [local] Get a single like by AUTHOR_SERIAL
        """
        like = Like.objects.create(author=self.author2, post=self.public_post)
        
        response = self.client.get(self.author_liked_detail_url(self.author2.id, like.id))
        
        self.assertEqual(response.status_code, 200)
        like_data = response.json()
        
        # Check response format
        self.assertEqual(like_data['type'], 'like')
        self.assertEqual(like_data['author']['displayName'], 'Carlos')
        self.assertIn('published', like_data)
        self.assertIn('id', like_data)
        self.assertIn('object', like_data)


    # ========== ADDITIONAL REQUIRED ENDPOINTS TESTS ==========
    
    def test_likes_by_entry_fqid_success(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/likes
        [local] Get likes on entry by FQID
        """
        # Create likes on the post
        Like.objects.create(author=self.author2, post=self.public_post)
        Like.objects.create(author=self.author3, post=self.public_post)
        
        # Create FQID for the post
        entry_fqid = f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        
        response = self.client.get(f'/api/entries/{entry_fqid}/likes/')
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        
        # Check response format
        self.assertEqual(likes_data['type'], 'likes')
        self.assertIn('id', likes_data)
        self.assertIn('page_number', likes_data)
        self.assertIn('size', likes_data)
        self.assertIn('count', likes_data)
        self.assertIn('src', likes_data)
        
        # Check counts
        self.assertEqual(likes_data['count'], 2)
        self.assertEqual(len(likes_data['src']), 2)
        
        # Verify like structure
        for like in likes_data['src']:
            self.assertEqual(like['type'], 'like')
            self.assertIn('author', like)
            self.assertIn('published', like)
            self.assertIn('id', like)
            self.assertIn('object', like)
    
    def test_likes_by_entry_fqid_invalid_format(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/likes with invalid FQID
        """
        invalid_fqid = "invalid-fqid-format"
        
        response = self.client.get(f'/api/entries/{invalid_fqid}/likes/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_comment_likes_by_fqid_success(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/entries/{ENTRY_SERIAL}/comments/{COMMENT_FQID}/likes
        [local, remote] Get likes on specific comment
        """
        # Create a comment
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Test comment for likes'
        )
        
        # Create likes on the comment
        Like.objects.create(author=self.author1, comment=comment)
        Like.objects.create(author=self.author3, comment=comment)
        
        # Create comment FQID
        comment_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/{comment.id}"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comments/{comment_fqid}/likes/')
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        
        # Check response format
        self.assertEqual(likes_data['type'], 'likes')
        self.assertIn('id', likes_data)
        self.assertIn('page_number', likes_data)
        self.assertIn('size', likes_data)
        self.assertIn('count', likes_data)
        self.assertIn('src', likes_data)
        
        # Check counts
        self.assertEqual(likes_data['count'], 2)
        self.assertEqual(len(likes_data['src']), 2)
        
        # Verify like structure
        for like in likes_data['src']:
            self.assertEqual(like['type'], 'like')
            self.assertIn('author', like)
            self.assertIn('published', like)
            self.assertIn('id', like)
            self.assertIn('object', like)
    
    def test_comment_likes_by_fqid_invalid_format(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/entries/{ENTRY_SERIAL}/comments/{COMMENT_FQID}/likes with invalid FQID
        """
        invalid_fqid = "invalid-comment-fqid"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comments/{invalid_fqid}/likes/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_liked_by_fqid_success(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/liked
        [local] Get likes by author FQID
        """
        # Create likes by Carlos
        Like.objects.create(author=self.author2, post=self.public_post)
        Like.objects.create(author=self.author2, comment=self.comment1)
        
        # Create author FQID
        author_fqid = f"http://localhost:8000/api/authors/{self.author2.id}"
        
        response = self.client.get(f'/api/authors/{author_fqid}/liked/')
        
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        
        # Check response format
        self.assertEqual(likes_data['type'], 'likes')
        self.assertIn('id', likes_data)
        self.assertIn('page_number', likes_data)
        self.assertIn('size', likes_data)
        self.assertIn('count', likes_data)
        self.assertIn('src', likes_data)
        
        # Check counts
        self.assertEqual(likes_data['count'], 2)
        self.assertEqual(len(likes_data['src']), 2)
        
        # Verify all likes are by Carlos
        for like in likes_data['src']:
            self.assertEqual(like['type'], 'like')
            self.assertEqual(like['author']['displayName'], 'Carlos')
            self.assertIn('published', like)
            self.assertIn('id', like)
            self.assertIn('object', like)
    
    def test_liked_by_fqid_invalid_format(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/liked with invalid FQID
        """
        invalid_fqid = "invalid-author-fqid"
        
        response = self.client.get(f'/api/authors/{invalid_fqid}/liked/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_like_detail_by_fqid_success(self):
        """
        Test: GET /api/liked/{LIKE_FQID}
        [local] Get like by FQID
        """
        # Create a like
        like = Like.objects.create(author=self.author2, post=self.public_post)
        
        # Create like FQID
        like_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/liked/{like.id}"
        
        response = self.client.get(f'/api/liked/{like_fqid}/')
        
        self.assertEqual(response.status_code, 200)
        like_data = response.json()
        
        # Check response format
        self.assertEqual(like_data['type'], 'like')
        self.assertEqual(like_data['author']['displayName'], 'Carlos')
        self.assertIn('published', like_data)
        self.assertIn('id', like_data)
        self.assertIn('object', like_data)
    
    def test_like_detail_by_fqid_invalid_format(self):
        """
        Test: GET /api/liked/{LIKE_FQID} with invalid FQID
        """
        invalid_fqid = "invalid-like-fqid"
        
        response = self.client.get(f'/api/liked/{invalid_fqid}/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_like_detail_by_fqid_nonexistent(self):
        """
        Test: GET /api/liked/{LIKE_FQID} with nonexistent like
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/liked/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/liked/{nonexistent_fqid}/')
        
        self.assertEqual(response.status_code, 404)


    # ========== MALFORMED DATA TESTS ==========
    
    def test_like_post_malformed_json(self):
        """
        Test: POST /api/likes/ with malformed JSON
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        malformed_data = '{"post_id": "invalid-uuid"'  # Missing closing brace
        
        response = self.client.post(
            '/api/likes/',
            data=malformed_data,
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_like_post_invalid_uuid(self):
        """
        Test: POST /api/likes/ with invalid UUID
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "post_id": "not-a-uuid"
        }
        
        response = self.client.post(
            '/api/likes/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_like_post_missing_post_id(self):
        """
        Test: POST /api/likes/ with missing post_id field
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "comment": "some comment"  # Wrong field
        }
        
        response = self.client.post(
            '/api/likes/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_like_post_nonexistent_post(self):
        """
        Test: POST /api/likes/ with nonexistent post ID
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "post_id": "99999999-9999-9999-9999-999999999999"
        }
        
        response = self.client.post(
            '/api/likes/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_get_post_likes_invalid_uuid(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/likes/ with invalid UUIDs
        Should return error, not HTTP 200 OK
        """
        # Invalid author ID
        response = self.client.get(f'/api/authors/not-a-uuid/entries/{self.public_post.id}/likes/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
        
        # Invalid post ID
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/not-a-uuid/likes/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_get_post_likes_nonexistent_author(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/likes/ with nonexistent author
        Should return error, not HTTP 200 OK
        """
        response = self.client.get(f'/api/authors/99999999-9999-9999-9999-999999999999/entries/{self.public_post.id}/likes/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_get_post_likes_nonexistent_post(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/likes/ with nonexistent post
        Should return error, not HTTP 200 OK
        """
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/99999999-9999-9999-9999-999999999999/likes/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_liked_list_invalid_uuid(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/liked/ with invalid UUID
        Should return error, not HTTP 200 OK
        """
        response = self.client.get('/api/authors/not-a-uuid/liked/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_liked_list_nonexistent_author(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/liked/ with nonexistent author
        Should return error, not HTTP 200 OK
        """
        response = self.client.get('/api/authors/99999999-9999-9999-9999-999999999999/liked/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_liked_detail_invalid_uuids(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/liked/{LIKE_ID}/ with invalid UUIDs
        Should return error, not HTTP 200 OK
        """
        # Create a like for testing
        like = Like.objects.create(author=self.author2, post=self.public_post)
        
        # Invalid author ID
        response = self.client.get(f'/api/authors/not-a-uuid/liked/{like.id}/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
        
        # Invalid like ID
        response = self.client.get(f'/api/authors/{self.author2.id}/liked/not-a-uuid/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_liked_detail_nonexistent(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/liked/{LIKE_ID}/ with nonexistent IDs
        Should return error, not HTTP 200 OK
        """
        # Create a like for testing
        like = Like.objects.create(author=self.author2, post=self.public_post)
        
        # Nonexistent author
        response = self.client.get(f'/api/authors/99999999-9999-9999-9999-999999999999/liked/{like.id}/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
        
        # Nonexistent like
        response = self.client.get(f'/api/authors/{self.author2.id}/liked/99999999-9999-9999-9999-999999999999/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_likes_by_entry_fqid_malformed_fqid(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/likes/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-fqid"
        
        response = self.client.get(f'/api/entries/{malformed_fqid}/likes/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_likes_by_entry_fqid_nonexistent_post(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/likes/ with nonexistent post in FQID
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author1.id}/entries/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/entries/{nonexistent_fqid}/likes/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_comment_likes_by_fqid_malformed_fqid(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comments/{COMMENT_FQID}/likes/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-comment-fqid"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comments/{malformed_fqid}/likes/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_comment_likes_by_fqid_nonexistent_comment(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comments/{COMMENT_FQID}/likes/ with nonexistent comment
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comments/{nonexistent_fqid}/likes/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_liked_by_fqid_malformed_fqid(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/liked/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-author-fqid"
        
        response = self.client.get(f'/api/authors/{malformed_fqid}/liked/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_liked_by_fqid_nonexistent_author(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/liked/ with nonexistent author
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/authors/{nonexistent_fqid}/liked/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_like_detail_by_fqid_malformed_fqid(self):
        """
        Test: GET /api/liked/{LIKE_FQID}/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-like-fqid"
        
        response = self.client.get(f'/api/liked/{malformed_fqid}/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_like_detail_by_fqid_nonexistent_like(self):
        """
        Test: GET /api/liked/{LIKE_FQID}/ with nonexistent like
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/liked/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/liked/{nonexistent_fqid}/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])

    def test_likes_visibility_controls(self):
        """
        Test: Likes are only sent for public and unlisted entries
        """
        # Create a like on friends-only post by Carlos
        like = Like.objects.create(
            author=self.author2, 
            post=self.friends_post
        )
        
        # Test 1: Even post author cannot see likes on friends-only post
        self.client.login(username='Charles', password='ferrari')
        entry_fqid = f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.friends_post.id}"
        response = self.client.get(f'/api/entries/{entry_fqid}/likes/')
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        self.assertEqual(len(likes_data['src']), 0)  # Should be empty
        
        # Test 2: Comment author cannot see likes on friends-only post
        self.client.login(username='Carlos', password='ferrari2')
        response = self.client.get(f'/api/entries/{entry_fqid}/likes/')
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        self.assertEqual(len(likes_data['src']), 0)  # Should be empty
        
        # Test 3: Non-friend cannot see likes on friends-only post
        self.client.login(username='Max', password='redbull')
        response = self.client.get(f'/api/entries/{entry_fqid}/likes/')
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        self.assertEqual(len(likes_data['src']), 0)  # Should be empty
        
        # Test 4: Unauthenticated user cannot see likes on friends-only post
        self.client.logout()
        response = self.client.get(f'/api/entries/{entry_fqid}/likes/')
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        self.assertEqual(len(likes_data['src']), 0)  # Should be empty
        
        # Test 5: Likes on public posts are visible to everyone
        public_like = Like.objects.create(
            author=self.author2, 
            post=self.public_post
        )
        
        public_entry_fqid = f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        response = self.client.get(f'/api/entries/{public_entry_fqid}/likes/')
        self.assertEqual(response.status_code, 200)
        likes_data = response.json()
        self.assertEqual(len(likes_data['src']), 1)  # Should show the like


