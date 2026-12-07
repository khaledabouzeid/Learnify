from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound, ValidationError
from django.db import transaction

from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    RetrieveUpdateAPIView
)

from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated
)

from .permissions import (
    IsModuleInstructorOrEnrolled,
    IsOwnerOrReadOnly,
    IsProfileObjectOwnerOrReadOnly,
    IsActiveInstructorOrReadOnly,
    IsOwnerInstructor,
    IsCourseInstructorOrEnrolled
    
)

from django.contrib.auth import get_user_model

from .models import (
    Lesson,
    StudentProfile,
    InstructorProfile,
    Track,
    Course,
    Module
)
User = get_user_model()

from .serializers import (
    ModuleSerializer,
    RegisterSerializer,
    UserSerializer,
    StudentProfileSerializer,
    InstructorProfileSerializer,
    TrackSerializer,
    CourseSerializer,
    LessonSerializer
)
# Create your views here.
# ==========================================
# 1. User Profiles
# ==========================================
class RegisterView(CreateAPIView):
    permission_classes = [AllowAny]
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


class UserListView(ListAPIView):
    # choose a propper permission class
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserDetailView(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsOwnerOrReadOnly]
    queryset = User.objects.all()
    serializer_class = UserSerializer


class StudentProfileView(RetrieveUpdateAPIView):
    permission_classes = [IsProfileObjectOwnerOrReadOnly]
    serializer_class = StudentProfileSerializer

    def get_object(self):
        user =get_object_or_404(User, pk=self.request.kwargs["pk"])
        try:
            profile = user.student_profile
        except StudentProfile.DoesNotExist:
            raise NotFound("This user does not have a student profile.")
         # Required: custom get_object() must call this, otherwise
        # has_object_permission is never executed.
        self.check_object_permissions(self.request, profile)
        return profile


class InstructorProfileCreateView(CreateAPIView):
    permission_classes = [IsAuthenticated]
    queryset = InstructorProfile.objects.all()
    serializer_class = InstructorProfileSerializer

    def perform_create(self, serializer):
        if InstructorProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError("This user already has an instructor profile.")
        serializer.save(user=self.request.user)


class InstructorProfileView(RetrieveUpdateAPIView):
    permission_classes = [IsProfileObjectOwnerOrReadOnly]
    serializer_class = InstructorProfileSerializer

    def get_object(self):
        user = get_object_or_404(User, pk=self.kwargs["pk"])
        try:
            profile = user.instructor_profile
        except InstructorProfile.DoesNotExist:
            raise NotFound("This user does not have an instructor profile.")
        self.check_object_permissions(self.request, profile)
        return profile


# ==========================================
# 2. Educational hierarchy
# ==========================================
class TrackListCreateView(ListCreateAPIView):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    permission_classes = [IsActiveInstructorOrReadOnly]

    def perform_create(self, serializer):
        with transaction.atomic():
            track = serializer.save()
            track.instructors.add(self.request.user.instructor_profile)


class TrackDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    permission_classes = [IsOwnerInstructor]


class CourseListCreateView(ListCreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsActiveInstructorOrReadOnly]

    def perform_create(self, serializer):
        with transaction.atomic():
            course = serializer.save()
            course.instructors.add(self.request.user.instructor_profile)


class CourseDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsOwnerInstructor]


class ModuleListCreateView(ListCreateAPIView):
    serializer_class = ModuleSerializer
    permission_classes = [IsModuleInstructorOrEnrolled]

    def get_queryset(self):
        return Module.objects.filter(course_id=self.kwargs["course_id"])

    def perform_create(self, serializer):
        course = get_object_or_404(Course, pk=self.kwargs["course_id"])
        serializer.save(course=course)


class ModuleDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer
    permission_classes = [IsModuleInstructorOrEnrolled]


class LessonListCreateView(ListCreateAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsCourseInstructorOrEnrolled]

    def get_queryset(self):
        return Lesson.objects.filter(module_id=self.kwargs["module_id"])

    def perform_create(self, serializer):
        module = get_object_or_404(Module, pk=self.kwargs["module_id"])
        serializer.save(module=module)


class LessonDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Lesson.objects.select_related("module__course")
    serializer_class = LessonSerializer
    permission_classes = [IsCourseInstructorOrEnrolled]
