from __future__ import annotations

import uuid

from core.models import DocumentVersion
from core.tests.base import DocumentFlowTestCase


class DocumentVersionTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws)  # creates version 1
        self.versions_url = (
            f"{self.documents_url(self.ws)}{self.doc}/versions/"
        )

    def test_create_increments_version_and_sets_metadata(self) -> None:
        resp = self.client_for(self.owner).post(self.versions_url, {}, format="json")
        self.assertEqual(resp.status_code, 201)

        versions = DocumentVersion.objects.filter(document_id=self.doc)
        self.assertEqual(versions.count(), 2)
        latest = versions.order_by("-version_number")[0]
        self.assertEqual(latest.version_number, 2)
        self.assertEqual(latest.saved_by, self.owner)
        # s3_path auto-built from document id + version number
        self.assertEqual(latest.s3_path, f"/workspace/{self.doc}/2.txt")

    def test_missing_parent_document_404(self) -> None:
        bad = uuid.uuid4()
        url = f"{self.documents_url(self.ws)}{bad}/versions/"
        resp = self.client_for(self.owner).post(url, {}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_list_ordered_by_version_desc(self) -> None:
        self.client_for(self.owner).post(self.versions_url, {}, format="json")
        resp = self.client_for(self.owner).get(self.versions_url)
        self.assertEqual(resp.status_code, 200)
        numbers = [v["version_number"] for v in resp.json()]
        self.assertEqual(numbers, sorted(numbers, reverse=True))
