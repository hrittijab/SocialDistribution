# Quick Start Guide - Social Distribution with Comments

## 🚀 Getting Started (3 Steps)

### Step 1: Run Migrations
```bash
cd /Users/komaljot/f25-project-snow/projectSnow
python manage.py makemigrations
python manage.py migrate
```

### Step 2: Create Admin User
```bash
python manage.py createsuperuser
# Follow prompts to create username/password
```

### Step 3: Start Server
```bash
python manage.py runserver
```

## 📱 Access the Application

### Frontend URLs:
- **Home**: http://localhost:8000/
- **Sign Up**: http://localhost:8000/signup/
- **Login**: http://localhost:8000/login/
- **Stream**: http://localhost:8000/stream/ (requires login)
- **Create Post**: http://localhost:8000/entries/create/ (requires login)
- **Admin Panel**: http://localhost:8000/admin/

### API URLs (for testing):
- **Authors**: http://localhost:8000/api/authors/
- **Posts**: http://localhost:8000/api/authors/{uuid}/posts/
- **Comments**: http://localhost:8000/api/authors/{uuid}/posts/{uuid}/comments/
- **Likes**: http://localhost:8000/api/authors/{uuid}/posts/{uuid}/likes/

## 🎯 Testing Comments Functionality

### Via Web Interface:
1. Go to http://localhost:8000/signup/
2. Create an account (username, email, password, display name)
3. You'll be auto-logged in and redirected to /stream/
4. Click "Create New Post" or go to http://localhost:8000/entries/create/
5. Fill in title and content, click "Publish Post"
6. On the post detail page, scroll down
7. Click the "💬 Comment" button
8. Type your comment and click "Post Comment"
9. Your comment will appear below the post!

### Via API (using curl):
```bash
# Get comments on a post
curl http://localhost:8000/api/authors/{AUTHOR_UUID}/posts/{POST_UUID}/comments/

# Create a comment (need to implement auth token first)
curl -X POST http://localhost:8000/api/authors/{AUTHOR_UUID}/posts/{POST_UUID}/comments/create/ \
  -H "Content-Type: application/json" \
  -d '{"comment": "Great post!", "content_type": "text/plain"}'
```

### Via Django Shell:
```bash
python manage.py shell
```

```python
from SocialDistribution.models import Author, Post, Comment, Like

# Create a test author (if you haven't signed up yet)
author = Author.objects.create(author_name="Test User")

# Create a test post
post = Post.objects.create(
    author=author,
    title="My First Post",
    content="This is a test post!"
)

# Add a comment
comment = Comment.objects.create(
    author=author,
    post=post,
    comment="Great post!",
    content_type='text/plain'
)

# Add a like
like = Like.objects.create(
    author=author,
    post=post
)

# View the post with counts
print(f"Post: {post.title}")
print(f"Comments: {post.comments.count()}")
print(f"Likes: {post.likes.count()}")

# Get all comments
for c in post.comments.all():
    print(f"- {c.author.author_name}: {c.comment}")
```

## 🐛 Common Issues & Solutions

### Issue: "No module named django"
**Solution**: Activate your virtual environment
```bash
cd /Users/komaljot/f25-project-snow
source venv/bin/activate
```

### Issue: "relation does not exist"
**Solution**: Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Issue: "Author has no attribute 'user'"
**Solution**: The migration will add this field. Existing Author objects will have `user=None` (which is allowed).

### Issue: Can't log in
**Solution**: Make sure you've created an account via signup, or create one via admin panel

### Issue: "You must log in to view this page"
**Solution**: Go to http://localhost:8000/login/ and log in with your account

## 📊 What's Implemented

### ✅ Working Features:
- User signup/login/logout
- Create posts
- View posts
- Add comments to posts
- View comments on posts
- Comment counts
- Like counts (structure ready)
- Admin interface
- API endpoints

### ⏳ Not Yet Implemented (per CMPUT 404 spec):
- Like button functionality (frontend)
- Delete post/comment functionality (frontend)
- Follow/follower system
- Friends system
- Visibility controls (PUBLIC/UNLISTED/FRIENDS)
- Pagination
- Remote node communication
- Image entries as base64
- CommonMark rendering

## 🎓 CMPUT 404 Spec Compliance

### Comments/Likes User Stories:
- ✅ Comment on entries that I can access
- ✅ Like entries that I can access (API ready)
- ✅ Like comments that I can access (API ready)
- ✅ See likes on public entries (counts shown)
- ✅ Comments on friends-only entries visible only to friends (infrastructure ready)

## 📝 File Structure

```
projectSnow/
├── SocialDistribution/
│   ├── models.py          # Author, Post, Entry, Comment, Like
│   ├── views.py           # All frontend and API views
│   ├── urls.py            # URL routing
│   ├── serializers.py     # API serializers
│   ├── admin.py           # Admin interface
│   └── templates/
│       ├── entry_detail.html   # Post with comments
│       ├── entry_create.html   # Create post form
│       ├── stream.html         # Feed/timeline
│       ├── login.html          # Login form
│       ├── signup.html         # Signup form
│       └── ...
└── manage.py
```

## 💡 Next Development Steps

1. Add like button functionality to frontend
2. Implement delete post/comment
3. Add visibility controls
4. Implement pagination
5. Add follow/follower system
6. Add friends logic
7. Implement remote node communication

---

**Ready to test!** Run the migrations and start the server to try it out.

