from __future__ import annotations

from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.response import Response

from collab_docs.schema import DOCUMENT_PK, WORKSPACE_PK
from core.models import Document, DocumentMember
from core.permissions import HasDocumentAccess
from core.serializers import DocumentMemberSerializer


@extend_schema(parameters=[WORKSPACE_PK, DOCUMENT_PK])
class DocumentMemberViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentMemberSerializer
    queryset = DocumentMember.objects.select_related("user", "document")
    permission_classes = [HasDocumentAccess]

    def get_queryset(self):
        qs = super().get_queryset()
        document_pk = self.kwargs.get("document_pk")
        if document_pk is not None:
            qs = qs.filter(document_id=document_pk)
        if roles := self.request.query_params.getlist("role"):
            qs = qs.filter(role__in=roles)
        return qs

    DUPLICATE_DETAIL = "This user is already a member of the document."

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            # Unique constraint on (document, user) — already a member.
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
        document = get_object_or_404(
            Document, pk=self.kwargs["document_pk"], is_deleted=False
        )
        serializer.save(document=document)
