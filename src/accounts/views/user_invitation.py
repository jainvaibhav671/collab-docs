from __future__ import annotations

from rest_framework import viewsets

from accounts.models import UserInvitation
from accounts.serializers import UserInvitationSerializer


class UserInvitationViewSet(viewsets.ModelViewSet):
    serializer_class = UserInvitationSerializer
    queryset = UserInvitation.objects.all()

    def perform_create(self, serializer):
        serializer.save(invited_by=self.request.user)
