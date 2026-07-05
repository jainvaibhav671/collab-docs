from __future__ import annotations

from accounts.models import Workspace, WorkspaceMember
from accounts.tests.base import BaseAPITestCase
from core.models import AuditLog

WORKSPACES_URL = "/api/workspaces/"


class WorkspaceCreateTests(BaseAPITestCase):
    def setUp(self) -> None:
        self.user = self.make_user(username="owner")
        self.auth_as(self.user)

    def test_create_sets_owner_member_and_audit(self) -> None:
        resp = self.client.post(WORKSPACES_URL, {"name": "Acme"}, format="json")
        self.assertEqual(resp.status_code, 201)
        ws_id = resp.json()["id"]

        ws = Workspace.objects.get(id=ws_id)
        self.assertEqual(ws.owner, self.user)

        # owner is added as an ADMIN member inside the same atomic block
        member = WorkspaceMember.objects.get(workspace=ws, user=self.user)
        self.assertEqual(member.role, WorkspaceMember.Role.ADMIN)

        # audit row written in the same transaction
        self.assertTrue(
            AuditLog.objects.filter(
                model_name="Workspace",
                action=AuditLog.Action.CREATED,
                object_id=ws.id,
                actor=self.user,
            ).exists()
        )

    def test_can_own_multiple_workspaces(self) -> None:
        r1 = self.client.post(WORKSPACES_URL, {"name": "First"}, format="json")
        r2 = self.client.post(WORKSPACES_URL, {"name": "Second"}, format="json")
        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r2.status_code, 201)
        self.assertEqual(Workspace.objects.filter(owner=self.user).count(), 2)

    def test_duplicate_active_name_rolls_back_409(self) -> None:
        # Same-name active workspace violates the (owner, name) constraint inside
        # the atomic block, so the whole transaction must roll back.
        self.client.post(WORKSPACES_URL, {"name": "Acme"}, format="json")
        before = (
            Workspace.objects.count(),
            WorkspaceMember.objects.count(),
            AuditLog.objects.count(),
        )
        resp = self.client.post(WORKSPACES_URL, {"name": "Acme"}, format="json")
        self.assertEqual(resp.status_code, 409)
        after = (
            Workspace.objects.count(),
            WorkspaceMember.objects.count(),
            AuditLog.objects.count(),
        )
        self.assertEqual(before, after)  # nothing partially written

    def test_reuse_name_after_soft_delete(self) -> None:
        first = self.client.post(WORKSPACES_URL, {"name": "Acme"}, format="json")
        self.client.delete(f"{WORKSPACES_URL}{first.json()['id']}/")
        again = self.client.post(WORKSPACES_URL, {"name": "Acme"}, format="json")
        self.assertEqual(again.status_code, 201)  # soft-deleted name is free again

    def test_create_requires_auth(self) -> None:
        self.client.credentials()  # drop the token
        resp = self.client.post(WORKSPACES_URL, {"name": "NoAuth"}, format="json")
        self.assertEqual(resp.status_code, 401)


class WorkspaceListFilterTests(BaseAPITestCase):
    def setUp(self) -> None:
        self.user = self.make_user(username="owner")
        self.auth_as(self.user)
        self.client.post(WORKSPACES_URL, {"name": "Alpha Team"}, format="json")

    def test_filter_by_name_icontains(self) -> None:
        hit = self.client.get(WORKSPACES_URL, {"name": "alpha"})
        self.assertEqual(len(hit.json()), 1)
        miss = self.client.get(WORKSPACES_URL, {"name": "zzz"})
        self.assertEqual(len(miss.json()), 0)

    def test_filter_by_is_active(self) -> None:
        active = self.client.get(WORKSPACES_URL, {"is_active": "true"})
        self.assertEqual(len(active.json()), 1)
        inactive = self.client.get(WORKSPACES_URL, {"is_active": "false"})
        self.assertEqual(len(inactive.json()), 0)


class WorkspacePermissionTests(BaseAPITestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.member = self.make_user(username="member", email="m@example.com")
        self.outsider = self.make_user(username="outsider", email="o@example.com")
        resp = self.client_for(self.owner).post(
            WORKSPACES_URL, {"name": "Acme"}, format="json"
        )
        self.ws_id = resp.json()["id"]
        # add `member` as a (non-admin) workspace member
        self.client_for(self.owner).post(
            f"{WORKSPACES_URL}{self.ws_id}/members/",
            {"user": self.member.id, "role": WorkspaceMember.Role.VIEWER},
            format="json",
        )

    def test_owner_can_update(self) -> None:
        resp = self.client_for(self.owner).patch(
            f"{WORKSPACES_URL}{self.ws_id}/", {"name": "Renamed"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)

    def test_member_can_see_but_not_update(self) -> None:
        # a member sees the workspace in their list but cannot mutate it
        listing = self.client_for(self.member).get(WORKSPACES_URL)
        self.assertEqual(len(listing.json()), 1)
        resp = self.client_for(self.member).patch(
            f"{WORKSPACES_URL}{self.ws_id}/", {"name": "Hijack"}, format="json"
        )
        self.assertEqual(resp.status_code, 403)

    def test_outsider_cannot_see_or_reach(self) -> None:
        # a non-member sees nothing and the workspace is out of scope -> 404
        listing = self.client_for(self.outsider).get(WORKSPACES_URL)
        self.assertEqual(len(listing.json()), 0)
        resp = self.client_for(self.outsider).get(f"{WORKSPACES_URL}{self.ws_id}/")
        self.assertEqual(resp.status_code, 404)

    def test_soft_delete_removes_from_list(self) -> None:
        resp = self.client_for(self.owner).delete(f"{WORKSPACES_URL}{self.ws_id}/")
        self.assertEqual(resp.status_code, 204)
        self.assertFalse(
            Workspace.objects.filter(id=self.ws_id, is_deleted=False).exists()
        )
        listing = self.client_for(self.owner).get(WORKSPACES_URL)
        self.assertEqual(len(listing.json()), 0)


class WorkspaceStatsTests(BaseAPITestCase):
    def test_stats_returns_counts(self) -> None:
        owner = self.make_user(username="owner")
        resp = self.client_for(owner).post(
            WORKSPACES_URL, {"name": "Acme"}, format="json"
        )
        ws_id = resp.json()["id"]
        stats = self.client_for(owner).get(f"{WORKSPACES_URL}{ws_id}/stats/")
        self.assertEqual(stats.status_code, 200)
        body = stats.json()
        self.assertEqual(body["document_count"], 0)
        self.assertEqual(body["member_count"], 1)
        self.assertEqual(body["members_by_role"], {"ADMIN": 1})
