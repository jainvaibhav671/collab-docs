from __future__ import annotations

from rest_framework import viewsets

from core.models import Document
from core.permissions import IsWorkspaceMember
from core.serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    queryset = Document.objects.filter(is_deleted=False)
    permission_classes = [IsWorkspaceMember]

    def get_queryset(self):
        qs = super().get_queryset()
        workspace_pk = self.kwargs.get("workspace_pk")
        if workspace_pk is not None:
            qs = qs.filter(workspace_id=workspace_pk)
        return qs

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user,
            workspace_id=self.kwargs["workspace_pk"],
        )

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save()
