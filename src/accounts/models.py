from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models

if TYPE_CHECKING:
    from django.contrib.auth.models import User as DjangoUser


class UserData(models.Model):

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    user: models.OneToOneField[DjangoUser, DjangoUser] = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    phone: models.TextField = models.TextField(max_length=10)

    def __str__(self):
        return f"{self.user.username}"


class Workspace(models.Model):

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    name: models.CharField = models.CharField(max_length=255)
    owner: models.ForeignKey[DjangoUser, DjangoUser] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_workspaces",
    )
    is_active: models.BooleanField = models.BooleanField(default=True)
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)
    is_deleted: models.BooleanField = models.BooleanField(default=False)

    class Meta:
        constraints = [
            # A user may own many workspaces, but not two active ones with the
            # same name (soft-deleted names can be reused).
            models.UniqueConstraint(
                fields=["owner", "name"],
                condition=models.Q(is_deleted=False),
                name="unique_active_workspace_name_per_owner",
            ),
        ]

    def __str__(self):
        return self.name


class UserInvitation(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        REVOKED = "REVOKED", "Revoked"

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    email: models.EmailField = models.EmailField(null=True, blank=True)
    user: models.ForeignKey[DjangoUser | None, DjangoUser | None] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invitations",
    )
    invited_by: models.ForeignKey[DjangoUser, DjangoUser] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_invitations",
    )
    invite_code: models.UUIDField = models.UUIDField(
        default=uuid.uuid4, unique=True, editable=False
    )
    status: models.CharField = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.PENDING,
    )
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email or str(self.user)


class WorkspaceMember(models.Model):

    class Role(models.TextChoices):
        VIEWER = "VIEWER", "Viewer"
        EDITOR = "EDITOR", "Editor"
        COMMENT = "COMMENT", "Comment"
        ADMIN = "ADMIN", "Admin"

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    workspace: models.ForeignKey[Workspace, Workspace] = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user: models.ForeignKey[DjangoUser | None, DjangoUser | None] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="workspace_memberships",
    )
    role: models.CharField = models.CharField(
        max_length=10,
        choices=Role,
        default=Role.VIEWER,
    )
    joined_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    invitation: models.ForeignKey[UserInvitation | None, UserInvitation | None] = models.ForeignKey(
        UserInvitation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="workspace_members",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "user"],
                name="unique_workspace_member",
            ),
        ]

    def __str__(self):
        return f"{self.user} in {self.workspace}" if self.user else f"Invited to {self.workspace}"
