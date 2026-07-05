from __future__ import annotations

import uuid

from core.models import AuditLog, Document, DocumentVersion
from core.tests.base import DocumentFlowTestCase


class DocumentParentValidationTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.outsider = self.make_user(username="outsider", email="o@example.com")
        self.ws = self.make_workspace(self.owner)

    def test_create_under_missing_workspace_404(self) -> None:
        url = f"/api/workspaces/{uuid.uuid4()}/documents/"
        resp = self.client_for(self.owner).post(url, {"title": "X"}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_create_in_foreign_workspace_403(self) -> None:
        resp = self.client_for(self.outsider).post(
            self.documents_url(self.ws), {"title": "X"}, format="json"
        )
        self.assertEqual(resp.status_code, 403)


class DocumentCreateTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)

    def test_create_makes_initial_version_and_audit(self) -> None:
        resp = self.client_for(self.owner).post(
            self.documents_url(self.ws), {"title": "Spec"}, format="json"
        )
        self.assertEqual(resp.status_code, 201)
        doc_id = resp.json()["id"]

        # initial version created inside the same atomic block
        versions = DocumentVersion.objects.filter(document_id=doc_id)
        self.assertEqual(versions.count(), 1)
        self.assertEqual(versions[0].version_number, 1)

        # audit 'created' written by the Document post_save signal
        self.assertTrue(
            AuditLog.objects.filter(
                model_name="Document",
                action=AuditLog.Action.CREATED,
                object_id=doc_id,
            ).exists()
        )

    def test_is_deleted_ignored_on_create_and_appears_in_list(self) -> None:
        # A client cannot create an already-soft-deleted document.
        resp = self.client_for(self.owner).post(
            self.documents_url(self.ws),
            {"title": "Spec", "is_deleted": True, "is_active": False},
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertFalse(resp.json()["is_deleted"])
        listing = self.client_for(self.owner).get(self.documents_url(self.ws))
        self.assertEqual(len(listing.json()), 1)

    def test_update_writes_updated_audit_and_new_version(self) -> None:
        doc_id = self.make_document(self.owner, self.ws, title="Draft")  # version 1
        resp = self.client_for(self.owner).patch(
            f"{self.documents_url(self.ws)}{doc_id}/",
            {"title": "Final"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        # every update snapshots a new version...
        self.assertEqual(
            DocumentVersion.objects.filter(document_id=doc_id).count(), 2
        )
        # ...and the post_save signal records the update audit in the same block
        self.assertTrue(
            AuditLog.objects.filter(
                model_name="Document",
                action=AuditLog.Action.UPDATED,
                object_id=doc_id,
            ).exists()
        )

    def test_content_is_snapshotted_per_version(self) -> None:
        resp = self.client_for(self.owner).post(
            self.documents_url(self.ws),
            {"title": "Doc", "content": "v1 text"},
            format="json",
        )
        doc_id = resp.json()["id"]
        self.assertEqual(
            DocumentVersion.objects.get(document_id=doc_id, version_number=1).content,
            "v1 text",
        )
        self.client_for(self.owner).patch(
            f"{self.documents_url(self.ws)}{doc_id}/",
            {"content": "v2 text"},
            format="json",
        )
        versions = DocumentVersion.objects.filter(document_id=doc_id).order_by(
            "version_number"
        )
        self.assertEqual(versions.count(), 2)
        self.assertEqual(versions[1].version_number, 2)
        self.assertEqual(versions[1].content, "v2 text")

    def test_soft_delete(self) -> None:
        doc_id = self.make_document(self.owner, self.ws)
        resp = self.client_for(self.owner).delete(
            f"{self.documents_url(self.ws)}{doc_id}/"
        )
        self.assertEqual(resp.status_code, 204)
        self.assertTrue(Document.objects.get(id=doc_id).is_deleted)
        listing = self.client_for(self.owner).get(self.documents_url(self.ws))
        self.assertEqual(len(listing.json()), 0)


class DocumentFilterTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)
        self.make_document(self.owner, self.ws, title="Roadmap Spec")
        self.make_document(self.owner, self.ws, title="Meeting Notes")

    def test_title_icontains(self) -> None:
        resp = self.client_for(self.owner).get(
            self.documents_url(self.ws), {"title": "spec"}
        )
        self.assertEqual(len(resp.json()), 1)

    def test_status_in(self) -> None:
        resp = self.client_for(self.owner).get(
            self.documents_url(self.ws), {"status": "DRAFT"}
        )
        self.assertEqual(len(resp.json()), 2)
        resp = self.client_for(self.owner).get(
            self.documents_url(self.ws), {"status": "ARCHIVED"}
        )
        self.assertEqual(len(resp.json()), 0)

    def test_q_or_search_matches_title_or_username(self) -> None:
        # matches by title
        by_title = self.client_for(self.owner).get(
            self.documents_url(self.ws), {"search": "roadmap"}
        )
        self.assertEqual(len(by_title.json()), 1)
        # matches every doc by the creator's username
        by_user = self.client_for(self.owner).get(
            self.documents_url(self.ws), {"search": "owner"}
        )
        self.assertEqual(len(by_user.json()), 2)


class DocumentActionTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws, title="Spec")

    def test_summary_counts(self) -> None:
        resp = self.client_for(self.owner).get(
            f"{self.documents_url(self.ws)}{self.doc}/summary/"
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["version_count"], 1)
        self.assertEqual(body["comment_count"], 0)
        self.assertEqual(body["tag_count"], 0)

    def test_versions_action(self) -> None:
        resp = self.client_for(self.owner).get(
            f"{self.documents_url(self.ws)}{self.doc}/versions/"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 1)
