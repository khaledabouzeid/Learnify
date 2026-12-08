from django.contrib import admin
from .models import (
    User,
    StudentProfile,
    InstructorProfile,
    Track,
    Course,
    Module,
    Lesson,
    Enrollment,
    LessonProgress
)

# Register your models here.
admin.site.register(User)
admin.site.register(StudentProfile)
admin.site.register(InstructorProfile)
admin.site.register(Track)
admin.site.register(Course)
admin.site.register(Module)
admin.site.register(Lesson)
admin.site.register(Enrollment)
admin.site.register(LessonProgress)