from django.contrib import admin

from core.models import (
    AuditLog,
    Comment,
    Document,
    DocumentMember,
    DocumentVersion,
    Tag,
)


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


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("actor", "action", "model_name", "object_id", "timestamp")
    list_filter = ("action", "model_name")