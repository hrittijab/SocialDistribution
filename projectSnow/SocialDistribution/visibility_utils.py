"""
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
"""
"""
The following written with completion assistance from Anysphere, Cursor: view all comments doesnt work after the latest pull
"""
from .models import Post, Following

def get_visible_entries(viewer, owner):
    """
    - Public entries visible to everyone
    - Unlisted visible to followers or anyone with link
    - Friends-only visible only to mutual followers
    - Deleted hidden from everyone except admin
    """
    if viewer is None or not viewer.is_authenticated:
        return owner.posts.filter(visibility=Post.PUBLIC)

    if hasattr(viewer, "author") and viewer.author == owner:
        return owner.posts.exclude(visibility=Post.DELETED)

    me = getattr(viewer, "author", None)

    follows = Following.objects.filter(follower=me, followee=owner, status="accepted").exists()
    followed_by = Following.objects.filter(follower=owner, followee=me, status="accepted").exists()

    if follows and followed_by:
        # friends see all except deleted
        return owner.posts.exclude(visibility=Post.DELETED)

    if follows:
        # followers see public + unlisted
        return owner.posts.filter(visibility__in=[Post.PUBLIC, Post.UNLISTED])

    # everyone else: only public
    return owner.posts.filter(visibility=Post.PUBLIC)
