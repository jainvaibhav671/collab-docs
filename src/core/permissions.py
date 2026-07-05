from __future__ import annotations

from typing import TYPE_CHECKING

from rest_framework import permissions

from accounts.models import WorkspaceMember
from core.models import DocumentMember

if TYPE_CHECKING:
    from django.db.models import Model
    from rest_framework.request import Request
    from rest_framework.views import APIView


def _is_workspace_owner(user, workspace) -> bool:
    return workspace.owner == user


def _is_workspace_member(user, workspace) -> bool:
    return WorkspaceMember.objects.filter(
        workspace=workspace, user=user
    ).exists()


def _is_workspace_admin(user, workspace) -> bool:
    return WorkspaceMember.objects.filter(
        workspace=workspace,
        user=user,
        role=WorkspaceMember.Role.ADMIN,
    ).exists()


def _has_document_role(user, document, roles: list[str] | None = None) -> bool:
    qs = DocumentMember.objects.filter(document=document, user=user)
    if roles:
        qs = qs.filter(role__in=roles)
    return qs.exists()


class IsWorkspaceOwner(permissions.BasePermission):
    """Only the workspace owner may mutate the workspace itself."""

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True
        return _is_workspace_owner(request.user, obj)


class IsWorkspaceOwnerOrAdmin(permissions.BasePermission):
    """Owner or ADMIN role may manage workspace members."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        workspace = getattr(obj, "workspace", None)
        if workspace is None:
            return False
        if request.method in permissions.SAFE_METHODS:
            return _is_workspace_owner(request.user, workspace) or _is_workspace_member(
                request.user, workspace
            )
        return _is_workspace_owner(request.user, workspace) or _is_workspace_admin(
            request.user, workspace
        )


class IsWorkspaceMember(permissions.BasePermission):
    """User must be a member or owner of the related workspace."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        workspace = getattr(obj, "workspace", None)
        if workspace is None:
            return False
        return _is_workspace_owner(request.user, workspace) or _is_workspace_member(
            request.user, workspace
        )


class HasDocumentAccess(permissions.BasePermission):
    """User must have a DocumentMember role or own the parent workspace."""

    MIN_ROLES_FOR_WRITE = ["EDITOR", "COMMENT"]

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        document = getattr(obj, "document", None)
        if document is None:
            return False
        if _is_workspace_owner(request.user, document.workspace):
            return True
        if request.method in permissions.SAFE_METHODS:
            return _has_document_role(request.user, document)
        return _has_document_role(request.user, document, self.MIN_ROLES_FOR_WRITE)
