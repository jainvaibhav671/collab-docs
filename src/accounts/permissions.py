from __future__ import annotations

from typing import TYPE_CHECKING

from rest_framework import permissions

from accounts.models import WorkspaceMember

if TYPE_CHECKING:
    from django.db.models import Model
    from rest_framework.request import Request
    from rest_framework.views import APIView


def is_workspace_owner(user, workspace) -> bool:
    return workspace.owner == user


def is_workspace_member(user, workspace) -> bool:
    return WorkspaceMember.objects.filter(
        workspace=workspace, user=user
    ).exists()


def is_workspace_admin(user, workspace) -> bool:
    return WorkspaceMember.objects.filter(
        workspace=workspace,
        user=user,
        role=WorkspaceMember.Role.ADMIN,
    ).exists()


class IsWorkspaceOwner(permissions.BasePermission):
    """Only the workspace owner may mutate the workspace itself."""

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True
        return is_workspace_owner(request.user, obj)


class IsWorkspaceOwnerOrAdmin(permissions.BasePermission):
    """Owner or ADMIN role may manage workspace members."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        workspace = getattr(obj, "workspace", None)
        if workspace is None:
            return False
        if request.method in permissions.SAFE_METHODS:
            return is_workspace_owner(request.user, workspace) or is_workspace_member(
                request.user, workspace
            )
        return is_workspace_owner(request.user, workspace) or is_workspace_admin(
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
        return is_workspace_owner(request.user, workspace) or is_workspace_member(
            request.user, workspace
        )
