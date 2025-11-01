"""
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
The following written with completion assistance from Anysphere, Cursor: check that all api endpoints are being tested. if anything is missing add the test. 
The following written with completion assistance from Anysphere, Cursor: new api endpoints are added. check that all api endpoints are being tested. if anything is missing add the test. we also need malformed data checks.
"""
import json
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
        self.assertEqual(comments_data["type"], "comments")
        self.assertEqual(comments_data["count"], 2)
        self.assertEqual(len(comments_data["src"]), 2)
        
        # Verify comment order (newest first)
        self.assertEqual(comments_data["src"][0]['comment'], 'Second comment')
        self.assertEqual(comments_data["src"][1]['comment'], 'First comment')

    def test_get_comments_empty_list(self):
        """
        Test getting comments list for post with no comments.
        """
        response = self.client.get(self.comments_list_url(self.author1.id, self.public_post.id))
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["type"], "comments")
        self.assertEqual(data["count"], 0)
        self.assertEqual(len(data["src"]), 0)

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


    # ========== ADDITIONAL REQUIRED ENDPOINTS TESTS ==========
    
    def test_comments_by_entry_fqid_success(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/comments
        [local] Get comments on entry by FQID
        """
        # Create comments on the post
        Comment.objects.create(author=self.author2, post=self.public_post, comment='First comment')
        Comment.objects.create(author=self.author3, post=self.public_post, comment='Second comment')
        
        # Create FQID for the post
        entry_fqid = f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        
        response = self.client.get(f'/api/entries/{entry_fqid}/comments/')
        
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        
        # Check response format
        self.assertEqual(comments_data['type'], 'comments')
        self.assertIn('id', comments_data)
        self.assertIn('web', comments_data)
        self.assertIn('page_number', comments_data)
        self.assertIn('size', comments_data)
        self.assertIn('count', comments_data)
        self.assertIn('src', comments_data)
        
        # Check counts
        self.assertEqual(comments_data['count'], 2)
        self.assertEqual(len(comments_data['src']), 2)
        
        # Verify comment structure
        for comment in comments_data['src']:
            self.assertEqual(comment['type'], 'comment')
            self.assertIn('author', comment)
            self.assertIn('comment', comment)
            self.assertIn('contentType', comment)
            self.assertIn('published', comment)
            self.assertIn('id', comment)
            self.assertIn('entry', comment)
            self.assertIn('web', comment)
            self.assertIn('likes', comment)
    
    def test_comments_by_entry_fqid_invalid_format(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/comments with invalid FQID
        """
        invalid_fqid = "invalid-fqid-format"
        
        response = self.client.get(f'/api/entries/{invalid_fqid}/comments/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_comment_by_fqid_success(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/entries/{ENTRY_SERIAL}/comment/{REMOTE_COMMENT_FQID}
        [local, remote] Get specific comment by FQID
        """
        # Create a comment
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Test comment for FQID'
        )
        
        # Create comment FQID
        comment_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/{comment.id}"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comment/{comment_fqid}/')
        
        self.assertEqual(response.status_code, 200)
        comment_data = response.json()
        
        # Check response format
        self.assertEqual(comment_data['type'], 'comment')
        self.assertEqual(comment_data['author']['displayName'], 'Carlos')
        self.assertEqual(comment_data['comment'], 'Test comment for FQID')
        self.assertIn('contentType', comment_data)
        self.assertIn('published', comment_data)
        self.assertIn('id', comment_data)
        self.assertIn('entry', comment_data)
        self.assertIn('web', comment_data)
    
    def test_comment_by_fqid_invalid_format(self):
        """
        Test: GET /api/authors/{AUTHOR_SERIAL}/entries/{ENTRY_SERIAL}/comment/{REMOTE_COMMENT_FQID} with invalid FQID
        """
        invalid_fqid = "invalid-comment-fqid"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comment/{invalid_fqid}/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_commented_create_api_success(self):
        """
        Test: POST /api/authors/{AUTHOR_SERIAL}/commented/create
        [local] Create comment via commented endpoint
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        comment_data = {
            "type": "comment",
            "comment": "Test comment via commented API",
            "contentType": "text/plain",
            "entry": f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        }
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=json.dumps(comment_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        result = response.json()
        
        self.assertTrue(result['success'])
        self.assertIn('comment_id', result)
        self.assertEqual(result['message'], 'Comment created successfully')
        
        # Verify comment was created
        comment = Comment.objects.get(id=result['comment_id'])
        self.assertEqual(comment.comment, 'Test comment via commented API')
        self.assertEqual(comment.author, self.author2)
        self.assertEqual(comment.post, self.public_post)

    def test_commented_create_api_author_mismatch(self):
        """
        Ensure POST /api/authors/{AUTHOR_SERIAL}/commented/create rejects mismatched authenticated authors.
        """
        self.client.login(username='Carlos', password='ferrari2')

        comment_data = {
            "type": "comment",
            "comment": "Author mismatch",
            "contentType": "text/plain",
            "entry": f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        }

        response = self.client.post(
            f'/api/authors/{self.author3.id}/commented/create/',
            data=json.dumps(comment_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 403)
        result = response.json()
        self.assertIn('error', result)
        self.assertEqual(result['error'], 'Authenticated author does not match URL author')
    
    def test_commented_create_api_missing_type(self):
        """
        Test: POST /api/authors/{AUTHOR_SERIAL}/commented/create with missing type
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        comment_data = {
            "comment": "Test comment",
            "entry": f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        }
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=json.dumps(comment_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        result = response.json()
        
        self.assertIn('error', result)
        self.assertEqual(result['error'], 'Object type must be comment')
    
    def test_commented_create_api_unauthorized(self):
        """
        Test: POST /api/authors/{AUTHOR_SERIAL}/commented/create without authentication
        """
        comment_data = {
            "type": "comment",
            "comment": "Test comment",
            "entry": f"http://localhost:8000/api/authors/{self.author1.id}/entries/{self.public_post.id}"
        }
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=json.dumps(comment_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_commented_by_fqid_success(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/commented
        [local] Get comments by author FQID
        """
        # Create comments by Carlos
        Comment.objects.create(author=self.author2, post=self.public_post, comment='First comment')
        Comment.objects.create(author=self.author2, post=self.friends_post, comment='Second comment')
        
        # Create author FQID
        author_fqid = f"http://localhost:8000/api/authors/{self.author2.id}"
        
        response = self.client.get(f'/api/authors/{author_fqid}/commented/')
        
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        
        # Should be an array
        self.assertIsInstance(comments_data, list)
        self.assertEqual(len(comments_data), 2)
        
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
    
    def test_commented_by_fqid_invalid_format(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/commented with invalid FQID
        """
        invalid_fqid = "invalid-author-fqid"
        
        response = self.client.get(f'/api/authors/{invalid_fqid}/commented/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_comment_detail_by_fqid_success(self):
        """
        Test: GET /api/commented/{COMMENT_FQID}
        [local] Get comment by FQID
        """
        # Create a comment
        comment = Comment.objects.create(
            author=self.author2,
            post=self.public_post,
            comment='Test comment for detail FQID'
        )
        
        # Create comment FQID
        comment_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/{comment.id}"
        
        response = self.client.get(f'/api/commented/{comment_fqid}/')
        
        self.assertEqual(response.status_code, 200)
        comment_data = response.json()
        
        # Check response format
        self.assertEqual(comment_data['type'], 'comment')
        self.assertEqual(comment_data['author']['displayName'], 'Carlos')
        self.assertEqual(comment_data['comment'], 'Test comment for detail FQID')
        self.assertIn('contentType', comment_data)
        self.assertIn('published', comment_data)
        self.assertIn('id', comment_data)
        self.assertIn('entry', comment_data)
        self.assertIn('web', comment_data)
    
    def test_comment_detail_by_fqid_invalid_format(self):
        """
        Test: GET /api/commented/{COMMENT_FQID} with invalid FQID
        """
        invalid_fqid = "invalid-comment-fqid"
        
        response = self.client.get(f'/api/commented/{invalid_fqid}/')
        
        self.assertEqual(response.status_code, 400)
        error_data = response.json()
        self.assertIn('error', error_data)
    
    def test_comment_detail_by_fqid_nonexistent(self):
        """
        Test: GET /api/commented/{COMMENT_FQID} with nonexistent comment
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/commented/{nonexistent_fqid}/')
        
        self.assertEqual(response.status_code, 404)


    # ========== MALFORMED DATA TESTS ==========
    
    def test_create_comment_malformed_json(self):
        """
        Test: POST /api/comments/create/ with malformed JSON
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        malformed_data = '{"post_id": "invalid-uuid", "comment": "test"'  # Missing closing brace
        
        response = self.client.post(
            '/api/comments/create/',
            data=malformed_data,
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_create_comment_invalid_uuid(self):
        """
        Test: POST /api/comments/create/ with invalid UUID
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "post_id": "not-a-uuid",
            "comment": "test comment"
        }
        
        response = self.client.post(
            '/api/comments/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_create_comment_empty_comment(self):
        """
        Test: POST /api/comments/create/ with empty comment
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "post_id": str(self.public_post.id),
            "comment": ""
        }
        
        response = self.client.post(
            '/api/comments/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_create_comment_missing_fields(self):
        """
        Test: POST /api/comments/create/ with missing required fields
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        # Missing post_id
        invalid_data = {
            "comment": "test comment"
        }
        
        response = self.client.post(
            '/api/comments/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
        
        # Missing comment
        invalid_data2 = {
            "post_id": str(self.public_post.id)
        }
        
        response2 = self.client.post(
            '/api/comments/create/',
            data=json.dumps(invalid_data2),
            content_type='application/json'
        )
        
        self.assertNotEqual(response2.status_code, 200)
        self.assertIn(response2.status_code, [400, 500])
    
    def test_create_comment_nonexistent_post(self):
        """
        Test: POST /api/comments/create/ with nonexistent post ID
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "post_id": "99999999-9999-9999-9999-999999999999",
            "comment": "test comment"
        }
        
        response = self.client.post(
            '/api/comments/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_delete_comment_invalid_uuid(self):
        """
        Test: DELETE /api/comments/{COMMENT_ID}/delete/ with invalid UUID
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        response = self.client.delete('/api/comments/not-a-uuid/delete/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_delete_comment_nonexistent(self):
        """
        Test: DELETE /api/comments/{COMMENT_ID}/delete/ with nonexistent comment
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        response = self.client.delete('/api/comments/99999999-9999-9999-9999-999999999999/delete/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_like_comment_invalid_uuid(self):
        """
        Test: POST /api/comments/{COMMENT_ID}/like/ with invalid UUID
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        response = self.client.post('/api/comments/not-a-uuid/like/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_like_comment_nonexistent(self):
        """
        Test: POST /api/comments/{COMMENT_ID}/like/ with nonexistent comment
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        response = self.client.post('/api/comments/99999999-9999-9999-9999-999999999999/like/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_get_comments_list_invalid_uuid(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comments/ with invalid UUIDs
        Should return error, not HTTP 200 OK
        """
        # Invalid author ID
        response = self.client.get(f'/api/authors/not-a-uuid/entries/{self.public_post.id}/comments/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
        
        # Invalid post ID
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/not-a-uuid/comments/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_get_comments_list_nonexistent_author(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comments/ with nonexistent author
        Should return error, not HTTP 200 OK
        """
        response = self.client.get(f'/api/authors/99999999-9999-9999-9999-999999999999/entries/{self.public_post.id}/comments/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_get_comments_list_nonexistent_post(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comments/ with nonexistent post
        Should return error, not HTTP 200 OK
        """
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/99999999-9999-9999-9999-999999999999/comments/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_commented_list_invalid_uuid(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/commented/ with invalid UUID
        Should return error, not HTTP 200 OK
        """
        response = self.client.get('/api/authors/not-a-uuid/commented/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_commented_list_nonexistent_author(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/commented/ with nonexistent author
        Should return error, not HTTP 200 OK
        """
        response = self.client.get('/api/authors/99999999-9999-9999-9999-999999999999/commented/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_commented_detail_invalid_uuids(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/commented/{COMMENT_ID}/ with invalid UUIDs
        Should return error, not HTTP 200 OK
        """
        # Create a comment for testing
        comment = Comment.objects.create(author=self.author2, post=self.public_post, comment='Test comment')
        
        # Invalid author ID
        response = self.client.get(f'/api/authors/not-a-uuid/commented/{comment.id}/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
        
        # Invalid comment ID
        response = self.client.get(f'/api/authors/{self.author2.id}/commented/not-a-uuid/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_author_commented_detail_nonexistent(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/commented/{COMMENT_ID}/ with nonexistent IDs
        Should return error, not HTTP 200 OK
        """
        # Create a comment for testing
        comment = Comment.objects.create(author=self.author2, post=self.public_post, comment='Test comment')
        
        # Nonexistent author
        response = self.client.get(f'/api/authors/99999999-9999-9999-9999-999999999999/commented/{comment.id}/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
        
        # Nonexistent comment
        response = self.client.get(f'/api/authors/{self.author2.id}/commented/99999999-9999-9999-9999-999999999999/')
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_commented_create_malformed_json(self):
        """
        Test: POST /api/authors/{AUTHOR_ID}/commented/create/ with malformed JSON
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        malformed_data = '{"type": "comment", "comment": "test"'  # Missing closing brace
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=malformed_data,
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_commented_create_missing_entry(self):
        """
        Test: POST /api/authors/{AUTHOR_ID}/commented/create/ with missing entry field
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "type": "comment",
            "comment": "test comment"
            # Missing entry field
        }
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_commented_create_invalid_entry_url(self):
        """
        Test: POST /api/authors/{AUTHOR_ID}/commented/create/ with invalid entry URL
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "type": "comment",
            "comment": "test comment",
            "entry": "invalid-entry-url"
        }
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_commented_create_nonexistent_post_in_entry(self):
        """
        Test: POST /api/authors/{AUTHOR_ID}/commented/create/ with nonexistent post in entry URL
        Should return error, not HTTP 200 OK
        """
        self.client.login(username='Carlos', password='ferrari2')
        
        invalid_data = {
            "type": "comment",
            "comment": "test comment",
            "entry": f"http://localhost:8000/api/authors/{self.author1.id}/entries/99999999-9999-9999-9999-999999999999"
        }
        
        response = self.client.post(
            f'/api/authors/{self.author2.id}/commented/create/',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_comments_by_entry_fqid_malformed_fqid(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/comments/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-fqid"
        
        response = self.client.get(f'/api/entries/{malformed_fqid}/comments/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_comments_by_entry_fqid_nonexistent_post(self):
        """
        Test: GET /api/entries/{ENTRY_FQID}/comments/ with nonexistent post in FQID
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author1.id}/entries/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/entries/{nonexistent_fqid}/comments/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_comment_by_fqid_malformed_fqid(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comment/{COMMENT_FQID}/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-comment-fqid"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comment/{malformed_fqid}/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_comment_by_fqid_nonexistent_comment(self):
        """
        Test: GET /api/authors/{AUTHOR_ID}/entries/{POST_ID}/comment/{COMMENT_FQID}/ with nonexistent comment
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.public_post.id}/comment/{nonexistent_fqid}/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_commented_by_fqid_malformed_fqid(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/commented/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-author-fqid"
        
        response = self.client.get(f'/api/authors/{malformed_fqid}/commented/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_commented_by_fqid_nonexistent_author(self):
        """
        Test: GET /api/authors/{AUTHOR_FQID}/commented/ with nonexistent author
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/authors/{nonexistent_fqid}/commented/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])
    
    def test_comment_detail_by_fqid_malformed_fqid(self):
        """
        Test: GET /api/commented/{COMMENT_FQID}/ with malformed FQID
        Should return error, not HTTP 200 OK
        """
        malformed_fqid = "not-a-valid-comment-fqid"
        
        response = self.client.get(f'/api/commented/{malformed_fqid}/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 500])
    
    def test_comment_detail_by_fqid_nonexistent_comment(self):
        """
        Test: GET /api/commented/{COMMENT_FQID}/ with nonexistent comment
        Should return error, not HTTP 200 OK
        """
        nonexistent_fqid = f"http://localhost:8000/api/authors/{self.author2.id}/commented/99999999-9999-9999-9999-999999999999"
        
        response = self.client.get(f'/api/commented/{nonexistent_fqid}/')
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])

    def test_comments_visibility_controls(self):
        """
        Test: Comments on friends-only entries are visible only to friends and comment's author
        """
        # Create a comment on friends-only post by Carlos
        comment = Comment.objects.create(
            author=self.author2, 
            post=self.friends_post, 
            comment='Comment on friends-only post'
        )
        
        # Test 1: Post author (Charles) can see comments on their friends-only post
        self.client.login(username='Charles', password='ferrari')
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.friends_post.id}/comments/')
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        self.assertEqual(comments_data["count"], 1)
        self.assertEqual(len(comments_data["src"]), 1)
        self.assertEqual(comments_data["src"][0]['comment'], 'Comment on friends-only post')
        
        # Test 2: Comment author (Carlos) can see their own comment
        self.client.login(username='Carlos', password='ferrari2')
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.friends_post.id}/comments/')
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        self.assertEqual(comments_data["count"], 1)
        self.assertEqual(len(comments_data["src"]), 1)
        self.assertEqual(comments_data["src"][0]['comment'], 'Comment on friends-only post')
        
        # Test 3: Non-friend (Max) cannot see comments on friends-only post
        self.client.login(username='Max', password='redbull')
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.friends_post.id}/comments/')
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        self.assertEqual(comments_data["count"], 0)  # Should be empty
        self.assertEqual(len(comments_data["src"]), 0)
        
        # Test 4: Unauthenticated user cannot see comments on friends-only post
        self.client.logout()
        response = self.client.get(f'/api/authors/{self.author1.id}/entries/{self.friends_post.id}/comments/')
        self.assertEqual(response.status_code, 200)
        comments_data = response.json()
        self.assertEqual(comments_data["count"], 0)  # Should be empty
        self.assertEqual(len(comments_data["src"]), 0)


