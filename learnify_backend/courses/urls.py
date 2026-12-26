from django.urls import path

from . import views

urlpatterns = [
    # Auth & users
    path("register/", views.RegisterView.as_view(), name="register"),
    path("users/", views.UserListView.as_view(), name="user-list"),
    path("users/me/", views.MeView.as_view(), name="user-me"),
    path("users/<int:pk>/", views.UserDetailView.as_view(), name="user-detail"),
    path("users/<int:pk>/studentprofile/", views.StudentProfileView.as_view(), name="studentprofile-detail"),
    path("users/<int:pk>/instructorprofile/", views.InstructorProfileView.as_view(), name="instructorprofile-detail"),
    path("instructor-profile/", views.InstructorProfileCreateView.as_view(), name="instructorprofile-create"),

    #Tracks & Courses
    path("tracks/", views.TrackListCreateView.as_view(), name="track-list-create"),
    path("tracks/<int:pk>/", views.TrackDetailView.as_view(), name="track-detail"),
    path("courses/", views.CourseListCreateView.as_view(), name="course-list-create"),
    path("courses/<int:pk>/", views.CourseDetailView.as_view(), name="course-detail"), 

    # Modules & lessons
    path("courses/<int:course_id>/modules/", views.ModuleListCreateView.as_view(), name="module-list-create"),
    path("modules/<int:pk>/", views.ModuleDetailView.as_view(), name="module-detail"),
    path("modules/<int:module_id>/lessons/", views.LessonListCreateView.as_view(), name="lesson-list-create"),
    path("lessons/<int:pk>/", views.LessonDetailView.as_view(), name="lesson-detail"),   
    
    # Enrollment & progress
    path("courses/<int:course_id>/enroll/", views.EnrollView.as_view(), name="course-enroll"),
    path("courses/<int:course_id>/progress/", views.CourseProgressView.as_view(), name="course-progress"),
    path("courses/<int:course_id>/completed-lessons/", views.CompletedLessonsView.as_view(), name="course-completed-lessons"),
    path("lessons/<int:lesson_id>/progress/", views.CompleteLessonView.as_view(), name="lesson-progress"),
    path("my-courses/", views.MyCoursesView.as_view(), name="my-courses"),
    # TODO: lessons/<int:lesson_id>/comments/ once a lesson-comments view exists

]