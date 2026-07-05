from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.models import AuditLog, Document, UserData

User = get_user_model()


@receiver(post_save, sender=User)
def create_user_data(sender, instance, created, **kwargs):
    if created:
        UserData.objects.create(user=instance)


@receiver(post_save, sender=Document)
def log_document_audit(sender, instance, created, **kwargs):
    """Record an AuditLog entry whenever a Document is created or updated.

    Fires inside the caller's transaction.atomic() block (see DocumentViewSet),
    so the audit row commits or rolls back together with the document itself.
    """
    AuditLog.objects.create(
        actor=instance.created_by,
        action=AuditLog.Action.CREATED if created else AuditLog.Action.UPDATED,
        model_name="Document",
        object_id=instance.id,
    )