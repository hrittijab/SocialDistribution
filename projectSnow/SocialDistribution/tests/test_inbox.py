"""
The following written with completion assistance from Anysphere, Cursor: check that all api endpoints are being tested. if anything is missing add the test. 

"""

import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8000"

def send_comment_to_inbox(author_id, comment_data):
    """Send a comment to an author's inbox"""
    url = f"{BASE_URL}/api/authors/{author_id}/inbox/"
    
    response = requests.post(url, json=comment_data)
    print(f"\n{'='*50}")
    print(f"Sending COMMENT to {author_id}")
    print(f"{'='*50}")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.json()

def send_like_to_inbox(author_id, like_data):
    """Send a like to an author's inbox"""
    url = f"{BASE_URL}/api/authors/{author_id}/inbox/"
    
    response = requests.post(url, json=like_data)
    print(f"\n{'='*50}")
    print(f"Sending LIKE to {author_id}")
    print(f"{'='*50}")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.json()

def view_inbox(author_id):
    """View inbox contents for an author"""
    url = f"{BASE_URL}/api/authors/{author_id}/inbox/view/"
    
    response = requests.get(url)
    print(f"\n{'='*50}")
    print(f"Viewing INBOX for {author_id}")
    print(f"{'='*50}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Items: {data.get('total_items', 0)}")
        print(f"Items: {json.dumps(data.get('items', []), indent=2)}")
    else:
        print(f"Response: {response.text}")
    
    return response.json() if response.status_code == 200 else None

def main():
    # Replace with your actual author ID
    AUTHOR_ID = input("Enter an author ID to test with: ").strip()
    
    if not AUTHOR_ID:
        print("Error: Author ID is required")
        sys.exit(1)
    
    print("\n" + "="*70)
    print("INBOX API TEST SCRIPT")
    print("="*70)
    
    # Test 1: Send a comment
    comment_data = {
        "type": "comment",
        "author": {
            "type": "author",
            "id": "http://localhost:8000/api/authors/test-author-id",
            "web": "http://localhost:8000/authors/test",
            "displayName": "Test Commenter",
            "github": "http://github.com/testuser",
            "profileImage": "https://i.imgur.com/k7XVwpB.jpeg"
        },
        "comment": "This is a test comment sent via inbox",
        "contentType": "text/plain",
        "published": "2025-10-28T12:00:00Z",
        "id": "http://localhost:8000/api/authors/test/commented/130",
        "entry": "http://localhost:8000/api/authors/test/entries/249"
    }
    
    send_comment_to_inbox(AUTHOR_ID, comment_data)
    
    # Test 2: Send a like
    like_data = {
        "type": "like",
        "author": {
            "type": "author",
            "id": "http://localhost:8000/api/authors/test-author-id",
            "web": "http://localhost:8000/authors/test",
            "displayName": "Test Liker",
            "github": "http://github.com/testuser",
            "profileImage": "https://i.imgur.com/k7XVwpB.jpeg"
        },
        "published": "2025-10-28T12:00:00Z",
        "id": "http://localhost:8000/api/authors/test/liked/166",
        "object": "http://localhost:8000/api/authors/test/entries/249"
    }
    
    send_like_to_inbox(AUTHOR_ID, like_data)
    
    # Test 3: View inbox contents
    print("\n" + "="*70)
    print("VIEWING INBOX CONTENTS")
    print("="*70)
    print("\nNote: You need to be logged in to view inbox")
    print("The inbox endpoint requires authentication")
    
    view_inbox(AUTHOR_ID)
    
    print("\n" + "="*70)
    print("Test Complete!")
    print("="*70)

if __name__ == "__main__":
    main()

