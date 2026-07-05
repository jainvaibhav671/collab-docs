from __future__ import annotations

from core.models import Comment
from core.tests.base import DocumentFlowTestCase


class CommentTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws)
        self.comments_url = f"{self.documents_url(self.ws)}{self.doc}/comments/"

    def test_create_sets_author_and_document(self) -> None:
        resp = self.client_for(self.owner).post(
            self.comments_url, {"content": "Nice work"}, format="json"
        )
        self.assertEqual(resp.status_code, 201)
        body = resp.json()
        self.assertEqual(body["author"], self.owner.id)
        self.assertEqual(str(body["document"]), str(self.doc))

    def test_threaded_replies(self) -> None:
        parent = self.client_for(self.owner).post(
            self.comments_url, {"content": "parent"}, format="json"
        ).json()
        self.client_for(self.owner).post(
            self.comments_url,
            {"content": "child", "parent": parent["id"]},
            format="json",
        )
        top = self.client_for(self.owner).get(
            self.comments_url, {"top_level": "true"}
        )
        self.assertEqual(len(top.json()), 1)
        self.assertEqual(len(top.json()[0]["replies"]), 1)

    def test_create_under_missing_document_404(self) -> None:
        import uuid

        url = f"{self.documents_url(self.ws)}{uuid.uuid4()}/comments/"
        resp = self.client_for(self.owner).post(url, {"content": "x"}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_empty_content_400(self) -> None:
        resp = self.client_for(self.owner).post(
            self.comments_url, {"content": "   "}, format="json"
        )
        self.assertEqual(resp.status_code, 400)

    def test_list_only_active(self) -> None:
        created = self.client_for(self.owner).post(
            self.comments_url, {"content": "resolve me"}, format="json"
        ).json()
        Comment.objects.filter(id=created["id"]).update(
            status=Comment.Status.RESOLVED
        )
        listing = self.client_for(self.owner).get(self.comments_url)
        self.assertEqual(len(listing.json()), 0)
