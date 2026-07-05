from __future__ import annotations

from django.db import IntegrityError
from rest_framework import status, viewsets
from rest_framework.response import Response

from core.models import DocumentMember
from core.permissions import HasDocumentAccess
from core.serializers import DocumentMemberSerializer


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

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            # Unique constraint on (document, user) — already a member.
            return Response(
                {"detail": "This user is already a member of the document."},
                status=status.HTTP_409_CONFLICT,
            )

    def perform_create(self, serializer):
        serializer.save(document_id=self.kwargs["document_pk"])
