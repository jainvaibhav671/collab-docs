from __future__ import annotations

from core.models import DocumentMember
from core.tests.base import DocumentFlowTestCase


class DocumentMemberTests(DocumentFlowTestCase):
    def setUp(self) -> None:
        self.owner = self.make_user(username="owner")
        self.alice = self.make_user(username="alice", email="a@example.com")
        self.ws = self.make_workspace(self.owner)
        self.doc = self.make_document(self.owner, self.ws)
        self.members_url = f"{self.documents_url(self.ws)}{self.doc}/members/"

    def _add(self, user, role=DocumentMember.Role.EDITOR):
        return self.client_for(self.owner).post(
            self.members_url, {"user": user.id, "role": role}, format="json"
        )

    def test_add_member(self) -> None:
        resp = self._add(self.alice)
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(
            DocumentMember.objects.filter(
                document_id=self.doc, user=self.alice
            ).exists()
        )

    def test_duplicate_member_409(self) -> None:
        self._add(self.alice)
        dup = self._add(self.alice)
        self.assertEqual(dup.status_code, 409)

    def test_update_to_duplicate_user_409(self) -> None:
        self._add(self.alice)
        bob = self.make_user(username="bob", email="b@example.com")
        self._add(bob)
        bob_member = DocumentMember.objects.get(document_id=self.doc, user=bob)
        resp = self.client_for(self.owner).patch(
            f"{self.members_url}{bob_member.id}/",
            {"user": self.alice.id},
            format="json",
        )
        self.assertEqual(resp.status_code, 409)

    def test_role_filter(self) -> None:
        self._add(self.alice, role=DocumentMember.Role.VIEWER)
        editors = self.client_for(self.owner).get(
            self.members_url, {"role": "EDITOR"}
        )
        self.assertEqual(len(editors.json()), 0)
        viewers = self.client_for(self.owner).get(
            self.members_url, {"role": "VIEWER"}
        )
        self.assertEqual(len(viewers.json()), 1)
