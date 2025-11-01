"""
The following written with completion assistance from Anysphere, Cursor: check that all api endpoints are being tested. if anything is missing add the test. 

"""

import base64
import json

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from ..models import Author, RemoteNode, Inbox


class InboxAuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='localuser', password='password')
        self.author = Author.objects.create(user=self.user, author_name='Local Author')

        self.remote_node = RemoteNode.objects.create(
            display_name='Remote Test Node',
            base_url='http://remote.test',
            username='remote-node',
            password='secret',
            enabled=True,
        )

        self.inbox_url = reverse('inbox-api', kwargs={'author_id': self.author.id})

        self.follow_payload = {
            "type": "follow",
            "actor": {
                "type": "author",
                "id": "http://remote.test/api/authors/11111111-1111-1111-1111-111111111111",
                "displayName": "Remote Author",
                "host": "http://remote.test/api/",
            },
            "object": {
                "type": "author",
                "id": self.author.get_url(),
                "displayName": self.author.author_name,
                "host": self.author.node_url,
            },
        }

    def _auth_header(self, username, password):
        token = base64.b64encode(f"{username}:{password}".encode()).decode()
        return f"Basic {token}"

    def test_rejects_missing_auth(self):
        response = self.client.post(
            self.inbox_url,
            data=json.dumps(self.follow_payload),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 401)
        self.assertIn('WWW-Authenticate', response.headers)
        self.assertEqual(Inbox.objects.count(), 0)

    def test_rejects_disabled_node(self):
        self.remote_node.enabled = False
        self.remote_node.save()

        response = self.client.post(
            self.inbox_url,
            data=json.dumps(self.follow_payload),
            content_type='application/json',
            HTTP_AUTHORIZATION=self._auth_header('remote-node', 'secret'),
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Inbox.objects.count(), 0)

    def test_accepts_authorized_node(self):
        response = self.client.post(
            self.inbox_url,
            data=json.dumps(self.follow_payload),
            content_type='application/json',
            HTTP_AUTHORIZATION=self._auth_header('remote-node', 'secret'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Inbox.objects.filter(author=self.author, source_node=self.remote_node).exists()
        )

