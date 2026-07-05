from __future__ import annotations

from rest_framework import viewsets

from core.models import Comment
from core.permissions import HasDocumentAccess
from core.serializers import CommentSerializer


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    queryset = Comment.objects.filter(status=Comment.Status.ACTIVE)
    permission_classes = [HasDocumentAccess]

    def get_queryset(self):
        qs = super().get_queryset()
        document_pk = self.kwargs.get("document_pk")
        if document_pk is not None:
            qs = qs.filter(document_id=document_pk)
        return qs

    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user,
            document_id=self.kwargs["document_pk"],
        )
