from __future__ import annotations

from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

from accounts.models import Workspace, WorkspaceMember
from accounts.serializers import WorkspaceSerializer
from accounts.permissions import IsWorkspaceOwner
from core.models import AuditLog


class WorkspaceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceSerializer
    queryset = Workspace.objects.filter(is_deleted=False).select_related("owner")
    permission_classes = [IsWorkspaceOwner]

    def get_queryset(self):
        # Only workspaces the user owns or is a member of are visible.
        user = self.request.user
        qs = (
            super()
            .get_queryset()
            .filter(Q(owner=user) | Q(members__user=user))
            .distinct()
        )
        params = self.request.query_params
        if name := params.get("name"):
            qs = qs.filter(name__icontains=name)
        if (is_active := params.get("is_active")) is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")
        if created_after := params.get("created_after"):
            qs = qs.filter(created_at__gte=created_after)
        if created_before := params.get("created_before"):
            qs = qs.filter(created_at__lte=created_before)
        return qs

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            # The atomic block below has fully rolled back — no workspace,
            # member, or audit row was persisted. Names must be unique per owner.
            return Response(
                {"detail": "You already have an active workspace with this name."},
                status=status.HTTP_409_CONFLICT,
            )

    def perform_create(self, serializer):
        # Workspace creation and the owner's ADMIN membership must succeed or
        # fail together, and the audit row is written in the same atomic block.
        with transaction.atomic():
            workspace = serializer.save(owner=self.request.user)
            WorkspaceMember.objects.create(
                workspace=workspace,
                user=self.request.user,
                role=WorkspaceMember.Role.ADMIN,
            )
            AuditLog.objects.create(
                actor=self.request.user,
                action=AuditLog.Action.CREATED,
                model_name="Workspace",
                object_id=workspace.id,
            )

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save()

    @action(detail=True, methods=["get"])
    def stats(self, request: Request, pk: str | None = None) -> Response:
        workspace = self.get_object()
        counts = Workspace.objects.filter(pk=workspace.pk).aggregate(
            document_count=Count("documents", distinct=True),
            member_count=Count("members", distinct=True),
        )
        role_breakdown = {
            row["role"]: row["total"]
            for row in workspace.members.values("role").annotate(total=Count("id"))
        }
        return Response({**counts, "members_by_role": role_breakdown})
