from __future__ import annotations

from accounts.models import UserInvitation
from accounts.tests.base import BaseAPITestCase

INVITATIONS_URL = "/api/invitations/"


class InvitationTests(BaseAPITestCase):
    def setUp(self) -> None:
        self.inviter = self.make_user(username="inviter")
        self.auth_as(self.inviter)

    def test_create_with_email(self) -> None:
        resp = self.client.post(
            INVITATIONS_URL, {"email": "new@example.com"}, format="json"
        )
        self.assertEqual(resp.status_code, 201)
        body = resp.json()
        self.assertEqual(body["status"], UserInvitation.Status.PENDING)
        self.assertTrue(body["invite_code"])
        self.assertEqual(body["invited_by"], self.inviter.id)

    def test_create_with_user(self) -> None:
        target = self.make_user(username="target", email="t@example.com")
        resp = self.client.post(
            INVITATIONS_URL, {"user": target.id}, format="json"
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.json()["user"], target.id)

    def test_create_without_target_400(self) -> None:
        resp = self.client.post(INVITATIONS_URL, {}, format="json")
        self.assertEqual(resp.status_code, 400)

    def test_list_and_retrieve(self) -> None:
        created = self.client.post(
            INVITATIONS_URL, {"email": "x@example.com"}, format="json"
        )
        inv_id = created.json()["id"]
        listing = self.client.get(INVITATIONS_URL)
        self.assertEqual(listing.status_code, 200)
        self.assertGreaterEqual(len(listing.json()), 1)
        detail = self.client.get(f"{INVITATIONS_URL}{inv_id}/")
        self.assertEqual(detail.status_code, 200)
