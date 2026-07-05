from __future__ import annotations

from django.db import IntegrityError
from rest_framework import status, viewsets
from rest_framework.response import Response

from accounts.models import WorkspaceMember
from accounts.permissions import IsWorkspaceOwnerOrAdmin
from accounts.serializers import WorkspaceMemberSerializer


class WorkspaceMemberViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceMemberSerializer
    queryset = WorkspaceMember.objects.select_related("user", "workspace")
    permission_classes = [IsWorkspaceOwnerOrAdmin]

    def get_queryset(self):
        qs = super().get_queryset()
        workspace_pk = self.kwargs.get("workspace_pk")
        if workspace_pk is not None:
            qs = qs.filter(workspace_id=workspace_pk)
        if roles := self.request.query_params.getlist("role"):
            qs = qs.filter(role__in=roles)
        return qs

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            # Unique constraint on (workspace, user) — the user is already a member.
            return Response(
                {"detail": "This user is already a member of the workspace."},
                status=status.HTTP_409_CONFLICT,
            )

    def perform_create(self, serializer):
        workspace_pk = self.kwargs.get("workspace_pk")
        if workspace_pk is not None:
            serializer.save(workspace_id=workspace_pk)
        else:
            serializer.save()
