from django.test import TestCase
from .models import *
from django.http import JsonResponse

# Create your tests here.
from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import StudentProfile

User = get_user_model()
from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status




# ------------------------------------------------------------------
# Helpers 
# ------------------------------------------------------------------
def make_user(username):
  return User.objects.create_user(username=username, password="Pass12345!")

def make_student(user, education_level="diploma"):
  StudentProfile.objects.create(user=user, education_level=education_level)
  return user

def make_instructor(user, profile_status=InstructorProfile.Status.APPROVED):
  InstructorProfile.objects.create(user=user, status=profile_status)
  return user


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

class Test_Catalog(APITestCase):
  """setting up profiles and Catalog"""
  def setUp(self):
    # user1
    # (student and instructor (approved))
    self.user1 = make_user("khaled_ahmed")
  
    self.profile1 = make_student(self.user1)
  
    self.instructor = make_instructor(self.user1)

    # user2
    # (instructor (pending))
    self.user2 = make_user("ahmed_khaled")
    self.instructor2 = make_instructor(self.user2, profile_status=InstructorProfile.Status.PENDING)

    # user 3 
    # (student)
    self.user3 = make_user("mohamed_ali")
    self.profile3 = make_student(self.user3)
    

  # test profile creation for all users
  def test_user_creation(self):
    user1 = User.objects.get(username="khaled_ahmed")
    self.assertTrue(User.objects.filter(id=user1.id).exists())

    user2 = User.objects.get(username="ahmed_khaled")
    self.assertTrue(User.objects.filter(id=user2.id).exists())

    user3 = User.objects.get(username="mohamed_ali")
    self.assertTrue(User.objects.filter(id=user3.id).exists())

  
  # ------------------------------------------------------------------
  # 2) Test Track Creation
  # ------------------------------------------------------------------
  def test_track_creation(self):
    """test track creation by an approved instructor"""
    self.client.force_authenticate(user=self.user1)

    postresponse = self.client.post('http://localhost:8000/api/tracks/',
                                      {'title': 'Track 1',
                                        'description': 'Description for Track 1',
                                        'level': 'beginner',
                                        'instructors': [self.instructor.id]
                                        })

    # Authorized 201Created
    self.assertEqual(postresponse.status_code, 201)
    t = Track.objects.get(title="Track 1")
    self.assertEqual(t.title, "Track 1")
    self.assertIn(self.instructor.id, t.instructors.values_list('id', flat=True))


    """test track creation by a pending instructor"""
    self.client.force_authenticate(user=self.user2)
    postresponse = self.client.post('http://localhost:8000/api/tracks/',
                                          {'title': 'Track 2',
                                            'description': 'Description for Track 2',
                                            'level': 'beginner'})
    
    # UnAuthorized 403Forbidden 
    self.assertEqual(postresponse.status_code, 403)


# ------------------------------------------------------------------
# 3) Track detail
# ------------------------------------------------------------------
class CatalogBase(APITestCase):
  """Shared users for every catalog test class."""

  def setUp(self):
    self.user1 = make_user("owner") 
    self.user2 = make_user("other")
    self.user3 = make_user("pending")

    self.owner = make_instructor(self.user1)
    self.other = make_instructor(self.user2)
    self.pending = make_instructor(
        self.user3, InstructorProfile.Status.PENDING
    )
    self.user4 = make_user("student")
    self.student = make_student(self.user4)

  def login(self, user):
    self.client.force_authenticate(user=user)

  def make_track(self, title="Backend", owner=None):
    track = Track.objects.create(title=title)
    track.instructors.add((owner or self.owner).instructor_profile)
    return track

  def make_course(self, title="Django Basics", owner=None, tracks=()):
    course = Course.objects.create(title=title)
    course.instructors.add((owner or self.owner).instructor_profile)
    if tracks:
        course.tracks.set(tracks)
    return course

class TrackDetailTests(CatalogBase):

  def setUp(self):
    super().setUp()
    
    
    self.track = self.make_track()
    self.url = reverse("track-detail", args=[self.track.pk])

  

  def test_anonymous_can_read(self):
    res = self.client.get(self.url)
    self.assertEqual(res.status_code, status.HTTP_200_OK)

  def test_owner_can_patch(self):
    self.login(self.owner)
    res = self.client.patch(self.url, {"title": "New"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_200_OK)
    self.track.refresh_from_db()
    self.assertEqual(self.track.title, "New")

  def test_other_approved_instructor_cannot_patch(self):
    self.login(self.other)
    res = self.client.patch(self.url, {"title": "Hack"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_student_cannot_patch(self):
    self.login(self.student)
    res = self.client.patch(self.url, {"title": "Hack"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_anonymous_cannot_patch(self):
    res = self.client.patch(self.url, {"title": "Hack"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

  def test_rejected_owner_cannot_patch(self):
    profile = self.owner.instructor_profile
    profile.status = InstructorProfile.Status.REJECTED
    profile.save()
    self.login(self.owner)
    res = self.client.patch(self.url, {"title": "X"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_owner_can_delete(self):
    self.login(self.owner)
    res = self.client.delete(self.url)
    self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
    self.assertFalse(Track.objects.filter(pk=self.track.pk).exists())

  def test_other_instructor_cannot_delete(self):
    self.login(self.other)
    res = self.client.delete(self.url)
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
    self.assertTrue(Track.objects.filter(pk=self.track.pk).exists())

  def test_missing_track_returns_404(self):
    res = self.client.get(f"tracks/99999/")
    self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)




# ------------------------------------------------------------------
# 4) Course list + create
# ------------------------------------------------------------------
class CourseListCreateTests(CatalogBase):
  def setUp(self):
    super().setUp()
    self.url = reverse("course-list-create")
    self.track = self.make_track()

  def test_anonymous_can_list(self):
    res = self.client.get(self.url)
    self.assertEqual(res.status_code, status.HTTP_200_OK)

  def test_anonymous_cannot_create(self):
    res = self.client.post(self.url, {"title": "X"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

  def test_student_cannot_create(self):
    self.login(self.student)
    res = self.client.post(self.url, {"title": "X"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_pending_instructor_cannot_create(self):
    self.login(self.pending)
    res = self.client.post(self.url, {"title": "X"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_approved_instructor_creates_course(self):
    self.login(self.owner)
    res = self.client.post(self.url, {"title": "Django"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_201_CREATED)
    ids = [i["id"] for i in res.data["instructors"]]
    self.assertEqual(ids, [self.owner.instructor_profile.id])

  def test_create_with_track_ids_links_both_sides(self):
    self.login(self.owner)
    res = self.client.post(
        self.url,
        {"title": "Django", "track_ids": [self.track.id]},
        format="json",
    )
    self.assertEqual(res.status_code, status.HTTP_201_CREATED)
    self.assertEqual(res.data["tracks"][0]["id"], self.track.id)
    # the other side: the track now lists the course
    track_res = self.client.get(
        reverse("track-detail", args=[self.track.pk])
    )
    self.assertEqual(
        track_res.data["courses"][0]["id"], res.data["id"]
    )

  def test_create_without_tracks_is_allowed(self):
    self.login(self.owner)
    res = self.client.post(self.url, {"title": "Solo"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_201_CREATED)
    self.assertEqual(res.data["tracks"], [])

  def test_unknown_track_id_returns_400(self):
    self.login(self.owner)
    res = self.client.post(
        self.url, {"title": "X", "track_ids": [99999]}, format="json"
    )
    self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

  def test_negative_price_returns_400(self):
    self.login(self.owner)
    res = self.client.post(
        self.url, {"title": "X", "price": "-5"}, format="json"
    )
    self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
    self.assertIn("price", res.data)

  def test_default_price_is_zero(self):
    self.login(self.owner)
    res = self.client.post(self.url, {"title": "Free"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_201_CREATED)
    self.assertEqual(float(res.data["price"]), 0.0)

  def test_instructors_in_payload_are_ignored(self):
    self.login(self.owner)
    res = self.client.post(
        self.url,
        {"title": "X", "instructors": [self.other.instructor_profile.id]},
        format="json",
    )
    self.assertEqual(res.status_code, status.HTTP_201_CREATED)
    ids = [i["id"] for i in res.data["instructors"]]
    self.assertEqual(ids, [self.owner.instructor_profile.id])


# ------------------------------------------------------------------
# 5) Course detail
# ------------------------------------------------------------------
class CourseDetailTests(CatalogBase):
  def setUp(self):
    super().setUp()
    self.track_a = self.make_track("A")
    self.track_b = self.make_track("B")
    self.course = self.make_course(tracks=[self.track_a])
    self.url = reverse("course-detail", args=[self.course.pk])

  def test_anonymous_can_read(self):
    res = self.client.get(self.url)
    self.assertEqual(res.status_code, status.HTTP_200_OK)

  def test_owner_can_patch_title(self):
    self.login(self.owner)
    res = self.client.patch(self.url, {"title": "New"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_200_OK)
    self.assertEqual(res.data["title"], "New")

  def test_patch_track_ids_replaces_links(self):
    self.login(self.owner)
    res = self.client.patch(
        self.url, {"track_ids": [self.track_b.id]}, format="json"
    )
    self.assertEqual(res.status_code, status.HTTP_200_OK)
    self.assertEqual(
        [t["id"] for t in res.data["tracks"]], [self.track_b.id]
    )

  def test_other_approved_instructor_cannot_patch_or_delete(self):
    self.login(self.other)
    patch = self.client.patch(self.url, {"title": "X"}, format="json")
    delete = self.client.delete(self.url)
    self.assertEqual(patch.status_code, status.HTTP_403_FORBIDDEN)
    self.assertEqual(delete.status_code, status.HTTP_403_FORBIDDEN)

  def test_rejected_owner_cannot_patch(self):
    profile = self.owner.instructor_profile
    profile.status = InstructorProfile.Status.REJECTED
    profile.save()
    self.login(self.owner)
    res = self.client.patch(self.url, {"title": "X"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_student_cannot_patch(self):
    self.login(self.student)
    res = self.client.patch(self.url, {"title": "X"}, format="json")
    self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

  def test_owner_can_delete(self):
    self.login(self.owner)
    res = self.client.delete(self.url)
    self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)

