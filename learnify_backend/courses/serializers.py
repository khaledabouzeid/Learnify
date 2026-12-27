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
class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'avatar', 'bio')


class StudentSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = ('id','education_level')


class InstructorSimpleSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer()

    class Meta:
        model = InstructorProfile
        fields = ('id','user', 'status', 'degree', 'specialization', 'created_at' )


class UserSerializer(serializers.ModelSerializer):
    student_profile = StudentSimpleSerializer(read_only=True)
    instructor_profile = InstructorSimpleSerializer(read_only=True)


    class Meta:
        model = User
        fields = ('id', 'username', 'email','first_name', 'last_name', 'avatar', 
                  'bio', 'phone_number', 'student_profile', 'instructor_profile')
        
    def validate_email(self, value):
        qs = User.objects.filter(email__iexact=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if value and qs.exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    # def validate_avatar(self, value):
    #     # حد أقصى 2 ميجابايت للصورة الشخصية
    #     if value and value.size > 2 * 1024 * 1024:
    #         raise serializers.ValidationError("Image size must be 2MB or less.")
    #     return value


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = ('id', 'user', 'education_level', 'created_at')
        read_only_fields = ('created_at',)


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
        if value and User.objects.filter(email__iexact=value).exists():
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


# ==========================================
# 2. Educational hierarchy
# ==========================================
class CourseSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ('id', 'title', 'icon', 'level', 'price')


class TrackSerializer(serializers.ModelSerializer):
    courses = CourseSimpleSerializer(read_only=True, many=True)
    instructors = InstructorSimpleSerializer(read_only=True, many=True)

    class Meta:
        model = Track
        fields = (
            'id', 'title', 'icon', 'level',
            'description', 'created_at', 'courses', 'instructors'
        )
        read_only_fields = ['created_at']


class TrackSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Track
        fields = ('id', 'title', 'icon', 'level', 'description', 'created_at')


class ModuleSimpleSerializer(serializers.ModelSerializer):
    """Public outline of a module: no lessons, no content."""
    class Meta:
        model = Module
        fields = ("id", "title", "order")


class CourseSerializer(serializers.ModelSerializer):
    #read : full track info
    tracks = TrackSimpleSerializer(read_only=True, many=True)
    #write : list of track ids
    track_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Track.objects.all(),
        write_only=True,
        source='tracks',
        required=False
    )
    instructors = InstructorSimpleSerializer(many=True, read_only=True)
    modules = ModuleSimpleSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ('id', 'title', 'icon', 'level', 'description', 
                  'price','track_ids', 'tracks', 'instructors', 'modules',
                    'created_at')
        read_only_fields = ("created_at",)

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price must be a non-negative value.")
        return value

    def validate_icon(self, value):
        # حد أقصى 2 ميجابايت لصورة الكورس
        if value and value.size > 2 * 1024 * 1024:
            raise serializers.ValidationError("Image size must be 2MB or less.")
        return value


class LessonSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ('id', 'title', 'order', 'created_at')
        read_only_fields = ("created_at",)


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSimpleSerializer(many=True, read_only=True)
    class Meta:
        model = Module
        fields = ('id', 'title', 'description', 'course', 'lessons', 'order', 'created_at')
        read_only_fields = ("created_at","course")

    def validate_order(self, value):
        if value is None:
            return value
        if self.instance is not None:
            course_id = self.instance.course_id
        else:
            course_id = self.context["view"].kwargs["course_id"]
        qs = Module.objects.filter(course_id=course_id, order=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This order is already used in this course.")
        return value


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "title", "content", "video_url", "order", "module", "created_at")
        read_only_fields = ("module", "created_at")

    def validate_order(self, value):
        """Return a clean 400 instead of an IntegrityError (500) on duplicate order."""
        if value is None:
            return value
        if self.instance is not None:
            module_id = self.instance.module_id
        else:
            module_id = self.context["view"].kwargs["module_id"]
        qs = Lesson.objects.filter(module_id=module_id, order=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This order is already used in this module.")
        return value


# ==========================================
#3. Enrollment & Progress
# ==========================================
class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSimpleSerializer(read_only=True)
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = ("id", "course", "enrolled_at", "progress")
        read_only_fields = fields

    def get_progress(self, obj):
        return obj.progress()


class LessonProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = ("id", "lesson", "is_finished", "completed_at")
        read_only_fields = fields