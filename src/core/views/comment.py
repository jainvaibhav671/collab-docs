from __future__ import annotations

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets

from collab_docs.schema import DOCUMENT_PK, WORKSPACE_PK
from core.models import Comment, Document
from core.permissions import HasDocumentAccess
from core.serializers import CommentSerializer


@extend_schema(parameters=[WORKSPACE_PK, DOCUMENT_PK])
class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    queryset = Comment.objects.filter(
        status=Comment.Status.ACTIVE
    ).select_related("author", "document")
    permission_classes = [HasDocumentAccess]

    def get_queryset(self):
        qs = super().get_queryset()
        document_pk = self.kwargs.get("document_pk")
        if document_pk is not None:
            qs = qs.filter(document_id=document_pk)

        params = self.request.query_params
        if statuses := params.getlist("status"):
            qs = qs.filter(status__in=statuses)
        if content := params.get("content"):
            qs = qs.filter(content__icontains=content)
        if created_after := params.get("created_after"):
            qs = qs.filter(created_at__gte=created_after)
        # Only top-level comments by default; replies are nested under each.
        if params.get("top_level") == "true":
            qs = qs.filter(parent__isnull=True)
        return qs

    def perform_create(self, serializer):
        document = get_object_or_404(
            Document, pk=self.kwargs["document_pk"], is_deleted=False
        )
        serializer.save(author=self.request.user, document=document)
