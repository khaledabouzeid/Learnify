from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    StudentProfile,
    InstructorProfile,
    Track,
    Course,
    Module,
    Lesson,
    Enrollment,
    LessonProgress
)
User = get_user_model()

# ==========================================
# 1.(User Profiles)
# ==========================================
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email','first_name', 'last_name', 'avatar', 'bio', 'phone_number', 'student_profile')
