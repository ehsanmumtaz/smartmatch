from rest_framework.permissions import BasePermission


class IsJobSeeker(BasePermission):
    """Only authenticated job seekers can access."""
    message = 'Only job seekers can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'job_seeker'
        )


class IsEmployer(BasePermission):
    """Only authenticated employers can access."""
    message = 'Only employers can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'employer'
        )


class IsAdminUser(BasePermission):
    """Only admin users can access."""
    message = 'Only admins can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.role == 'admin' or request.user.is_staff)
        )


class IsOwnerOrAdmin(BasePermission):
    """Owner of the object or admin can access."""
    message = 'You do not have permission to access this resource.'

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin' or request.user.is_staff:
            return True
        # Check if obj has a user field or employer field
        if hasattr(obj, 'user'):
            return obj.user == request.user
        if hasattr(obj, 'employer'):
            return obj.employer == request.user
        if hasattr(obj, 'applicant'):
            return obj.applicant == request.user
        return False