from __future__ import annotations

from accounts.models import WorkspaceMember
from accounts.tests.base import BaseAPITestCase

WORKSPACES_URL = "/api/workspaces/"


class WorkspaceMemberTests(BaseAPITestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.alice = self.make_user(username="alice", email="a@example.com")
        self.bob = self.make_user(username="bob", email="b@example.com")
        ws = self.client_for(self.owner).post(
            WORKSPACES_URL, {"name": "Acme"}, format="json"
        )
        self.ws_id = ws.json()["id"]
        self.members_url = f"{WORKSPACES_URL}{self.ws_id}/members/"

    def _add(self, actor, user, role=WorkspaceMember.Role.EDITOR):
        return self.client_for(actor).post(
            self.members_url, {"user": user.id, "role": role}, format="json"
        )

    def test_owner_can_add_member(self) -> None:
        resp = self._add(self.owner, self.alice)
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(
            WorkspaceMember.objects.filter(
                workspace_id=self.ws_id, user=self.alice
            ).exists()
        )

    def test_duplicate_member_409(self) -> None:
        self._add(self.owner, self.alice)
        dup = self._add(self.owner, self.alice)
        self.assertEqual(dup.status_code, 409)

    def test_update_to_duplicate_user_409(self) -> None:
        self._add(self.owner, self.alice)
        self._add(self.owner, self.bob)
        bob_member = WorkspaceMember.objects.get(workspace_id=self.ws_id, user=self.bob)
        resp = self.client_for(self.owner).patch(
            f"{self.members_url}{bob_member.id}/",
            {"user": self.alice.id},
            format="json",
        )
        self.assertEqual(resp.status_code, 409)

    def test_list_and_role_filter(self) -> None:
        self._add(self.owner, self.alice, role=WorkspaceMember.Role.EDITOR)
        # owner itself is an ADMIN member; filter should separate the roles
        editors = self.client_for(self.owner).get(
            self.members_url, {"role": "EDITOR"}
        )
        self.assertEqual(len(editors.json()), 1)
        admins = self.client_for(self.owner).get(self.members_url, {"role": "ADMIN"})
        self.assertEqual(len(admins.json()), 1)

    def test_non_admin_member_cannot_delete_member(self) -> None:
        self._add(self.owner, self.alice, role=WorkspaceMember.Role.VIEWER)
        self._add(self.owner, self.bob, role=WorkspaceMember.Role.VIEWER)
        bob_member = WorkspaceMember.objects.get(workspace_id=self.ws_id, user=self.bob)
        # alice (a plain VIEWER) may not manage members
        resp = self.client_for(self.alice).delete(
            f"{self.members_url}{bob_member.id}/"
        )
        self.assertEqual(resp.status_code, 403)

    def test_owner_can_delete_member(self) -> None:
        self._add(self.owner, self.alice)
        member = WorkspaceMember.objects.get(workspace_id=self.ws_id, user=self.alice)
        resp = self.client_for(self.owner).delete(f"{self.members_url}{member.id}/")
        self.assertEqual(resp.status_code, 204)
