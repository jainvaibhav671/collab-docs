from __future__ import annotations

from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.response import Response

from accounts.models import Workspace, WorkspaceMember
from accounts.permissions import IsWorkspaceOwnerOrAdmin
from accounts.serializers import WorkspaceMemberSerializer
from collab_docs.schema import WORKSPACE_PK


@extend_schema(parameters=[WORKSPACE_PK])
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

    DUPLICATE_DETAIL = "This user is already a member of the workspace."

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            # Unique constraint on (workspace, user) — the user is already a member.
            return Response(
                {"detail": self.DUPLICATE_DETAIL},
                status=status.HTTP_409_CONFLICT,
            )

    def update(self, request, *args, **kwargs):
        try:
            return super().update(request, *args, **kwargs)
        except IntegrityError:
            # Re-pointing a membership at an already-member user hits the same constraint.
            return Response(
                {"detail": self.DUPLICATE_DETAIL},
                status=status.HTTP_409_CONFLICT,
            )

    def perform_create(self, serializer):
        workspace = get_object_or_404(
            Workspace, pk=self.kwargs["workspace_pk"], is_deleted=False
        )
        serializer.save(workspace=workspace)
