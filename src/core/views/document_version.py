from __future__ import annotations

from rest_framework import mixins, viewsets

from core.models import Document, DocumentVersion
from core.permissions import HasDocumentAccess
from core.serializers import DocumentVersionSerializer


class DocumentVersionViewSet(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
):
    serializer_class = DocumentVersionSerializer
    queryset = DocumentVersion.objects.all()
    permission_classes = [HasDocumentAccess]

    def get_queryset(self):
        qs = super().get_queryset()
        document_pk = self.kwargs.get("document_pk")
        if document_pk is not None:
            qs = qs.filter(document_id=document_pk)
        return qs

    def perform_create(self, serializer):
        document = Document.objects.get(pk=self.kwargs["document_pk"])
        s3_path = serializer.validated_data.get("s3_path", "")
        document.save_new_version(s3_path=s3_path, saved_by=self.request.user)
