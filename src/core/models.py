from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models

if TYPE_CHECKING:
    from django.contrib.auth.models import User as DjangoUser

    from accounts.models import UserInvitation, Workspace


class Document(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        ARCHIVED = "ARCHIVED", "Archived"

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    title: models.CharField = models.CharField(max_length=255)
    content: models.TextField = models.TextField(blank=True, default="")
    workspace: models.ForeignKey[Workspace, Workspace] = models.ForeignKey(
        "accounts.Workspace",
        on_delete=models.CASCADE,
        related_name="documents",
    )
    created_by: models.ForeignKey[DjangoUser, DjangoUser] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    status: models.CharField = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.DRAFT,
    )
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    is_active: models.BooleanField = models.BooleanField(default=True)
    is_deleted: models.BooleanField = models.BooleanField(default=False)

    def save_new_version(
        self,
        s3_path: str = "",
        saved_by=None,
        content: str | None = None,
    ) -> DocumentVersion:
        from django.db import transaction

        with transaction.atomic():
            max_version = self.versions.aggregate(
                max_v=models.Max("version_number")
            )["max_v"] or 0
            version_number = max_version + 1
            return self.versions.create(
                s3_path=s3_path,
                version_number=version_number,
                saved_by=saved_by,
                # snapshot the document's current content unless one is supplied
                content=self.content if content is None else content,
            )

    def __str__(self):
        return self.title



class DocumentMember(models.Model):

    class Role(models.TextChoices):
        VIEWER = "VIEWER", "Viewer"
        EDITOR = "EDITOR", "Editor"
        COMMENT = "COMMENT", "Comment"

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    document: models.ForeignKey[Document, Document] = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user: models.ForeignKey[DjangoUser | None, DjangoUser | None] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="document_memberships",
    )
    invitation: models.ForeignKey[UserInvitation | None, UserInvitation | None] = models.ForeignKey(
        "accounts.UserInvitation",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="document_members",
    )
    role: models.CharField = models.CharField(
        max_length=10,
        choices=Role,
        default=Role.VIEWER,
    )
    joined_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["document", "user"],
                name="unique_document_member",
            ),
        ]

    def __str__(self):
        return f"{self.user} on {self.document}" if self.user else f"Invited to {self.document}"


class DocumentVersion(models.Model):

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    document: models.ForeignKey[Document, Document] = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    s3_path: models.CharField = models.CharField(max_length=512)
    content: models.TextField = models.TextField(blank=True, default="")
    version_number: models.PositiveIntegerField = models.PositiveIntegerField()
    saved_by: models.ForeignKey[DjangoUser | None, DjangoUser | None] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="saved_versions",
    )
    saved_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("document", "version_number")
        ordering = ("-version_number",)

    def save(self, *args, **kwargs):
        if not self.s3_path:
            self.s3_path = self.build_s3_path(self.document.id, self.version_number)
        super().save(*args, **kwargs)

    @classmethod
    def build_s3_path(cls, document_id: uuid.UUID, version_number: int) -> str:
        return f"/workspace/{document_id}/{version_number}.txt"

    def __str__(self):
        return f"v{self.version_number} of {self.document}"


class Comment(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        RESOLVED = "RESOLVED", "Resolved"

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    document: models.ForeignKey[Document, Document] = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author: models.ForeignKey[DjangoUser, DjangoUser] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    content: models.TextField = models.TextField()
    parent: models.ForeignKey[Comment | None, Comment | None] = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="replies",
    )
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    status: models.CharField = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.ACTIVE,
    )

    def __str__(self):
        return f"Comment by {self.author} on {self.document}"


class Tag(models.Model):

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    name: models.CharField = models.CharField(max_length=50, unique=True)
    documents: models.ManyToManyField[Document, Document] = models.ManyToManyField(
        Document,
        related_name="tags",
    )

    def __str__(self):
        return self.name


class AuditLog(models.Model):

    class Action(models.TextChoices):
        CREATED = "created", "Created"
        UPDATED = "updated", "Updated"

    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    actor: models.ForeignKey[DjangoUser | None, DjangoUser | None] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action: models.CharField = models.CharField(
        max_length=10,
        choices=Action,
    )
    model_name: models.CharField = models.CharField(max_length=50)
    object_id: models.UUIDField = models.UUIDField()
    timestamp: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} {self.model_name} by {self.actor} at {self.timestamp}"
