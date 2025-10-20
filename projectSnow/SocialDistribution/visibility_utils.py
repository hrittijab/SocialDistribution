
from .models import Post, Following

def get_visible_entries(viewer, owner):
    """
    In this function,
    -public entries visible to all
    -unlisted visible to followers
    -friends-only visible only to mutual followers
    -deleted hidden from everyone except admin
    """
    if viewer is None or not viewer.is_authenticated:
        return owner.posts.filter(visibility=Post.PUBLIC)

    if hasattr(viewer, "author") and viewer.author == owner:
        return owner.posts.exclude(visibility=Post.DELETED)

    me = getattr(viewer, "author", None)

    follows = Following.objects.filter(follower=me, followee=owner, status="accepted").exists()
    followed_by = Following.objects.filter(follower=owner, followee=me, status="accepted").exists()

    if follows and followed_by:
        #friends see all kind of posts except deleted
        return owner.posts.exclude(visibility=Post.DELETED)

    if follows:
        #followers see public and unlisted
        return owner.posts.filter(visibility__in=[Post.PUBLIC, Post.UNLISTED])

    #everyone else sees only public
    return owner.posts.filter(visibility=Post.PUBLIC)
