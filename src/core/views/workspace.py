from __future__ import annotations

from rest_framework import viewsets

from core.models import Workspace
from core.permissions import IsWorkspaceOwner
from core.serializers import WorkspaceSerializer


class WorkspaceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceSerializer
    queryset = Workspace.objects.filter(is_deleted=False)
    permission_classes = [IsWorkspaceOwner]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save()
