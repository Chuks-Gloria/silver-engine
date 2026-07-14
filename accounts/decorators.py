from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Role


def _role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or user.role in roles:
                return view(request, *args, **kwargs)
            raise PermissionDenied
        return wrapper
    return decorator


def admin_required(view):
    return _role_required(Role.ADMIN)(view)


def teacher_required(view):
    return _role_required(Role.TEACHER)(view)


def student_required(view):
    return _role_required(Role.STUDENT)(view)


def staff_required(view):
    """Admins and teachers."""
    return _role_required(Role.ADMIN, Role.TEACHER)(view)
