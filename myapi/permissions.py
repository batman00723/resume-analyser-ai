from ninja_extra.permissions import BasePermission

class IsAdminOrOwner(BasePermission):
    def has_permission(self, request, controller):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, controller, obj):
        return obj.user == request.user or request.user.is_superuser
    
class IsAdmin(BasePermission):
    def has_permission(self, request, controller):
        return request.user.is_authenticated
    def has_object_permission(self, request, controller, obj):
        return request.user.is_superuser
    