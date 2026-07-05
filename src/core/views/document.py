from __future__ import annotations

from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.request import Request
from rest_framework.response import Response

from accounts.models import Workspace
from accounts.permissions import (
    IsWorkspaceMember,
    is_workspace_member,
    is_workspace_owner,
)
from collab_docs.schema import WORKSPACE_PK
from core.models import Document, Tag
from core.serializers import (
    AssignTagsSerializer,
    DocumentSerializer,
    DocumentSummarySerializer,
    TagSerializer,
)


@extend_schema(parameters=[WORKSPACE_PK])
class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    queryset = Document.objects.filter(is_deleted=False).select_related(
        "workspace", "created_by"
    )
    permission_classes = [IsWorkspaceMember]

    def get_queryset(self):
        qs = super().get_queryset()
        workspace_pk = self.kwargs.get("workspace_pk")
        if workspace_pk is not None:
            qs = qs.filter(workspace_id=workspace_pk)

        params = self.request.query_params
        # OR search across the title and the creator's username.
        if search := params.get("search"):
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(created_by__username__icontains=search)
            )
        if title := params.get("title"):
            qs = qs.filter(title__icontains=title)
        if statuses := params.getlist("status"):
            qs = qs.filter(status__in=statuses)
        if created_after := params.get("created_after"):
            qs = qs.filter(created_at__gte=created_after)
        if created_before := params.get("created_before"):
            qs = qs.filter(created_at__lte=created_before)
        return qs

    def perform_create(self, serializer):
        # Validate the parent workspace exists and the user belongs to it before
        # writing, so a bad/foreign workspace_pk is a clean 404/403 rather than a
        # FOREIGN KEY IntegrityError at commit.
        workspace = get_object_or_404(
            Workspace, pk=self.kwargs["workspace_pk"], is_deleted=False
        )
        user = self.request.user
        if not (is_workspace_owner(user, workspace) or is_workspace_member(user, workspace)):
            raise PermissionDenied("You are not a member of this workspace.")

        # Document row + its initial version are created together; the Document
        # post_save signal writes the AuditLog entry inside this same block.
        with transaction.atomic():
            document = serializer.save(created_by=user, workspace=workspace)
            document.save_new_version(saved_by=user)

    def perform_update(self, serializer):
        # Every document update saves the document and snapshots a new version
        # together; the Document post_save signal writes the audit row in-block.
        with transaction.atomic():
            document = serializer.save()
            document.save_new_version(saved_by=self.request.user)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save()

    @extend_schema(responses=DocumentSummarySerializer)
    @action(detail=True, methods=["get"])
    def summary(self, request: Request, **kwargs) -> Response:
        document = self.get_object()
        counts = Document.objects.filter(pk=document.pk).aggregate(
            version_count=Count("versions", distinct=True),
            comment_count=Count("comments", distinct=True),
            member_count=Count("members", distinct=True),
            tag_count=Count("tags", distinct=True),
        )
        return Response(
            {
                "id": document.id,
                "title": document.title,
                "status": document.status,
                **counts,
            }
        )

    @extend_schema(methods=["GET"], responses=TagSerializer(many=True))
    @extend_schema(
        methods=["POST"],
        request=AssignTagsSerializer,
        responses=TagSerializer(many=True),
    )
    @action(detail=True, methods=["get", "post"])
    def tags(self, request: Request, **kwargs) -> Response:
        document = self.get_object()

        if request.method == "GET":
            return Response(TagSerializer(document.tags.all(), many=True).data)

        # POST: assign tags to the document by id and/or by name.
        tag_ids = request.data.get("tag_ids", [])
        names = request.data.get("names", [])
        if not tag_ids and not names:
            return Response(
                {"detail": "Provide 'tag_ids' and/or 'names' to assign."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Only IDs are needed to validate the supplied tag_ids, so use values_list.
        existing_ids = set(
            Tag.objects.filter(id__in=tag_ids).values_list("id", flat=True)
        )
        missing = [tid for tid in tag_ids if str(tid) not in map(str, existing_ids)]
        if missing:
            return Response(
                {"detail": f"Unknown tag ids: {missing}"},
                status=status.HTTP_404_NOT_FOUND,
            )

        tags = list(Tag.objects.filter(id__in=existing_ids))
        for name in names:
            tag, _ = Tag.objects.get_or_create(name=name)
            tags.append(tag)

        document.tags.add(*tags)
        return Response(
            TagSerializer(document.tags.all(), many=True).data,
            status=status.HTTP_200_OK,
        )
