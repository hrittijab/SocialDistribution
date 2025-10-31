
"""
The following written with completion assistance from Anysphere, Cursor: help me implement the inbox related api endpoints for comments and likes. add anything else that is  missing from the above requirements. (25October)

"""
from .models import Post, Following

def can_access_post_comments_likes(viewer, post):
    """
    Check if viewer can access comments/likes on a specific post.
    Returns True if:
    - Post is PUBLIC (anyone can see)
    - Post is UNLISTED (anyone can see)
    - Post is FRIENDS-ONLY and viewer is a friend of the post author
    - Viewer is the post author
    """
    if post.visibility == Post.PUBLIC:
        return True
    
    if post.visibility == Post.UNLISTED:
        return True
    
    if post.visibility == Post.FRIENDS:
        # Check if viewer is a friend of the post author
        if viewer is None or not viewer.is_authenticated:
            return False
        
        if hasattr(viewer, "author") and viewer.author == post.author:
            return True
        
        me = getattr(viewer, "author", None)
        if me is None:
            return False
        
        # Check if they are mutual friends
        follows = Following.objects.filter(follower=me, followee=post.author, status="accepted").exists()
        followed_by = Following.objects.filter(follower=post.author, followee=me, status="accepted").exists()
        
        return follows and followed_by
    
    if post.visibility == Post.DELETED:
        return False
    
    return False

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
