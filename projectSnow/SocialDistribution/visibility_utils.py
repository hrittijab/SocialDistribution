from .models import Entry, Follow #for now just assuming this exists which they will


def get_visible_entries(viewer, owner):
    """

    -public entries visible to everyone
    -unlisted visible to followers or anyone with link
    -friends-only visible only to mutual followers
    -deleted hidden from everyone except admin
    """
    if viewer is None or not viewer.is_authenticated:
        return owner.entries.filter(visibility=Entry.PUBLIC)

    if hasattr(viewer, "author") and viewer.author == owner:
        return owner.entries.exclude(visibility=Entry.DELETED)

    me = getattr(viewer, "author", None)

    follows = Follow.objects.filter(follower=me, followee=owner, state="accepted").exists()
    followed_by = Follow.objects.filter(follower=owner, followee=me, state="accepted").exists()

    if follows and followed_by:
        #friends see all except deleted
        return owner.entries.exclude(visibility=Entry.DELETED)

    if follows:
        #followers see public + unlisted
        return owner.entries.filter(visibility__in=[Entry.PUBLIC, Entry.UNLISTED])

    #everyone else: only public
    return owner.entries.filter(visibility=Entry.PUBLIC)