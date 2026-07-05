from __future__ import annotations

from accounts.models import WorkspaceMember
from core.models import DocumentMember
from core.tests.base import DocumentFlowTestCase, WORKSPACES_URL


class DocumentDetailPermissionTests(DocumentFlowTestCase):
    """DocumentViewSet uses IsWorkspaceMember: owner or workspace member only."""

    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.member = self.make_user(username="member", email="m@example.com")
        self.outsider = self.make_user(username="outsider", email="o@example.com")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws)
        self.detail_url = f"{self.documents_url(self.ws)}{self.doc}/"
        # make `member` an actual workspace member
        self.client_for(self.owner).post(
            f"{WORKSPACES_URL}{self.ws}/members/",
            {"user": self.member.id, "role": WorkspaceMember.Role.VIEWER},
            format="json",
        )

    def test_owner_can_retrieve(self) -> None:
        resp = self.client_for(self.owner).get(self.detail_url)
        self.assertEqual(resp.status_code, 200)

    def test_workspace_member_can_retrieve(self) -> None:
        resp = self.client_for(self.member).get(self.detail_url)
        self.assertEqual(resp.status_code, 200)

    def test_outsider_denied(self) -> None:
        resp = self.client_for(self.outsider).get(self.detail_url)
        self.assertEqual(resp.status_code, 403)


class CommentPermissionTests(DocumentFlowTestCase):
    """CommentViewSet uses HasDocumentAccess: owner full; doc-member by role."""

    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.viewer = self.make_user(username="viewer", email="v@example.com")
        self.editor = self.make_user(username="editor", email="e@example.com")
        self.outsider = self.make_user(username="outsider", email="o@example.com")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws)
        DocumentMember.objects.create(
            document_id=self.doc, user=self.viewer, role=DocumentMember.Role.VIEWER
        )
        DocumentMember.objects.create(
            document_id=self.doc, user=self.editor, role=DocumentMember.Role.EDITOR
        )
        self.comments_url = f"{self.documents_url(self.ws)}{self.doc}/comments/"
        comment = self.client_for(self.owner).post(
            self.comments_url, {"content": "hello"}, format="json"
        ).json()
        self.comment_url = f"{self.comments_url}{comment['id']}/"

    def test_owner_can_edit(self) -> None:
        resp = self.client_for(self.owner).patch(
            self.comment_url, {"content": "edited"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)

    def test_viewer_can_read_but_not_edit(self) -> None:
        read = self.client_for(self.viewer).get(self.comment_url)
        self.assertEqual(read.status_code, 200)
        write = self.client_for(self.viewer).patch(
            self.comment_url, {"content": "nope"}, format="json"
        )
        self.assertEqual(write.status_code, 403)

    def test_editor_can_edit(self) -> None:
        resp = self.client_for(self.editor).patch(
            self.comment_url, {"content": "editor edit"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)

    def test_outsider_denied_read(self) -> None:
        resp = self.client_for(self.outsider).get(self.comment_url)
        self.assertEqual(resp.status_code, 403)
