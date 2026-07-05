from __future__ import annotations

from typing import TYPE_CHECKING

from rest_framework import permissions

from accounts.permissions import is_workspace_owner
from core.models import DocumentMember

if TYPE_CHECKING:
    from django.db.models import Model
    from rest_framework.request import Request
    from rest_framework.views import APIView


def _has_document_role(user, document, roles: list[str] | None = None) -> bool:
    qs = DocumentMember.objects.filter(document=document, user=user)
    if roles:
        qs = qs.filter(role__in=roles)
    return qs.exists()


class HasDocumentAccess(permissions.BasePermission):
    """User must have a DocumentMember role or own the parent workspace."""

    MIN_ROLES_FOR_WRITE = ["EDITOR", "COMMENT"]

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        document = getattr(obj, "document", None)
        if document is None:
            return False
        if is_workspace_owner(request.user, document.workspace):
            return True
        if request.method in permissions.SAFE_METHODS:
            return _has_document_role(request.user, document)
        return _has_document_role(request.user, document, self.MIN_ROLES_FOR_WRITE)
