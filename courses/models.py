from django.db import models
from django.contrib.auth.models import  AbstractUser


# Create your models here.


# ==========================================
# 1.(User Profiles)
# ==========================================
class User(AbstractUser):
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    bio = models.TextField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    education_level = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Student:{self.user.username}"

    class Meta:
        verbose_name = "student profile"

class InstructorProfile(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='instructor_profile')
    degree = models.CharField(max_length=100, null=True, blank=True)
    specialization = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Instructor:{self.user.username}"

    class Meta:
        verbose_name = "instructor profile"


# ==========================================
# 2. (Educational Hierarchy)
# ==========================================
class Track(models.Model):
    title = models.CharField(max_length=200)
    icon = models.ImageField(upload_to='tracks/icons/', null=True, blank=True)
    level = models.CharField(max_length=50)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Educational Track"

class Course(models.Model):
    title = models.CharField(max_length=200)
    icon = models.ImageField(upload_to='courses/covers/', null=True, blank=True)
    level = models.CharField(max_length=50)
    description = models.TextField(null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # العلاقات
    tracks = models.ManyToManyField(Track, related_name="courses")
    Instructors = models.ManyToManyField(InstructorProfile, related_name="courses")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "course"

class Module(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    order = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(
                fields=["course", "order"],
                name="unique_module_order_per_course"
            )
        ]
        verbose_name = "Module"

    def save(self, *args, **kwargs):
        if self.order is None:
            last_module = (
                Module.objects.filter(course_id=self.course_id)
                .order_by("-order")
                .first()
            )
            self.order = last_module.order + 1 if last_module else 1
        super().save(*args, **kwargs)



    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Lesson(models.Model):
    title = models.CharField(max_length=200)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    content = models.TextField(null=True, blank=True)
    video_url = models.URLField(null=True, blank=True)
    order = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["module", "order"],
                name="unique_lesson_order_per_module"
            )
        ]

    def save(self, *args, **kwargs):
        if self.order is None:
            last_lesson = (
                Lesson.objects.filter(module_id=self.module_id)
                .order_by("-order")
                .first()
            )
            self.order = last_lesson.order + 1 if last_lesson else 1
        super().save(*args, **kwargs)



    def __str__(self):
        return f"{self.module.title} - {self.title}"


# ==========================================
# 3.(Enrollment & Progress)
# ==========================================
class Enrollment(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "course"],
                name="unique_user_course_enrollment"
            )
        ]
    def __str__(self):
        return f"{self.user.username} - {self.course.title}"

class LessonProgress(models.Model):
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="lesson_progress"
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="progress_records"
    )
    is_finished = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "lesson"],
                name="unique_lesson_progress"
            )
        ]