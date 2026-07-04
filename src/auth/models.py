from __future__ import annotations

from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models

if TYPE_CHECKING:
    from django.contrib.auth.models import User as DjangoUser

class UserData(models.Model):

    user: models.OneToOneField[DjangoUser, DjangoUser] = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    # extra fields required on the user
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    phone: models.TextField = models.TextField(max_length=10)

    def __str__(self):
        return f"{self.user.username}"


class Workspace(models.Model):

    user: models.OneToOneField[DjangoUser, DjangoUser] = models.Many(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )



    def __str__(self):
        return f"{self.user.username}"
