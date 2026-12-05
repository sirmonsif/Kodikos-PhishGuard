from django.conf import settings
from django.utils.crypto import constant_time_compare
from rest_framework.permissions import BasePermission


class HasApiKeyOrIsAdmin(BasePermission):
    """n8n sends X-API-Key; the dashboard uses an admin token."""

    def has_permission(self, request, view):
        if request.user and request.user.is_staff:
            return True
        sent = request.headers.get("X-API-Key", "")
        return bool(settings.API_KEY) and constant_time_compare(sent, settings.API_KEY)
