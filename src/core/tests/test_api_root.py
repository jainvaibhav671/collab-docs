from __future__ import annotations

from accounts.tests.base import BaseAPITestCase


class ApiRootTests(BaseAPITestCase):
    def test_root_lists_all_routes_including_nested(self) -> None:
        self.auth_as(self.make_user(username="user"))
        resp = self.client.get("/api/")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        # top-level resources from both apps' routers
        for key in ("workspaces", "invitations", "tags", "audit-logs"):
            self.assertIn(key, body)
        # nested resources that never surface in a router's own root
        for key in ("documents", "document-comments", "document-versions", "document-members"):
            self.assertIn(key, body)
        self.assertIn("workspace_pk", body["documents"])
        self.assertIn("document_pk", body["document-comments"])
