"""
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
The following written with completion assistance from Anysphere, Cursor: check that all api endpoints are being tested. if anything is missing add the test. 
"""
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from ..models import Author, Post, Comment, Like


class CommentAPITest(APITestCase):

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

        # URLs
        self.create_comment_url = reverse('create-comment-api')
        self.delete_comment_url = lambda comment_id: reverse('delete-comment-api', kwargs={'comment_id': comment_id})
        self.like_comment_url = lambda comment_id: reverse('like-comment-api', kwargs={'comment_id': comment_id})
        self.comments_list_url = lambda author_id, post_id: reverse('entry-comments-list-api', kwargs={'author_id': author_id, 'post_id': post_id})
        self.author_commented_list_url = lambda author_id: reverse('author-commented-list-api', kwargs={'author_id': author_id})
        self.author_commented_detail_url = lambda author_id, comment_id: reverse('author-commented-detail-api', kwargs={'author_id': author_id, 'comment_id': comment_id})

    def test_create_comment(self):
        """
        Test: "As an author, I want to comment on entries that I can access, so I can make a witty reply."
        Tests POST /api/comments/create/
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {
            'post_id': str(self.public_post.id),
            'comment': 'Witty reply'
        }
        
        response = self.client.post(self.create_comment_url, data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(response.json()['comment']['author_name'], 'Carlos')
        self.assertEqual(response.json()['comment']['comment'], 'Witty reply')
        
        # Verify comment was created in database
        comment = Comment.objects.get(post=self.public_post, author=self.author2)
        self.assertEqual(comment.comment, 'Witty reply')

    def test_create_comment_unauthorized(self):
        """
        Test creating comment without authentication.
        """
        data = {
            'post_id': str(self.public_post.id),
            'comment': 'Unauthorized comment'
        }
        
        response = self.client.post(self.create_comment_url, data, format='json')
        # Django redirects to login page when not authenticated
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_delete_comment_success(self):
        """
        Tests DELETE /api/comments/{comment_id}/delete/
        """
        # Create a comment
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Wrong thing commented'
        )
        
        self.client.login(username='Carlos', password='ferrari2')
        
        response = self.client.delete(self.delete_comment_url(comment.id))
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        
        # Verify comment was deleted
        self.assertFalse(Comment.objects.filter(id=comment.id).exists())

    def test_delete_comment_unauthorized(self):
        """
        Test deleting comment without authentication.
        """
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Unauthorized deletion attempt'
        )
        
        response = self.client.delete(self.delete_comment_url(comment.id))
        # Django redirects to login page when not authenticated
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_like_comment_success(self):
        """
        Test: "As an author, I want to like comments that I can access, so I can show my appreciation."
        Tests POST /api/comments/{comment_id}/like/
        """
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Random comment'
        )
        
        self.client.login(username='Max', password='redbull')
        
        response = self.client.post(self.like_comment_url(comment.id))
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        self.assertEqual(response.json()['like_count'], 1)
        
        # Verify like was created
        like = Like.objects.get(comment=comment, author=self.author3)
        self.assertIsNotNone(like)


    def test_get_comments_list_success(self):
        """
        Tests GET /api/authors/{author_id}/entries/{post_id}/comments/
        """
        # Create multiple comments
        Comment.objects.create(author=self.author2, post=self.public_post, comment='First comment')
        Comment.objects.create(author=self.author3, post=self.public_post, comment='Second comment')
        
        response = self.client.get(self.comments_list_url(self.author1.id, self.public_post.id))
        
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        self.assertEqual(len(comments_data), 2)
        
        # Verify comment order (newest first)
        self.assertEqual(comments_data[0]['comment'], 'Second comment')
        self.assertEqual(comments_data[1]['comment'], 'First comment')

    def test_get_comments_empty_list(self):
        """
        Test getting comments list for post with no comments.
        """
        response = self.client.get(self.comments_list_url(self.author1.id, self.public_post.id))
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 0)

    def test_get_comments_list_nonexistent_post(self):
        """
        Test getting comments list for non-existent post.
        """
        response = self.client.get(self.comments_list_url(self.author1.id, '00000000-0000-0000-0000-000000000000'))
        self.assertEqual(response.status_code, 404)


    def test_comment_api_response_format(self):
        """
        Test that comment API responses follow the expected format.
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {
            'post_id': str(self.public_post.id),
            'comment': 'Test comment format'
        }
        
        response = self.client.post(self.create_comment_url, data, format='json')
        
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        
        # Check response structure
        self.assertIn('success', response_data)
        self.assertIn('comment_id', response_data)
        self.assertIn('comment', response_data)
        self.assertIn('new_comment_count', response_data)
        
        # Check comment data structure
        comment_data = response_data['comment']
        self.assertIn('id', comment_data)
        self.assertIn('author_name', comment_data)
        self.assertIn('comment', comment_data)
        self.assertIn('published', comment_data)
        self.assertIn('likes_count', comment_data)


    def test_comment_author_relationship(self):
        """
        Test that comment author relationship is properly maintained.
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        data = {
            'post_id': str(self.public_post.id),
            'comment': 'Test author relationship'
        }
        
        response = self.client.post(self.create_comment_url, data, format='json')
        
        self.assertEqual(response.status_code, 200)
        comment_data = response.json()['comment']
        self.assertEqual(comment_data['author_name'], 'Carlos')
        
        # Verify in database
        comment = Comment.objects.get(post=self.public_post, comment='Test author relationship')
        self.assertEqual(comment.author, self.author2)
        self.assertEqual(comment.author.author_name, 'Carlos')

    # ==================== COMMENTED API TESTS (LOCAL ENDPOINTS - PART 1) ====================
    
    def test_author_commented_list_success(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/commented
        [local] Get a list of comments by AUTHOR_SERIAL
        """
        # Create multiple comments by Carlos
        Comment.objects.create(author=self.author2, post=self.public_post, comment='First comment')
        Comment.objects.create(author=self.author2, post=self.public_post, comment='Second comment')
        Comment.objects.create(author=self.author2, post=self.friends_post, comment='Third comment')
        
        response = self.client.get(self.author_commented_list_url(self.author2.id))
        
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        
        # Should be an array
        self.assertIsInstance(comments_data, list)
        self.assertEqual(len(comments_data), 3)
        
        # Verify all comments are by Carlos
        for comment in comments_data:
            self.assertEqual(comment['type'], 'comment')
            self.assertEqual(comment['author']['displayName'], 'Carlos')
            self.assertIn('comment', comment)
            self.assertIn('contentType', comment)
            self.assertIn('published', comment)
            self.assertIn('id', comment)
            self.assertIn('entry', comment)
            self.assertIn('web', comment)

    def test_author_commented_list_empty(self):
        """
        Test getting comments list for author who hasn't commented.
        """
        response = self.client.get(self.author_commented_list_url(self.author1.id))
        
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        
        self.assertIsInstance(comments_data, list)
        self.assertEqual(len(comments_data), 0)

    def test_author_commented_list_pagination(self):
        """
        Test that commented list is paginated (returns ~5 comments per request).
        """
        # Create 7 comments by Carlos
        for i in range(7):
            Comment.objects.create(
                author=self.author2,
                post=self.public_post,
                comment=f'Comment {i}'
            )
        
        response = self.client.get(self.author_commented_list_url(self.author2.id))
        
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        
        # Should return first 5 comments
        self.assertEqual(len(comments_data), 5)

    def test_author_commented_detail_success(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/commented/{COMMENT_SERIAL}
        [local] Get a single comment by AUTHOR_SERIAL
        """
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Test comment'
        )
        
        response = self.client.get(self.author_commented_detail_url(self.author2.id, comment.id))
        
        self.assertEqual(response.status_code, 200)
        comment_data = response.json()
        
        # Check response format
        self.assertEqual(comment_data['type'], 'comment')
        self.assertEqual(comment_data['author']['displayName'], 'Carlos')
        self.assertEqual(comment_data['comment'], 'Test comment')
        self.assertIn('contentType', comment_data)
        self.assertIn('published', comment_data)
        self.assertIn('id', comment_data)
        self.assertIn('entry', comment_data)
        self.assertIn('web', comment_data)


