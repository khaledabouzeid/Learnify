from rest_framework import permissions
from django.contrib.auth import get_user_model

User = get_user_model()
from .models import (
    StudentProfile,
    InstructorProfile

)




# ======================================================================
# Helpers
# ======================================================================



# ======================================================================
# 1. User Profiles
# ======================================================================
class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, obj, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj == request.user


class IsProfileObjectOwnerOrReadOnly(permissions.BasePermission):
    """Profile objects (have .user): read for authenticated, write for owner."""
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, obj, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user