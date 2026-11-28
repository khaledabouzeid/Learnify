from django.test import TestCase
from .models import *
from django.http import JsonResponse

# Create your tests here.
from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import StudentProfile

User = get_user_model()


class StudentProfileTestCase(TestCase):

  def setUp(self):
    self.user1 = User.objects.create_user(
        username="khaled_ahmed",
        first_name="khaled",
        last_name="ahmed",
        email="khaled@gmail.com",
        password="123123",
    )
    self.profile1 = StudentProfile.objects.create(
        user=self.user1,
        education_level="diploma"
    )
    self.instructor = InstructorProfile.objects.create(
        user=self.user1,
        degree="bachelors", 
        specialization="Computer Science"
    )

  def test_user_creation(self):
    user = User.objects.get(email="khaled@gmail.com")
    self.assertEqual(user.first_name, "khaled")
    self.assertEqual(user.last_name, "ahmed")

  def test_studentprofile_creation(self):
    profile = StudentProfile.objects.get(user=self.user1)
    self.assertEqual(profile.user, self.user1)
    self.assertEqual(profile.education_level, "diploma")

  def test_instructorprofile_creation_success(self):
    """test instructo profile"""
    profile = InstructorProfile.objects.get(user=self.user1)
    self.assertEqual(profile.user,self.user1)
    self.assertEqual(profile.specialization,"Computer Science")
    self.assertEqual(InstructorProfile.is_valid_degree(InstructorProfile), False)

