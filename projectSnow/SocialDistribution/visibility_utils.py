from .models import Post, Following, Entry

def get_visible_entries(viewer, owner):
    """
    - Public entries visible to everyone
    - Unlisted visible to followers or anyone with link
    - Friends-only visible only to mutual followers
    - Deleted hidden from everyone except admin
    """
    if viewer is None or not viewer.is_authenticated:
        return owner.entries.filter(visibility=Entry.PUBLIC)

    if hasattr(viewer, "author") and viewer.author == owner:
        return owner.entries.exclude(visibility=Entry.DELETED)

    me = getattr(viewer, "author", None)

    follows = Following.objects.filter(follower=me, followee=owner, status="accepted").exists()
    followed_by = Following.objects.filter(follower=owner, followee=me, status="accepted").exists()

    if follows and followed_by:
        # friends see all except deleted
        return owner.entries.exclude(visibility=Entry.DELETED)

    if follows:
        # followers see public + unlisted
        return owner.entries.filter(visibility__in=[Entry.PUBLIC, Entry.UNLISTED])

    # everyone else: only public
    return owner.entries.filter(visibility=Entry.PUBLIC)
