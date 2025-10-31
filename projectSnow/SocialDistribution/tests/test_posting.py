from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from ..models import Author, Post
'''
Sources:
    ChatGPT GPT-5, OpenAI, 2025-10-19, https://chatgpt.com/c/68f549ca-41a4-8322-a127-51dc3267a9c1
    Got rid of two tests as they are not core to the Posting functionality.
'''
class PostingAPITest(APITestCase):
    # Sets up author needed to test post functionality.
    
    def setUp(self):
        # Create two authors with distinct users, and a superuser
        self.user1 = User.objects.create_user(username='author1', password='pass123')
        self.user2 = User.objects.create_user(username='author2', password='pass123')
        self.superuser = User.objects.create_superuser(username='admin', password='pass123')

        self.author1 = Author.objects.create(
            user=self.user1, 
            author_name ='author1', 
        )
        self.author2 = Author.objects.create(
            user=self.user2, 
            author_name ='author2', 
        )

        # create posts for author1
        self.post1 = Post.objects.create(
            author = self.author1,
            title='Post A',
            content='Content A'
        )
        self.post2 = Post.objects.create(
            author = self.author1,
            title='Post B',
            content='Content B'
        )
        # URL patterns
        self.list_url_author1 = reverse('entries-list-api', args=[self.author1.id])
        self.list_url_author2 = reverse('entries-list-api', args=[self.author2.id])
        self.detail_url = lambda post: reverse('entries-detail-api', args=[post.author.id, post.id])
    
    '''
        Ensure new post is automatically assigned to the author from the URL.
    '''
    def test_create_post_assigns_correct_author(self):
        self.client.login(username='author1', password='pass123')
        data = {'title': 'New Post', 'content': 'Created content'}
        response = self.client.post(self.list_url_author1, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        post = Post.objects.get(title='New Post')
        self.assertEqual(post.author, self.author1)


    '''
        Regular user should soft delete (mark-visibility='DELETED') instead of deleting.
    '''
    def test_soft_delete_for_regular_user(self):
        self.client.login(username='author1', password='pass123')
        response = self.client.delete(self.detail_url(self.post1))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.post1.refresh_from_db()
        self.assertEqual(self.post1.visibility, 'DELETED')
    
    '''
        Superuser should permanently delete the post.
    '''
    def test_hard_delete_for_superuser(self):
        self.client.login(username='admin', password='pass123')
        response = self.client.delete(self.detail_url(self.post1))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.assertFalse(Post.objects.filter(id=self.post1.id).exists())

    '''
        Ensure post can be updated by its owner.
    '''
    def test_update_post(self):
        self.client.login(username='author1', password='pass123')
        response = self.client.patch(self.detail_url(self.post1), {'title': 'Updated Title'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.post1.refresh_from_db()
        self.assertEqual(self.post1.title, 'Updated Title')