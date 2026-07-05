from __future__ import annotations

from rest_framework import mixins, viewsets

from accounts.models import UserData
from accounts.serializers import UserDataSerializer


class UserDataViewSet(
    viewsets.GenericViewSet,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
):
    queryset = UserData.objects.all()
    serializer_class = UserDataSerializer

    def get_object(self):
        return self.request.user.profile
