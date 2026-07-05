from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.models import Document, AuditLog, Workspace, WorkspaceMember, UserData

User = get_user_model()


@receiver(post_save, sender=User)
def create_user_data(sender, instance, created, **kwargs):
    if created:
        UserData.objects.create(user=instance)


@receiver(post_save, sender=Document)
def log_document_audit(sender, instance, created, **kwargs):
    AuditLog.objects.create(
        actor=instance.created_by,
        action="created" if created else "updated",
        model_name="Document",
        object_id=instance.id,
    )


@receiver(post_save, sender=Workspace)
def create_owner_membership(sender, instance, created, **kwargs):
    if created:
        WorkspaceMember.objects.create(
            workspace=instance,
            user=instance.owner,
            role=WorkspaceMember.Role.ADMIN,
            invitation_status=WorkspaceMember.InvitationStatus.ACCEPTED,
        )