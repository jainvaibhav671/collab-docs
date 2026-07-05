from __future__ import annotations

from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.exceptions import NotFound

from collab_docs.schema import DOCUMENT_PK, WORKSPACE_PK
from core.models import Document, DocumentVersion
from core.permissions import HasDocumentAccess
from core.serializers import DocumentVersionSerializer


@extend_schema(parameters=[WORKSPACE_PK, DOCUMENT_PK])
class DocumentVersionViewSet(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
):
    serializer_class = DocumentVersionSerializer
    queryset = DocumentVersion.objects.select_related("document", "saved_by")
    permission_classes = [HasDocumentAccess]

    def get_queryset(self):
        qs = super().get_queryset()
        document_pk = self.kwargs.get("document_pk")
        if document_pk is not None:
            qs = qs.filter(document_id=document_pk)
        return qs

    def perform_create(self, serializer):
        try:
            document = Document.objects.get(pk=self.kwargs["document_pk"])
        except Document.DoesNotExist:
            raise NotFound("Document not found.")
        s3_path = serializer.validated_data.get("s3_path", "")
        content = serializer.validated_data.get("content")
        document.save_new_version(
            s3_path=s3_path, saved_by=self.request.user, content=content
        )
