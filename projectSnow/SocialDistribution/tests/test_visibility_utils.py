from django.test import TestCase
from django.contrib.auth.models import User
from SocialDistribution.models import Author, Post, Following
from SocialDistribution.visibility_utils import get_visible_entries


class VisibilityUtilsTest(TestCase):
    

    def setUp(self):
    
        self.viewer_user = User.objects.create_user(username="viewer", password="123")
        self.owner_user = User.objects.create_user(username="owner", password="123")

        self.viewer_author = Author.objects.create(user=self.viewer_user, author_name="Viewer")
        self.owner_author = Author.objects.create(user=self.owner_user, author_name="Owner")
        self.public_post = Post.objects.create(author=self.owner_author, title="Public", visibility=Post.PUBLIC)
        self.unlisted_post = Post.objects.create(author=self.owner_author, title="Unlisted", visibility=Post.UNLISTED)
        self.friends_post = Post.objects.create(author=self.owner_author, title="Friends", visibility=Post.FRIENDS)
        self.deleted_post = Post.objects.create(author=self.owner_author, title="Deleted", visibility=Post.DELETED)

    def test_unauthenticated_viewer_sees_only_public(self):
        visible = get_visible_entries(None, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertEqual(titles, ["Public"])

    def test_owner_sees_all_except_deleted(self):
        visible = get_visible_entries(self.owner_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertNotIn("Deleted", titles)
        self.assertEqual(set(titles), {"Public", "Unlisted", "Friends"})

    def test_mutual_followers_see_all_except_deleted(self):
        Following.objects.create(follower=self.viewer_author, followee=self.owner_author, status="accepted")
        Following.objects.create(follower=self.owner_author, followee=self.viewer_author, status="accepted")

        visible = get_visible_entries(self.viewer_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertNotIn("Deleted", titles)
        self.assertEqual(set(titles), {"Public", "Unlisted", "Friends"})

    def test_one_way_follow_sees_public_and_unlisted(self):
        Following.objects.create(follower=self.viewer_author, followee=self.owner_author, status="accepted")

        visible = get_visible_entries(self.viewer_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertEqual(set(titles), {"Public", "Unlisted"})

    def test_stranger_sees_only_public(self):
        visible = get_visible_entries(self.viewer_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertEqual(titles, ["Public"])

    def test_admin_can_see_deleted_posts(self):
        admin_user = User.objects.create_superuser(username="admin", password="admin")
        visible = get_visible_entries(admin_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertIn("Deleted", titles)
        self.assertIn("Public", titles)
        self.assertIn("Unlisted", titles)
        self.assertIn("Friends", titles)

    def test_non_admin_cannot_see_deleted_posts(self):
        Following.objects.create(follower=self.viewer_author, followee=self.owner_author, status="accepted")
        visible = get_visible_entries(self.viewer_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertNotIn("Deleted", titles)


    def test_viewer_without_author_profile(self):
        user_no_author = User.objects.create_user(username="noauthor", password="123")
        visible = get_visible_entries(user_no_author, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertEqual(titles, ["Public"])

    def test_malformed_follow_relationships(self):
        Following.objects.create(follower=self.viewer_author, followee=self.owner_author, status="invalid_status")
        visible = get_visible_entries(self.viewer_user, self.owner_author)
        titles = list(visible.values_list("title", flat=True))
        self.assertEqual(titles, ["Public"])

    def test_missing_author_returns_empty_queryset(self):
        with self.assertRaises(AttributeError):
            get_visible_entries(self.viewer_user, None)

    def test_deleted_author_handling(self):
        self.owner_author.delete()
        with self.assertRaises(Exception):
            get_visible_entries(self.viewer_user, self.owner_author)

