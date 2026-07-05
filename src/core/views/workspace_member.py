from __future__ import annotations

from rest_framework import viewsets

from core.models import WorkspaceMember
from core.permissions import IsWorkspaceOwnerOrAdmin
from core.serializers import WorkspaceMemberSerializer


class WorkspaceMemberViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceMemberSerializer
    queryset = WorkspaceMember.objects.all()
    permission_classes = [IsWorkspaceOwnerOrAdmin]

    def get_queryset(self):
        qs = super().get_queryset()
        workspace_pk = self.kwargs.get("workspace_pk")
        if workspace_pk is not None:
            qs = qs.filter(workspace_id=workspace_pk)
        return qs

    def perform_create(self, serializer):
        workspace_pk = self.kwargs.get("workspace_pk")
        if workspace_pk is not None:
            serializer.save(workspace_id=workspace_pk)
        else:
            serializer.save()
