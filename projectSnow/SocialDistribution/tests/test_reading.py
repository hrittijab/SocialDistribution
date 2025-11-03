from django.test import TestCase, Client
from django.contrib.auth.models import User
from SocialDistribution.models import Author, Post, Following

class ReadingTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(username="owner", password="pass")
        self.viewer = User.objects.create_user(username="viewer", password="pass")
        self.author = Author.objects.create(user=self.user, author_name="Owner")
        self.viewer_author = Author.objects.create(user=self.viewer, author_name="Viewer")

        self.public_post = Post.objects.create(author=self.author, title="Public Post", visibility=Post.PUBLIC)
        self.unlisted_post = Post.objects.create(author=self.author, title="Unlisted Post", visibility=Post.UNLISTED)
        self.friends_post = Post.objects.create(author=self.author, title="Friends Post", visibility=Post.FRIENDS)
        self.deleted_post = Post.objects.create(author=self.author, title="Deleted Post", visibility=Post.DELETED)

    def test_public_entries_visible_in_stream(self):
        self.client.login(username="viewer", password="pass")
        response = self.client.get("/stream/")
        self.assertContains(response, "Public Post")

    def test_deleted_entries_not_visible(self):
        self.client.login(username="viewer", password="pass")
        response = self.client.get("/stream/")
        self.assertNotContains(response, "Deleted Post")

    def test_friends_and_unlisted_entries_visible_to_followers(self):
        Following.objects.create(follower=self.author, followee=self.viewer_author, status="accepted")
        Following.objects.create(follower=self.viewer_author, followee=self.author, status="accepted")

        self.client.login(username="viewer", password="pass")
        response = self.client.get("/stream/")
        self.assertContains(response, "Friends Post")
        self.assertContains(response, "Unlisted Post")

    def test_stream_sorted_by_recent(self):
        self.client.login(username="viewer", password="pass")
        response = self.client.get("/stream/")
        posts = response.context["posts"]
        self.assertTrue(all(posts[i].published >= posts[i+1].published for i in range(len(posts)-1)))

    def test_stream_unauthenticated_user_redirects(self):
        #unauthenticated users should be redirected/not crashed
        response = self.client.get("/stream/")
        self.assertIn(response.status_code, [302, 403]) 

    def test_stream_with_deleted_author(self):
        #deleted author shouldn't crash the stream view
        self.client.login(username="viewer", password="pass")
        self.author.delete()  
        try:
            response = self.client.get("/stream/")
            self.assertIn(response.status_code, [200, 302, 404])
        except Exception as e:
            self.fail(f"Stream crashed on deleted author: {e}")

    def test_stream_with_malformed_filter_query(self):
        self.client.login(username="viewer", password="pass")
        response = self.client.get("/stream/?filter=not_a_real_filter")
        self.assertEqual(response.status_code, 200)
        self.assertIn("posts", response.context)

    def test_stream_with_missing_posts_table_data(self):
        #if no posts exist, stream should still load
        Post.objects.all().delete()
        self.client.login(username="viewer", password="pass")
        response = self.client.get("/stream/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["posts"]), 0)

    def test_stream_with_corrupted_post_entry(self):
        #missing title should not crash
        broken_post = Post.objects.create(author=self.author, title="", visibility=Post.PUBLIC)
        self.client.login(username="viewer", password="pass")
        try:
            response = self.client.get("/stream/")
            self.assertEqual(response.status_code, 200)
            self.assertIn(broken_post, response.context["posts"])
        except Exception as e:
            self.fail(f"Stream crashed on malformed post: {e}")
