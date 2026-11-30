from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from apps.accounts.models import User


def organizer_required(view_func):
    """Allow only authenticated organizers to enter an organizer view."""

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if user.role != User.Role.ORGANIZER:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return _wrapped_view


def organizer_owned(queryset, user):
    """Scope an event queryset to its authenticated organizer; deny other roles."""
    if user.is_authenticated and user.role == User.Role.ORGANIZER:
        return queryset.filter(owner_id=user.id)
    return queryset.none()


def participant_owned(queryset, user):
    """Scope a ticket queryset to its authenticated participant; deny other roles."""
    if user.is_authenticated and user.role == User.Role.PARTICIPANT:
        return queryset.filter(participant_id=user.id)
    return queryset.none()
