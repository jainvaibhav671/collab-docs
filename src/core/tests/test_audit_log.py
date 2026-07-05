from __future__ import annotations

from core.tests.base import DocumentFlowTestCase

AUDIT_URL = "/api/audit-logs/"


class AuditLogTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)  # -> Workspace 'created' audit
        self.doc = self.make_document(self.owner, self.ws)  # -> Document 'created' audit
        self.client = self.client_for(self.owner)

    def test_read_only_no_create(self) -> None:
        resp = self.client.post(
            AUDIT_URL,
            {"action": "created", "model_name": "X", "object_id": self.ws},
            format="json",
        )
        self.assertEqual(resp.status_code, 405)

    def test_list_contains_flow_entries(self) -> None:
        resp = self.client.get(AUDIT_URL)
        self.assertEqual(resp.status_code, 200)
        models = {row["model_name"] for row in resp.json()}
        self.assertIn("Workspace", models)
        self.assertIn("Document", models)

    def test_filter_by_model_name(self) -> None:
        resp = self.client.get(AUDIT_URL, {"model_name": "workspace"})
        self.assertTrue(resp.json())
        self.assertTrue(all(r["model_name"] == "Workspace" for r in resp.json()))

    def test_filter_by_object_id(self) -> None:
        resp = self.client.get(AUDIT_URL, {"object_id": self.doc})
        self.assertTrue(resp.json())
        self.assertTrue(all(str(r["object_id"]) == str(self.doc) for r in resp.json()))

    def test_filter_by_action(self) -> None:
        resp = self.client.get(AUDIT_URL, {"action": "created"})
        self.assertTrue(all(r["action"] == "created" for r in resp.json()))
