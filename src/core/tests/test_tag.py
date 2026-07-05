from __future__ import annotations

import uuid

from django.db.models import Count

from core.models import Tag
from core.tests.base import DocumentFlowTestCase

TAGS_URL = "/api/tags/"


class TagCrudTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.user = self.make_user(username="user")
        self.auth_as(self.user)

    def test_create_tag(self) -> None:
        resp = self.client.post(TAGS_URL, {"name": "urgent"}, format="json")
        self.assertEqual(resp.status_code, 201)

    def test_duplicate_name_400(self) -> None:
        self.client.post(TAGS_URL, {"name": "urgent"}, format="json")
        dup = self.client.post(TAGS_URL, {"name": "urgent"}, format="json")
        self.assertEqual(dup.status_code, 400)

    def test_name_icontains_filter(self) -> None:
        self.client.post(TAGS_URL, {"name": "release-2024"}, format="json")
        hit = self.client.get(TAGS_URL, {"name": "release"})
        self.assertEqual(len(hit.json()), 1)
        miss = self.client.get(TAGS_URL, {"name": "zzz"})
        self.assertEqual(len(miss.json()), 0)


class TagAssignmentTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws)
        self.doc_tags_url = f"{self.documents_url(self.ws)}{self.doc}/tags/"

    def test_assign_by_id_and_name(self) -> None:
        tag = self.client_for(self.owner).post(
            TAGS_URL, {"name": "urgent"}, format="json"
        ).json()
        resp = self.client_for(self.owner).post(
            self.doc_tags_url,
            {"tag_ids": [tag["id"]], "names": ["review"]},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        names = {t["name"] for t in resp.json()}
        self.assertEqual(names, {"urgent", "review"})

        # the annotation used by TagViewSet reflects the new link
        annotated = Tag.objects.annotate(document_count=Count("documents")).get(
            name="urgent"
        )
        self.assertEqual(annotated.document_count, 1)

    def test_assign_empty_400(self) -> None:
        resp = self.client_for(self.owner).post(
            self.doc_tags_url, {}, format="json"
        )
        self.assertEqual(resp.status_code, 400)

    def test_assign_unknown_id_404(self) -> None:
        resp = self.client_for(self.owner).post(
            self.doc_tags_url, {"tag_ids": [str(uuid.uuid4())]}, format="json"
        )
        self.assertEqual(resp.status_code, 404)

    def test_get_tags_list(self) -> None:
        resp = self.client_for(self.owner).get(self.doc_tags_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), [])
