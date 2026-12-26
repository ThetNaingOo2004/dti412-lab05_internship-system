from rest_framework import permissions

class IsStudentOrReadOnly(permissions.BasePermission):
    """
    Allows authenticated users read-only access.
    Students can create, edit, or delete only their own internship requests.
    Lecturers and superusers can approve or reject requests.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        if getattr(view, 'action', None) in ['approve_request', 'reject_request']:
            return (
                request.user.is_superuser
                or request.user.groups.filter(name='Lecturer').exists()
            )
        return True

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if getattr(view, 'action', None) in ['approve_request', 'reject_request']:
            return (
                request.user.is_superuser
                or request.user.groups.filter(name='Lecturer').exists()
            )
        return obj.student.user == request.user or request.user.is_superuser