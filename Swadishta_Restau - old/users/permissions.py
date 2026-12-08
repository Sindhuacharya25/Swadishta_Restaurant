from rest_framework.permissions import BasePermission


class IsManager(BasePermission):
    """Only users with role = manager can access"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'manager'
        )


class IsStaffMember(BasePermission):
    """Only users with role = staff can access"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'staff'
        )


class IsManagerOrStaff(BasePermission):
    """Both manager and staff can access"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in ['manager', 'staff']
        )


class IsCustomer(BasePermission):
    """Only customers can access"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'customer'
        )