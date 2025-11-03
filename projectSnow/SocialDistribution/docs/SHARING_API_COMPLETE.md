# Sharing Feature API Documentation

## Overview

The sharing feature allows users to generate and distribute links for public or unlisted posts, enabling cross-platform content sharing. 

---

## API Endpoint

### Endpoint Information
- **URL**: `/entry/<uuid:author_id>/<uuid:post_id>/`
- **Method**: `GET`
- **Content-Type**: `text/html`

### 1. When the API endpoint should be used

- Accessing a post through a shared link
- Users click on a shared link from social media or messaging platforms
- Sharing public or unlisted posts across different platforms(slack.,discord,etc.)
- Allowing non-registered users to view content

**Do not use this endpoint when:**
- Accessing friends-only posts 

### 2. How the API endpoint should be used

**Access:**
```javascript
// dev env: 
// http://localhost:8000/entry/{author_id}/{post_id}/
// for exmaple http://localhost:8000/entry/0ff14df0-53c5-49ca-979c-33c6323acd4e/10d46b90-4e3f-4240-b233-0c794fcd39cc/
//you can also use it in console in another way.
```

**HTTP GET Request:**
```bash
curl -X GET "http://localhost:8000/entry/a1b2c3d4-e5f6-7890-1234-567890abcdef/f0e9d8c7-b6a5-4321-fedc-ba9876543210/"
```

### 3. Why the API endpoint should or should not be used

from chatgpt 2025-10-18 https://chatgpt.com/c/68f3d10d-de90-8333-ae05-135ba8dd7a95

**Should use because:**
- **Public Access**: Enables content sharing without authentication barriers
- **Cross-Platform**: Works across different social media and messaging platforms
- **User-Friendly**: Simple URL structure that's easy to share and remember
- **Privacy Control**: Respects post visibility settings (PUBLIC/UNLISTED only)
- **Performance**: Lightweight endpoint with minimal database queries
- **SEO Friendly**: Direct links improve content discoverability

**Should NOT use because:**
- **Limited Functionality**: No interactive features (likes, comments, editing)
- **Privacy Restrictions**: Cannot access friends-only content
- **No User Context**: Cannot personalize content based on user preferences
- **Limited Analytics**: No user tracking or engagement metrics
- **Static Content**: Cannot display dynamic or personalized content

### 4. Examples

optimization from chatgpt 2025-10-18 https://chatgpt.com/c/68f3d10d-de90-8333-ae05-135ba8dd7a95

**Example 1: Access Public Post**
```bash
curl -X GET "http://localhost:8000/entry/0ff14df0-53c5-49ca-979c-33c6323acd4e/10d46b90-4e3f-4240-b233-0c794fcd39cc/"
```
**Response (200 OK):**
```html
<!--
The following written with completion assistance from Anysphere, Cursor: Given the requirements and restrictions make sure everything in the code is compliant with it.
-->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>test post - Shared Entry</title>
    
    <link rel="stylesheet" href="/static/css/modern.css">
    
</head>
<body>
    <header class="header">
        <div class="header-content">
            <a href="/" class="logo">Social Distribution</a>
            <nav>
                <ul class="nav-links">
                    
                    <li><a href="/login/">Login</a></li>
                    <li><a href="/signup/">Sign Up</a></li>
                    
                </ul>
            </nav>
        </div>
    </header>

    <main class="main-content">
        
<div style="max-width: 600px; margin: 2rem auto;">
  <div class="card" style="padding: 0; overflow: hidden; margin-bottom: 2rem;">
    <!-- Header -->
    <div style="padding: 1rem; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border-color);">
      <div style="display: flex; align-items: center; gap: 0.75rem;">
        
          <div style="width: 40px; height: 40px; border-radius: 50%; background: var(--light-blue); display: flex; align-items: center; justify-content: center; font-size: 1rem; color: var(--primary-blue);">
            TE
          </div>
        
        <div>
          <div><strong>test3</strong></div>
          <div style="color: var(--text-muted); font-size: 0.875rem;">17 hours, 59 minutes ago</div>
        </div>
      </div>
      <div style="display: flex; align-items: center; gap: 0.5rem;">
        <span class="status-tag status-public">PUBLIC</span>
      </div>
      <!-- <div style="display: flex; align-items: center; gap: 0.5rem;">
        <span class="status-tag status-public">PUBLIC</span>
        <span style="background: #10b981; color: white; padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.75rem; font-weight: 500;">
          Shared
        </span>
      </div> -->
    </div>

    <!-- Content -->
    <div style="background: var(--white); padding: 2rem;">
      

      
        <h3 style="margin: 0 0 1rem 0; color: var(--text-dark);">test post</h3>
      

      
        <div style="color: var(--text-color); line-height: 1.6; text-align: left;">
          
            test
          
        </div>
      
    </div>

    <!-- Notice -->
    <div style="background: var(--light-blue); padding: 1rem; border-top: 1px solid var(--border-gray); text-align: center;">
      <p style="margin: 0; color: var(--text-muted); font-size: 0.875rem;">
        This is a shared post. 
        
          <a href="/login/" style="color: var(--primary-blue); text-decoration: none;">Sign in</a> to interact with posts.
        
      </p>
    </div>
  </div>
</div>

    </main>

    <!-- Share Modal -->
    <div id="shareModal" class="share-modal" style="display: none;">
        <div class="share-modal-content">
            <div class="share-modal-header">
                <h3>Share Post</h3>
                <button class="share-modal-close" onclick="closeShareModal()">&times;</button>
            </div>
            <div class="share-modal-body">
                <div class="share-url-section">
                    <label for="shareUrl">Shareable Link:</label>
                    <div class="share-url-input-group">
                        <input type="text" id="shareUrl" readonly>
                        <button id="copyBtn" onclick="copyToClipboard()">Copy</button>
                    </div>
                </div>
                <div class="share-social-section">
                    <p>Share on:</p>
                    <div class="share-social-icons">
                        <button class="share-social-btn" onclick="shareToSocial('Slack')" title="Share to Slack">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M5.042 15.165a2.528 2.528 0 0 1-2.52-2.523A2.528 2.528 0 0 1 5.042 10.12h2.52v2.522a2.528 2.528 0 0 1-2.52 2.523zm0-6.75H2.522A2.528 2.528 0 0 1 0 5.892a2.528 2.528 0 0 1 2.522-2.523h2.52a2.528 2.528 0 0 1 2.52 2.523v2.523H5.042zm6.75 0a2.528 2.528 0 0 1-2.523-2.523A2.528 2.528 0 0 1 11.792 0a2.528 2.528 0 0 1 2.523 2.522v2.52h-2.523zm0 6.75v-2.52h2.523a2.528 2.528 0 0 1 2.523 2.522 2.528 2.528 0 0 1-2.523 2.523h-2.523zm-6.75 0a2.528 2.528 0 0 1-2.52-2.523v-2.52h2.52a2.528 2.528 0 0 1 2.52 2.52v2.523a2.528 2.528 0 0 1-2.52 2.52z"/>
                            </svg>
                            Slack
                        </button>
                        <button class="share-social-btn" onclick="shareToSocial('Discord')" title="Share to Discord">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M20.317 4.37a19.791 19.791 0 0 0-4.885-1.515.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 0 0-5.487 0 12.64 12.64 0 0 0-.617-1.25.077.077 0 0 0-.079-.037A19.736 19.736 0 0 0 3.677 4.37a.07.07 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 0 0 .031.057 19.9 19.9 0 0 0 5.993 3.03.078.078 0 0 0 .084-.028c.462-.63.874-1.295 1.226-1.994a.076.076 0 0 0-.041-.106 13.107 13.107 0 0 1-1.872-.892.077.077 0 0 1-.008-.128 10.2 10.2 0 0 0 .372-.292.074.074 0 0 1 .077-.01c3.928 1.793 8.18 1.793 12.062 0a.074.074 0 0 1 .078.01c.12.098.246.198.373.292a.077.077 0 0 1-.006.127 12.299 12.299 0 0 1-1.873.892.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 0 0 .084.028 19.839 19.839 0 0 0 6.002-3.03.077.077 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 0 0-.031-.03zM8.02 15.33c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.946 2.418-2.157 2.418z"/>
                            </svg>
                            Discord
                        </button>
                        <button class="share-social-btn" onclick="shareToSocial('Gmail')" title="Share via Gmail">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-.904.732-1.636 1.636-1.636h3.819L12 8.73l6.545-4.909h3.819c.904 0 1.636.732 1.636 1.636z"/>
                            </svg>
                            Gmail
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <style>
        .share-modal {
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.5);
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .share-modal-content {
            background: var(--white);
            border-radius: 12px;
            width: 90%;
            max-width: 500px;
            box-shadow: var(--shadow-lg);
            animation: modalSlideIn 0.3s ease-out;
        }

        @keyframes modalSlideIn {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .share-modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1.5rem;
            border-bottom: 1px solid var(--border-gray);
        }

        .share-modal-header h3 {
            margin: 0;
            color: var(--text-dark);
            font-size: 1.25rem;
            font-weight: 600;
        }

        .share-modal-close {
            background: none;
            border: none;
            font-size: 1.5rem;
            cursor: pointer;
            color: var(--neutral-gray);
            padding: 0;
            width: 30px;
            height: 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 50%;
            transition: background-color 0.2s;
        }

        .share-modal-close:hover {
            background-color: var(--light-gray);
        }

        .share-modal-body {
            padding: 1.5rem;
        }

        .share-url-section {
            margin-bottom: 2rem;
        }

        .share-url-section label {
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 500;
            color: var(--text-dark);
        }

        .share-url-input-group {
            display: flex;
            gap: 0.5rem;
        }

        .share-url-input-group input {
            flex: 1;
            padding: 0.75rem;
            border: 1px solid var(--border-gray);
            border-radius: 6px;
            font-size: 0.875rem;
            background-color: var(--light-gray);
        }

        .share-url-input-group button {
            background: var(--primary-blue);
            color: var(--white);
            border: none;
            padding: 0.75rem 1rem;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 500;
            transition: background-color 0.2s;
        }

        .share-url-input-group button:hover {
            background: var(--primary-blue);
            opacity: 0.9;
        }

        .share-social-section p {
            margin: 0 0 1rem 0;
            font-weight: 500;
            color: var(--text-dark);
        }

        .share-social-icons {
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
        }

        .share-social-btn {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: var(--white);
            border: 1px solid var(--border-gray);
            padding: 0.75rem 1rem;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.875rem;
            font-weight: 500;
            color: var(--text-dark);
            transition: all 0.2s;
            min-width: 120px;
            justify-content: center;
        }

        .share-social-btn:hover {
            background: var(--light-gray);
            border-color: var(--primary-blue);
            color: var(--primary-blue);
        }

        .share-social-btn svg {
            width: 20px;
            height: 20px;
        }
    </style>

    <script>
        function openShareModal(postId, authorId) {
            const modal = document.getElementById('shareModal');
            const shareUrlInput = document.getElementById('shareUrl');
            const baseUrl = window.location.origin;
            const shareUrl = `${baseUrl}/entry/${authorId}/${postId}/`;
            
            shareUrlInput.value = shareUrl;
            modal.style.display = 'flex';
            
            modal.dataset.postId = postId;
            modal.dataset.authorId = authorId;
        }

        function closeShareModal() {
            document.getElementById('shareModal').style.display = 'none';
        }

        function copyToClipboard() {
            const shareUrlInput = document.getElementById('shareUrl');
            const copyBtn = document.getElementById('copyBtn');
            
            shareUrlInput.select();
            shareUrlInput.setSelectionRange(0, 99999);
            
            try {
                document.execCommand('copy');
                copyBtn.textContent = 'Copied!';
                copyBtn.style.background = 'var(--success-green)';
                
                setTimeout(() => {
                    copyBtn.textContent = 'Copy';
                    copyBtn.style.background = 'var(--primary-blue)';
                }, 2000);
            } catch (err) {
                navigator.clipboard.writeText(shareUrlInput.value).then(() => {
                    copyBtn.textContent = 'Copied!';
                    copyBtn.style.background = 'var(--success-green)';
                    
                    setTimeout(() => {
                        copyBtn.textContent = 'Copy';
                        copyBtn.style.background = 'var(--primary-blue)';
                    }, 2000);
                });
            }
        }

        function shareToSocial(platform) {
            const shareUrl = document.getElementById('shareUrl').value;
            //TODO: shareto platform
            if (platform === 'Gmail') {
                window.open('https://accounts.google.com/signin/v2/identifier?service=mail&continue=https%3A%2F%2Fmail.google.com%2Fmail%2F&flowName=GlifWebSignIn&flowEntry=ServiceLogin', '_blank');
            } else if (platform === 'Slack') {
                window.open('https://slack.com/signin', '_blank');
            } else if (platform === 'Discord') {
                window.open('https://discord.com/login', '_blank');
            } else {
                copyToClipboard();
                alert(`Link copied! You can now paste it in ${platform}.`);
            }
        }

        document.addEventListener('click', function(event) {
            const modal = document.getElementById('shareModal');
            if (event.target === modal) {
                closeShareModal();
            }
        });
    </script>

    
</body>
</html>%  
```

**Example 2: Access Unlisted Post**
**Response (200 OK):** Similar to Example 1

**Example 3: Try to Access Friends-Only Post**
```bash
curl -X GET "http://localhost:8000/entry/c3d4e5f6-a7b8-9012-3456-7890abcdef01/23456789-0abc-def1-2345-67890abcdef0/"
```
**Response (404 Not Found):**
```html
<!DOCTYPE html>
<html>
<head>
    <title>404 - Page Not Found</title>
</head>
<body>
    <h1>404 - Page Not Found</h1>
    <p>The requested page could not be found.</p>
</body>
</html>
```

**Example 4: Invalid UUID Format**
```bash
curl -X GET "http://localhost:8000/entry/00000000-0000-0000-0000-000000000000/00000000-0000-0000-0000-000000000000/"
```
**Response (404 Not Found):** <!DOCTYPE html>
<html lang="en">
<head>
  <meta http-equiv="content-type" content="text/html; charset=utf-8">
  <title>Page not found at /entry/00000000-0000-0000-0000-000000000000/00000000-0000-0000-0000-000000000000/</title>
  <meta name="robots" content="NONE,NOARCHIVE">
  <style>
    html * { padding:0; margin:0; }
    body * { padding:10px 20px; }
    body * * { padding:0; }
    body { font-family: sans-serif; background:#eee; color:#000; }
    body > :where(header, main, footer) { border-bottom:1px solid #ddd; }
    h1 { font-weight:normal; margin-bottom:.4em; }
    h1 small { font-size:60%; color:#666; font-weight:normal; }
    table { border:none; border-collapse: collapse; width:100%; }
    td, th { vertical-align:top; padding:2px 3px; }
    th { width:12em; text-align:right; color:#666; padding-right:.5em; }
    #info { background:#f6f6f6; }
    #info ol { margin: 0.5em 4em; }
    #info ol li { font-family: monospace; }
    #summary { background: #ffc; }
    #explanation { background:#eee; border-bottom: 0px none; }
    pre.exception_value { font-family: sans-serif; color: #575757; font-size: 1.5em; margin: 10px 0 10px 0; }
  </style>
</head>
<body>
  <header id="summary">
    <h1>Page not found <small>(404)</small></h1>
    <pre class="exception_value">No Author matches the given query.</pre>
    <table class="meta">
      <tr>
        <th scope="row">Request Method:</th>
        <td>GET</td>
      </tr>
      <tr>
        <th scope="row">Request URL:</th>
        <td>http://localhost:8000/entry/00000000-0000-0000-0000-000000000000/00000000-0000-0000-0000-000000000000/</td>
      </tr>
      
      <tr>
        <th scope="row">Raised by:</th>
        <td>SocialDistribution.views.share_view</td>
      </tr>
      
    </table>
  </header>

  <main id="info">
    
      <p>
      Using the URLconf defined in <code>projectSnow.urls</code>,
      Django tried these URL patterns, in this order:
      </p>
      <ol>
        
          <li>
            
              <code>
                admin/
                
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                
                [name='home']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                login/
                [name='login']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                signup/
                [name='signup']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                logout/
                [name='logout']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                stream/
                [name='stream']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                authors/list/
                [name='authors-list']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                authors/&lt;uuid:author_id&gt;/profile/
                [name='profile']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                profile/edit/
                [name='profile-edit']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                entries/create/
                [name='entry-create']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                authors/&lt;uuid:author_id&gt;/posts/&lt;uuid:post_id&gt;/
                [name='entry-detail']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                authors/&lt;uuid:author_id&gt;/posts/&lt;uuid:post_id&gt;/edit/
                [name='entry-edit']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                authors/&lt;uuid:author_id&gt;/posts/&lt;uuid:post_id&gt;/comment/
                [name='add-comment']
              </code>
            
          </li>
        
          <li>
            
              <code>
                
                
              </code>
            
              <code>
                entry/&lt;uuid:author_id&gt;/&lt;uuid:post_id&gt;/
                [name='share']
              </code>
            
          </li>
        
      </ol>
      <p>
        
          The current path, <code>entry/00000000-0000-0000-0000-000000000000/00000000-0000-0000-0000-000000000000/</code>,
        
        matched the last one.
      </p>
    
  </main>

  <footer id="explanation">
    <p>
      You’re seeing this error because you have <code>DEBUG = True</code> in
      your Django settings file. Change that to <code>False</code>, and Django
      will display a standard 404 page.
    </p>
  </footer>
</body>
</html>

**Example 4: other platform**

**Sharing to Gmail:**
```javascript
// User clicks Gmail button in share modal
shareToSocial('Gmail');
// Opens: https://accounts.google.com/signin/v2/identifier?service=mail&continue=https%3A%2F%2Fmail.google.com%2Fmail%2F&flowName=GlifWebSignIn&flowEntry=ServiceLogin
```

**Sharing to Slack:**
```javascript
// User clicks Slack button in share modal
shareToSocial('Slack');
// Opens: https://slack.com/signin
```

**Sharing to Discord:**
```javascript
// User clicks Discord button in share modal
shareToSocial('Discord');
// Opens: https://discord.com/login
```

**Example 5: Different Post Types**

**Public Post (always accessible):**
```bash
curl -X GET "http://localhost:8000/entry/author-id/public-post-id/"
# Returns: 200 OK with full post content
```

**Unlisted Post (accessible via direct link):**
```bash
curl -X GET "http://localhost:8000/entry/author-id/unlisted-post-id/"
# Returns: 200 OK with full post content
```

**Friends-Only Post (blocked from sharing):**
```bash
curl -X GET "http://localhost:8000/entry/author-id/friends-post-id/"
# Returns: 404 Not Found
```

**Example 6: Error Handling Scenarios**

**Non-existent Author:**
```bash
curl -X GET "http://localhost:8000/entry/99999999-9999-9999-9999-999999999999/valid-post-id/"
# Returns: 404 Not Found
```

**Non-existent Post:**
```bash
curl -X GET "http://localhost:8000/entry/valid-author-id/99999999-9999-9999-9999-999999999999/"
# Returns: 404 Not Found
```

### 5. API Paginated or Not?

**No, this API no need to be paginated.**



