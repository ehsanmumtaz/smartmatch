from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsEmployerOrReadOnly(BasePermission):
    """
    Employers can create/edit jobs.
    Anyone can read (GET) jobs.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'employer'
        )


class IsJobOwner(BasePermission):
    """
    Only the employer who posted the job can edit or delete it.
    Used as an object-level permission.
    """
    message = 'You can only modify your own job listings.'

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.employer == request.user


class IsJobSeeker(BasePermission):
    """Only job seekers can apply/save jobs."""
    message = 'Only job seekers can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'job_seeker'
        )


class IsEmployer(BasePermission):
    """Only employers can access."""
    message = 'Only employers can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'employer'
        )


class IsAdminUser(BasePermission):
    """Only admins can access."""
    message = 'Only admins can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.role == 'admin'
                or request.user.is_staff
            )
        )