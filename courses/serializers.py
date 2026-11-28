from rest_framework import serializers
from django.contrib.auth import get_user_model

from django.contrib.auth.password_validation import validate_password
from django.db import transaction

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
class StudentSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = ('id','education_level')


class InstructorSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstructorProfile
        fields = ('id','status', 'degree', 'specialization', 'created_at' )


class UserSerializer(serializers.ModelSerializer):
    student_profile = StudentSimpleSerializer(read_only=True)
    instructor_profile = InstructorSimpleSerializer(read_only=True)


    class Meta:
        model = User
        fields = ('id', 'username', 'email','first_name', 'last_name', 'avatar', 
                  'bio', 'phone_number', 'student_profile', 'instructor_profile')


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = ('id', 'user', 'education_level', 'created_at')
        read_only_fields = ('created_at')


class InstructorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = InstructorProfile
        fields = ('id', 'user', 'status', 'degree', 'specialization', 'created_at')
        read_only_fields = ('user', 'status', 'created_at')


class RegisterSerializer(serializers.ModelSerializer):
    student_profile = StudentSimpleSerializer(read_only=True)

    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password]
    )
    education_level = serializers.ChoiceField(
        choices = StudentProfile.EducationLevel.choices,
        allow_blank = True,
        write_only = True,
        required=False
    )

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password',
                  'first_name', 'last_name', 'avatar',
                  'bio', 'phone_number', 'education_level',
                  'student_profile')
        
    def validate_email(self, value):
        # AbstractUser.email is not unique by default
        if value and User.objects.filter(email__iexact=value).exist():
            raise serializers.ValidationError("A user with this email already exists.")
        return value 

    def create(self, validated_data):
        education_level=validated_data.pop("education_level","")
        password=validated_data.pop("password")
        #All or none
        with transaction.atomic():
            user=User.objects.create_user(password=password, **validated_data)
            StudentProfile.objects.create(user=user, education_level=education_level)
        return user
