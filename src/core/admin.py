from django.contrib import admin

from core.models import (
    UserData,
    Workspace,
    WorkspaceMember,
    Document,
    DocumentMember,
    DocumentVersion,
    Comment,
    Tag,
    AuditLog,
    UserInvitation,
)


@admin.register(UserData)
class UserDataAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "created_at")


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "is_active", "created_at")


@admin.register(WorkspaceMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ("workspace", "user", "role", "joined_at")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "workspace", "created_by", "status", "created_at")


@admin.register(DocumentMember)
class DocumentMemberAdmin(admin.ModelAdmin):
    list_display = ("document", "user", "role", "joined_at")


@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):
    list_display = ("document", "version_number", "s3_path", "saved_by", "saved_at")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("document", "author", "status", "created_at")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(UserInvitation)
class UserInvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "user", "invited_by", "status", "created_at")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("actor", "action", "model_name", "object_id", "timestamp")
    list_filter = ("action", "model_name")