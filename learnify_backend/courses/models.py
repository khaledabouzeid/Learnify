from django.db import models
from django.contrib.auth.models import  AbstractUser

from django.core.exceptions import ValidationError
from django.utils import timezone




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
    class EducationLevel(models.TextChoices):
        HIGH_SCHOOL = "high_school", "High School"
        DIPLOMA = "diploma", "Diploma"
        BACHELORS = "bachelors", "Bachelor's"
        MASTERS = "masters", "Master's"
        PHD = "phd", "PhD"
        OTHER = "other", "Other"

    education_level = models.CharField(
        max_length=20,
        choices=EducationLevel.choices,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "student profile"


    def __str__(self):
        return f"Student:{self.user.username}"

class InstructorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='instructor_profile')
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    class Degree(models.TextChoices):
        BACHELORS = "bachelors", "Bachelor's"
        MASTERS = "masters", "Master's"
        PHD = "phd", "PhD"

    degree = models.CharField(
        max_length=20,
        choices=Degree.choices,
        blank=True,
    )
    specialization = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Instructor:{self.user.username}"

    def is_valid_degree(self):
        return self.degree in (self.Degree.MASTERS, self.Degree.PHD)


    class Meta:
        verbose_name = "instructor profile"

# ==========================================
# 2. (Educational Hierarchy)
# ==========================================
class Track(models.Model):
    title = models.CharField(max_length=200)
    icon = models.ImageField(upload_to='tracks/icons/',blank=True)
    class Levels(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
    level = models.CharField(max_length=20, choices = Levels.choices, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    instructors = models.ManyToManyField(InstructorProfile, related_name="tracks")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Educational Track"

class Course(models.Model):
    title = models.CharField(max_length=200)
    icon = models.ImageField(upload_to='courses/covers/',blank=True)
    class Levels(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
    level = models.CharField(max_length=20, choices = Levels.choices, blank=True)    
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # العلاقات
    tracks = models.ManyToManyField(Track, related_name="courses", blank=True)
    instructors = models.ManyToManyField(InstructorProfile, related_name="courses")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    @property
    def is_free(self):
        return self.price == 0
    class Meta:
        verbose_name = "course"

class Module(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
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
    content = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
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

    def progress(self):
        total = Lesson.objects.filter(module__course_id=self.course_id).count()
        done = self.lesson_progress.filter(is_finished=True).count()
        percent = round(done / total * 100) if total else 0
        return {"total": total, "done": done, "percent": percent}

    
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
    completed_at = models.DateTimeField(blank=True, null=True)

    def clean(self):
        if self.lesson.module.course_id != self.enrollment.course_id:
            raise ValidationError("Lesson does not belong to the enrolled course.")

    def save(self, *args, **kwargs):
        if self.is_finished and self.completed_at is None:
            self.completed_at = timezone.now()
        elif not self.is_finished:
            self.completed_at = None
        super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "lesson"],
                name="unique_lesson_progress"
            )
        ]