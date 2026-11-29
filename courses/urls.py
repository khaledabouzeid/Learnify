from django.urls import path

from . import views

urlpatterns = [
    # Auth & users
    path("register/", views.RegisterView.as_view(), name="register"),
    path("users/", views.UserListView.as_view(), name="user-list"),
    path("users/<int:pk>/", views.UserDetailView.as_view(), name="user-detail"),
    path("users/<int:pk>/studentprofile/", views.StudentProfileView.as_view(), name="studentprofile-detail"),
    path("users/<int:pk>/instructorprofile/", views.InstructorProfileView.as_view(), name="instructorprofile-detail"),
    path("instructor-profile/", views.InstructorProfileCreateView.as_view(), name="instructorprofile-create"),

    #Tracks & Courses
    path("tracks/", views.TrackListCreateView.as_view(), name="track-list-create"),
    path("tracks/<int:pk>/", views.TrackDetailView.as_view(), name="track-detail"),
    path("courses/", views.CourseListCreateView.as_view(), name="course-list-create"),
    path("courses/<int:pk>/", views.CourseDetailView.as_view(), name="course-detail"),    
    # TODO: lessons/<int:lesson_id>/comments/ once a lesson-comments view exists

]