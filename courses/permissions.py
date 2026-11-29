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
def get_approved_instructor(user):
    """Return the user's approved InstructorProfile, or None."""
    if not user.is_authenticated:
        return None
    # getattr works with reverse OneToOne: RelatedObjectDoesNotExist
    # inherits from AttributeError, so the default None is returned.
    profile = getattr(user, "instructor_profile", None)
    if profile and profile.status == InstructorProfile.Status.APPROVED:
        return profile
    return None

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


# ==========================================
# 2. Tracks & courses
# ==========================================
class IsActiveInstructorOrReadOnly(permissions.BasePermission):
    """List/create: read for everyone, create for approved instructors only."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return get_approved_instructor(request.user) is not None


class IsOwnerInstructor(permissions.BasePermission):
    """Track detail: read for everyone, write for an approved instructor of the track."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        profile = get_approved_instructor(request.user)
        return profile is not None and obj.instructors.filter(pk=profile.pk).exists()