from django.contrib import admin

from accounts.models import (
    UserData,
    UserInvitation,
    Workspace,
    WorkspaceMember,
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


@admin.register(UserInvitation)
class UserInvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "user", "invited_by", "status", "created_at")
