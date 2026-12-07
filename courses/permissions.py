from rest_framework import permissions
from django.contrib.auth import get_user_model

from django.shortcuts import get_object_or_404


User = get_user_model()
from .models import (
    Enrollment,
    Module,
    StudentProfile,
    InstructorProfile,
    Course,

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


def is_course_instructor(user, course):
    """True if the user is an approved instructor linked to this course."""
    profile = get_approved_instructor(user)
    return profile is not None and course.instructors.filter(pk=profile.pk).exists()


def is_enrolled(user, course):
    return user.is_authenticated and Enrollment.objects.filter(
        user=user, course=course
    ).exists()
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


# ==========================================
# 3. Modules & lessons
# ==========================================
class IsModuleInstructorOrEnrolled(permissions.BasePermission):
    """
    Module list/create (URL has course_id).
    Read: enrolled student or course instructor. Write: course instructor.
    """

    def _allowed(self, request, course):
        if request.method in permissions.SAFE_METHODS:
            return is_enrolled(request.user, course) or is_course_instructor(
                request.user, course
            )
        return is_course_instructor(request.user, course)

    # List / create: no object yet, so check against the course in the URL
    def has_permission(self, request, view):
        if "course_id" in view.kwargs:
            course = get_object_or_404(Course, pk=view.kwargs["course_id"])
            return self._allowed(request, course)
        # Detail: the real check happens in has_object_permission
        return request.user.is_authenticated

    # def has_permission(self, request, view):
    #     course = get_object_or_404(Course, pk=view.kwargs["course_id"])
    #     if request.method in permissions.SAFE_METHODS:
    #         return is_enrolled(request.user, course) or is_course_instructor(
    #             request.user, course
    #         )
    #     return is_course_instructor(request.user, course)
    # def has_object_permission(self, request, view, obj):
    #     course = obj.course
    #     if request.method in permissions.SAFE_METHODS:
    #         return is_enrolled(request.user, course) or is_course_instructor(
    #             request.user, course
    #         )
    #     return is_course_instructor(request.user, course)
    def has_object_permission(self, request, view, obj):
        return self._allowed(request, obj.course)


# class IsApprovedCourseInstructor(permissions.BasePermission):
#     """
#     Module detail.
#     Read: enrolled student or course instructor. Write: course instructor.
#     """

#     def has_permission(self, request, view):
#         return request.user.is_authenticated

#     def has_object_permission(self, request, view, obj):
#         course = obj.course
#         if request.method in permissions.SAFE_METHODS:
#             return is_enrolled(request.user, course) or is_course_instructor(
#                 request.user, course
#             )
#         return is_course_instructor(request.user, course)


class IsCourseInstructorOrEnrolled(permissions.BasePermission):
    """
    Lessons (list/create via module_id, detail via pk).
    Read: enrolled student or course instructor. Write: course instructor.
    """

    def _allowed(self, request, course):
        if request.method in permissions.SAFE_METHODS:
            return is_enrolled(request.user, course) or is_course_instructor(
                request.user, course
            )
        return is_course_instructor(request.user, course)

    # List / create (no object yet)
    def has_permission(self, request, view):
        if "module_id" in view.kwargs:
            module = get_object_or_404(
                Module.objects.select_related("course"), pk=view.kwargs["module_id"]
            )
            return self._allowed(request, module.course)
        # Detail: the real check happens in has_object_permission
        return request.user.is_authenticated

    # Detail
    def has_object_permission(self, request, view, obj):
        return self._allowed(request, obj.module.course)