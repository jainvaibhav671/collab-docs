from __future__ import annotations

from rest_framework import viewsets

from core.models import DocumentMember
from core.permissions import HasDocumentAccess
from core.serializers import DocumentMemberSerializer


class DocumentMemberViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentMemberSerializer
    queryset = DocumentMember.objects.all()
    permission_classes = [HasDocumentAccess]

    def get_queryset(self):
        qs = super().get_queryset()
        document_pk = self.kwargs.get("document_pk")
        if document_pk is not None:
            qs = qs.filter(document_id=document_pk)
        return qs

    def perform_create(self, serializer):
        serializer.save(document_id=self.kwargs["document_pk"])
