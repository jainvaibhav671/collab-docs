from __future__ import annotations

from accounts.tests.base import BaseAPITestCase

WORKSPACES_URL = "/api/workspaces/"


class DocumentFlowTestCase(BaseAPITestCase):
    """Adds workspace/document setup helpers on top of the auth helpers."""

    def make_workspace(self, owner, name: str = "Workspace") -> str:
        """Create a workspace via the API (owner becomes ADMIN member). Returns its id."""
        resp = self.client_for(owner).post(
            WORKSPACES_URL, {"name": name}, format="json"
        )
        assert resp.status_code == 201, resp.content
        return resp.json()["id"]

    def documents_url(self, workspace_id: str) -> str:
        return f"{WORKSPACES_URL}{workspace_id}/documents/"

    def make_document(self, owner, workspace_id: str, title: str = "Doc") -> str:
        """Create a document via the API (also creates its initial version). Returns id."""
        resp = self.client_for(owner).post(
            self.documents_url(workspace_id), {"title": title}, format="json"
        )
        assert resp.status_code == 201, resp.content
        return resp.json()["id"]
