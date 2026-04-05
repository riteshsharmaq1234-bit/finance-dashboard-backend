from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdmin(BasePermission):
    """Allow access only to users with role 'admin'."""
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, 'role', None) == 'admin' and user.is_active)


class IsAnalystOrAdmin(BasePermission):
    """Allow only analysts and admins (for dashboard access)."""
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, 'role', None) in ['admin', 'analyst'] and user.is_active)


class IsAdminOrReadOnlyForOthers(BasePermission):
    """Admins have full access; authenticated analysts/viewers have read-only access."""
    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False

        if getattr(user, 'role', None) == 'admin':
            return True

        # non-admins can only perform safe methods (GET, HEAD, OPTIONS)
        return request.method in SAFE_METHODS