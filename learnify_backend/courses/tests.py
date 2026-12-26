from django.test import TestCase
from .models import *
from django.http import JsonResponse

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
    self.assertEqual(profile.is_valid_degree(), False)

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
    url = reverse("track-detail", args=[99999])
    res = self.client.get(url)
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


"""
Content tests: Module and Lesson endpoints.

Endpoints covered (names from mvp/urls.py):
  module-list-create  -> /api/courses/<course_id>/modules/
  module-detail       -> /api/modules/<pk>/
  lesson-list-create  -> /api/modules/<module_id>/lessons/
  lesson-detail       -> /api/lessons/<pk>/

Permission rule used everywhere in this part:
  read  = enrolled student OR approved instructor of the course
  write = approved instructor of the course only
"""
from django.db import connection
from django.test.utils import CaptureQueriesContext

OK = status.HTTP_200_OK
CREATED = status.HTTP_201_CREATED
NO_CONTENT = status.HTTP_204_NO_CONTENT
BAD = status.HTTP_400_BAD_REQUEST
UNAUTH = status.HTTP_401_UNAUTHORIZED
FORBIDDEN = status.HTTP_403_FORBIDDEN
NOT_FOUND = status.HTTP_404_NOT_FOUND


class ContentBase(APITestCase):
    """
    Course A (owner's):  module A1 (order 1) -> lesson A1L1 (order 1)
    Course B (other's):  module B1 (order 1) -> lesson B1L1 (order 1)

    owner     approved instructor of course A
    other     approved instructor, but only of course B
    pending   PENDING instructor that is linked to course A
    student   enrolled in course A
    outsider  authenticated student, not enrolled anywhere
    """

    def setUp(self):
        self.user1 = make_user("owner")
        self.user2 = make_user("other")
        self.user3 = make_user("pending")
        self.user4 = make_user("student")
        self.outsider = make_user("outsider")

        self.owner = make_instructor(self.user1)
        self.other = make_instructor(self.user2)
        self.pending = make_instructor(
            self.user3, InstructorProfile.Status.PENDING
        )

        self.student = make_student(self.user4)

        self.course_a = Course.objects.create(title="Course A")
        self.course_a.instructors.add(
            self.owner.instructor_profile, self.pending.instructor_profile
        )
        self.course_b = Course.objects.create(title="Course B")
        self.course_b.instructors.add(self.other.instructor_profile)

        Enrollment.objects.create(user=self.student, course=self.course_a)

        self.module_a = Module.objects.create(
            course=self.course_a, title="A1", order=1
        )
        self.lesson_a = Lesson.objects.create(
            module=self.module_a, title="A1L1", content="PAID-A", order=1
        )
        self.module_b = Module.objects.create(
            course=self.course_b, title="B1", order=1
        )
        self.lesson_b = Lesson.objects.create(
            module=self.module_b, title="B1L1", content="PAID-B", order=1
        )

    def call(self, user, method, url, data=None):
        """Authenticate as `user` (None = anonymous) and send the request."""
        self.client.force_authenticate(user=user)
        return getattr(self.client, method)(url, data, format="json")

    def assert_matrix(self, method, url, expected, data=None):
        """expected: list of (user, status). One subTest per user."""
        for user, code in expected:
            name = user.username if user else "anonymous"
            with self.subTest(user=name, method=method):
                res = self.call(user, method, url, data)
                self.assertEqual(res.status_code, code)


# ------------------------------------------------------------------
# 1) Module list + create
# ------------------------------------------------------------------
class ModuleListTests(ContentBase):
    def setUp(self):
        super().setUp()
        self.url = reverse("module-list-create", args=[self.course_a.pk])

    def test_who_can_list(self):
        self.assert_matrix("get", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.other, FORBIDDEN),      # instructor of another course
            (self.pending, FORBIDDEN),    # linked but not approved
            (self.student, OK),           # enrolled
            (self.owner, OK),
        ])

    def test_missing_course_returns_404(self):
        url = reverse("module-list-create", args=[99999])
        res = self.call(self.owner, "get", url)
        self.assertEqual(res.status_code, NOT_FOUND)

    def test_list_contains_only_this_courses_modules(self):
        res = self.call(self.owner, "get", self.url)
        titles = [m["title"] for m in res.data]
        self.assertEqual(titles, ["A1"])

    def test_list_is_ordered_by_order(self):
        Module.objects.create(course=self.course_a, title="A3", order=3)
        Module.objects.create(course=self.course_a, title="A2", order=2)
        res = self.call(self.owner, "get", self.url)
        self.assertEqual([m["order"] for m in res.data], [1, 2, 3])

    def test_enrolled_student_sees_nested_lessons(self):
        res = self.call(self.student, "get", self.url)
        self.assertEqual(res.data[0]["lessons"][0]["title"], "A1L1")


class ModuleCreateTests(ContentBase):
    def setUp(self):
        super().setUp()
        self.url = reverse("module-list-create", args=[self.course_a.pk])

    def test_who_can_create(self):
        self.assert_matrix("post", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.student, FORBIDDEN),    # enrolled students read only
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
        ], data={"title": "X"})
        self.assertEqual(Module.objects.filter(course=self.course_a).count(), 1)

    def test_owner_creates_module(self):
        res = self.call(self.owner, "post", self.url, {"title": "New"})
        self.assertEqual(res.status_code, CREATED)
        self.assertEqual(res.data["course"], self.course_a.pk)
        self.assertEqual(res.data["lessons"], [])

    def test_order_is_auto_assigned_after_last(self):
        res = self.call(self.owner, "post", self.url, {"title": "Second"})
        self.assertEqual(res.data["order"], 2)

    def test_order_auto_assign_follows_highest_order(self):
        Module.objects.create(course=self.course_a, title="A5", order=5)
        res = self.call(self.owner, "post", self.url, {"title": "Next"})
        self.assertEqual(res.data["order"], 6)

    def test_first_module_gets_order_one(self):
        empty = Course.objects.create(title="Empty")
        empty.instructors.add(self.owner.instructor_profile)
        url = reverse("module-list-create", args=[empty.pk])
        res = self.call(self.owner, "post", url, {"title": "First"})
        self.assertEqual(res.data["order"], 1)

    def test_duplicate_order_returns_400(self):
        res = self.call(
            self.owner, "post", self.url, {"title": "Dup", "order": 1}
        )
        self.assertEqual(res.status_code, BAD)
        self.assertIn("order", res.data)

    def test_same_order_in_another_course_is_allowed(self):
        other_course = Course.objects.create(title="C")
        other_course.instructors.add(self.owner.instructor_profile)
        url = reverse("module-list-create", args=[other_course.pk])
        res = self.call(self.owner, "post", url, {"title": "M", "order": 1})
        self.assertEqual(res.status_code, CREATED)

    def test_negative_order_returns_400(self):
        res = self.call(
            self.owner, "post", self.url, {"title": "Neg", "order": -1}
        )
        self.assertEqual(res.status_code, BAD)

    def test_missing_title_returns_400(self):
        res = self.call(self.owner, "post", self.url, {"description": "x"})
        self.assertEqual(res.status_code, BAD)
        self.assertIn("title", res.data)

    def test_course_in_payload_is_ignored(self):
        res = self.call(
            self.owner, "post", self.url,
            {"title": "Sneaky", "course": self.course_b.pk},
        )
        self.assertEqual(res.status_code, CREATED)
        self.assertEqual(res.data["course"], self.course_a.pk)


# ------------------------------------------------------------------
# 2) Module detail
# ------------------------------------------------------------------
class ModuleDetailTests(ContentBase):
    def setUp(self):
        super().setUp()
        self.url = reverse("module-detail", args=[self.module_a.pk])

    def test_who_can_read(self):
        self.assert_matrix("get", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
            (self.student, OK),
            (self.owner, OK),
        ])

    def test_who_can_patch(self):
        self.assert_matrix("patch", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.student, FORBIDDEN),
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
            (self.owner, OK),
        ], data={"title": "Changed"})

    def test_owner_patch_changes_title(self):
        self.call(self.owner, "patch", self.url, {"title": "Changed"})
        self.module_a.refresh_from_db()
        self.assertEqual(self.module_a.title, "Changed")

    def test_rejected_owner_cannot_patch(self):
        profile = self.owner.instructor_profile
        profile.status = InstructorProfile.Status.REJECTED
        profile.save()
        res = self.call(self.owner, "patch", self.url, {"title": "X"})
        self.assertEqual(res.status_code, FORBIDDEN)

    def test_patch_to_duplicate_order_returns_400(self):
        Module.objects.create(course=self.course_a, title="A2", order=2)
        res = self.call(self.owner, "patch", self.url, {"order": 2})
        self.assertEqual(res.status_code, BAD)

    def test_patch_keeping_own_order_is_allowed(self):
        # validate_order must exclude the instance itself
        res = self.call(self.owner, "patch", self.url, {"order": 1})
        self.assertEqual(res.status_code, OK)

    def test_course_cannot_be_changed_via_patch(self):
        self.call(self.owner, "patch", self.url, {"course": self.course_b.pk})
        self.module_a.refresh_from_db()
        self.assertEqual(self.module_a.course_id, self.course_a.pk)

    def test_who_can_delete(self):
        self.assert_matrix("delete", self.url, [
            (None, UNAUTH),
            (self.student, FORBIDDEN),
            (self.other, FORBIDDEN),
        ])
        self.assertTrue(Module.objects.filter(pk=self.module_a.pk).exists())

    def test_owner_delete_cascades_to_lessons(self):
        res = self.call(self.owner, "delete", self.url)
        self.assertEqual(res.status_code, NO_CONTENT)
        self.assertFalse(Lesson.objects.filter(pk=self.lesson_a.pk).exists())

    def test_missing_module_returns_404(self):
        url = reverse("module-detail", args=[99999])
        res = self.call(self.owner, "get", url)
        self.assertEqual(res.status_code, NOT_FOUND)


# ------------------------------------------------------------------
# 3) Lesson list + create
# ------------------------------------------------------------------
class LessonListTests(ContentBase):
    def setUp(self):
        super().setUp()
        self.url = reverse("lesson-list-create", args=[self.module_a.pk])

    def test_who_can_list(self):
        self.assert_matrix("get", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
            (self.student, OK),
            (self.owner, OK),
        ])

    def test_missing_module_returns_404(self):
        url = reverse("lesson-list-create", args=[99999])
        res = self.call(self.owner, "get", url)
        self.assertEqual(res.status_code, NOT_FOUND)

    def test_list_contains_only_this_modules_lessons(self):
        res = self.call(self.student, "get", self.url)
        self.assertEqual([l["title"] for l in res.data], ["A1L1"])

    def test_list_is_ordered_by_order(self):
        Lesson.objects.create(module=self.module_a, title="L3", order=3)
        Lesson.objects.create(module=self.module_a, title="L2", order=2)
        res = self.call(self.owner, "get", self.url)
        self.assertEqual([l["order"] for l in res.data], [1, 2, 3])


class LessonCreateTests(ContentBase):
    def setUp(self):
        super().setUp()
        self.url = reverse("lesson-list-create", args=[self.module_a.pk])

    def test_who_can_create(self):
        self.assert_matrix("post", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.student, FORBIDDEN),
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
        ], data={"title": "X"})
        self.assertEqual(Lesson.objects.filter(module=self.module_a).count(), 1)

    def test_owner_creates_lesson(self):
        res = self.call(
            self.owner, "post", self.url,
            {"title": "New", "content": "text", "video_url": "https://x.com/v"},
        )
        self.assertEqual(res.status_code, CREATED)
        self.assertEqual(res.data["module"], self.module_a.pk)

    def test_order_is_auto_assigned_after_last(self):
        res = self.call(self.owner, "post", self.url, {"title": "Second"})
        self.assertEqual(res.data["order"], 2)

    def test_duplicate_order_returns_400(self):
        res = self.call(
            self.owner, "post", self.url, {"title": "Dup", "order": 1}
        )
        self.assertEqual(res.status_code, BAD)
        self.assertIn("order", res.data)

    def test_same_order_in_another_module_is_allowed(self):
        module2 = Module.objects.create(course=self.course_a, title="A2")
        url = reverse("lesson-list-create", args=[module2.pk])
        res = self.call(self.owner, "post", url, {"title": "L", "order": 1})
        self.assertEqual(res.status_code, CREATED)

    def test_invalid_video_url_returns_400(self):
        res = self.call(
            self.owner, "post", self.url,
            {"title": "Bad", "video_url": "not-a-url"},
        )
        self.assertEqual(res.status_code, BAD)
        self.assertIn("video_url", res.data)

    def test_missing_title_returns_400(self):
        res = self.call(self.owner, "post", self.url, {"content": "x"})
        self.assertEqual(res.status_code, BAD)

    def test_module_in_payload_is_ignored(self):
        res = self.call(
            self.owner, "post", self.url,
            {"title": "Sneaky", "module": self.module_b.pk},
        )
        self.assertEqual(res.status_code, CREATED)
        self.assertEqual(res.data["module"], self.module_a.pk)


# ------------------------------------------------------------------
# 4) Lesson detail
# ------------------------------------------------------------------
class LessonDetailTests(ContentBase):
    def setUp(self):
        super().setUp()
        self.url = reverse("lesson-detail", args=[self.lesson_a.pk])

    def test_who_can_read(self):
        self.assert_matrix("get", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
            (self.student, OK),
            (self.owner, OK),
        ])

    def test_who_can_patch(self):
        self.assert_matrix("patch", self.url, [
            (None, UNAUTH),
            (self.outsider, FORBIDDEN),
            (self.student, FORBIDDEN),
            (self.other, FORBIDDEN),
            (self.pending, FORBIDDEN),
            (self.owner, OK),
        ], data={"title": "Changed"})

    def test_rejected_owner_cannot_patch(self):
        profile = self.owner.instructor_profile
        profile.status = InstructorProfile.Status.REJECTED
        profile.save()
        res = self.call(self.owner, "patch", self.url, {"title": "X"})
        self.assertEqual(res.status_code, FORBIDDEN)

    def test_patch_to_duplicate_order_returns_400(self):
        Lesson.objects.create(module=self.module_a, title="L2", order=2)
        res = self.call(self.owner, "patch", self.url, {"order": 2})
        self.assertEqual(res.status_code, BAD)

    def test_patch_keeping_own_order_is_allowed(self):
        res = self.call(self.owner, "patch", self.url, {"order": 1})
        self.assertEqual(res.status_code, OK)

    def test_module_cannot_be_changed_via_patch(self):
        self.call(self.owner, "patch", self.url, {"module": self.module_b.pk})
        self.lesson_a.refresh_from_db()
        self.assertEqual(self.lesson_a.module_id, self.module_a.pk)

    def test_who_can_delete(self):
        self.assert_matrix("delete", self.url, [
            (None, UNAUTH),
            (self.student, FORBIDDEN),
            (self.other, FORBIDDEN),
        ])
        self.assertTrue(Lesson.objects.filter(pk=self.lesson_a.pk).exists())

    def test_owner_can_delete(self):
        res = self.call(self.owner, "delete", self.url)
        self.assertEqual(res.status_code, NO_CONTENT)

    def test_missing_lesson_returns_404(self):
        url = reverse("lesson-detail", args=[99999])
        res = self.call(self.owner, "get", url)
        self.assertEqual(res.status_code, NOT_FOUND)


# ------------------------------------------------------------------
# 5) Isolation between courses (the most important group)
# ------------------------------------------------------------------
class CourseIsolationTests(ContentBase):
    """Being allowed in course A must never open course B."""

    def test_enrolled_student_cannot_read_other_courses_content(self):
        urls = [
            reverse("module-list-create", args=[self.course_b.pk]),
            reverse("module-detail", args=[self.module_b.pk]),
            reverse("lesson-list-create", args=[self.module_b.pk]),
            reverse("lesson-detail", args=[self.lesson_b.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                res = self.call(self.student, "get", url)
                self.assertEqual(res.status_code, FORBIDDEN)

    def test_instructor_cannot_write_to_other_instructors_course(self):
        cases = [
            ("post", reverse("module-list-create", args=[self.course_b.pk]), {"title": "X"}),
            ("patch", reverse("module-detail", args=[self.module_b.pk]), {"title": "X"}),
            ("post", reverse("lesson-list-create", args=[self.module_b.pk]), {"title": "X"}),
            ("patch", reverse("lesson-detail", args=[self.lesson_b.pk]), {"title": "X"}),
            ("delete", reverse("lesson-detail", args=[self.lesson_b.pk]), None),
        ]
        for method, url, data in cases:
            with self.subTest(method=method, url=url):
                res = self.call(self.owner, method, url, data)
                self.assertEqual(res.status_code, FORBIDDEN)

    def test_paid_content_is_not_in_any_denied_response(self):
        res = self.call(
            self.outsider, "get",
            reverse("lesson-detail", args=[self.lesson_a.pk]),
        )
        self.assertEqual(res.status_code, FORBIDDEN)
        self.assertNotIn("PAID-A", res.content.decode())

    def test_enrollment_unlocks_content_immediately(self):
        url = reverse("lesson-detail", args=[self.lesson_a.pk])
        self.assertEqual(self.call(self.outsider, "get", url).status_code, FORBIDDEN)
        Enrollment.objects.create(user=self.outsider, course=self.course_a)
        self.assertEqual(self.call(self.outsider, "get", url).status_code, OK)


# # ------------------------------------------------------------------
# # 6) Query count (N+1 detector)
# # ------------------------------------------------------------------
# # 6) Query count (N+1 detector)
# # ------------------------------------------------------------------
# class ContentQueryCountTests(ContentBase):
#     def _add_modules(self, n):
#         start = Module.objects.filter(course=self.course_a).count()
#         for i in range(n):
#             module = Module.objects.create(
#                 course=self.course_a, title=f"M{start + i}"
#             )
#             for j in range(3):
#                 Lesson.objects.create(module=module, title=f"L{j}")

#     def _count(self, url):
#         self.client.force_authenticate(user=self.owner)
#         with CaptureQueriesContext(connection) as ctx:
#             res = self.client.get(url)
#         self.assertEqual(res.status_code, OK)
#         return len(ctx)

    # def test_module_list_query_count_is_constant(self):
    #     url = reverse("module-list-create", args=[self.course_a.pk])
    #     self._add_modules(2)
    #     small = self._count(url)
    #     self._add_modules(6)
    #     large = self._count(url)
    #     self.assertEqual(
    #         small, large,
    #         f"N+1 detected: {small} queries vs {large}. "
    #         "Add .prefetch_related('lessons') to ModuleListCreateView.",
    #     )

"""
Enrollment tests (short version): enroll, complete lesson, progress, my-courses.

URL names (from mvp/urls.py): course-enroll, lesson-complete,
course-progress, my-courses.
Assumes: paid courses answer 402 when enrolling directly.
"""
class EnrollmentBase(APITestCase):
    def setUp(self):
        self.student = make_user("student")
        self.other = make_user("other")

        # free course with one module and two lessons
        self.course = Course.objects.create(title="Free", price=0)
        module = Module.objects.create(course=self.course, title="M1")
        self.lesson1 = Lesson.objects.create(module=module, title="L1")
        self.lesson2 = Lesson.objects.create(module=module, title="L2")

        # paid course (created directly: the API no longer accepts price)
        self.paid = Course.objects.create(title="Paid", price=100)

        # a lesson that belongs to a different course
        other_module = Module.objects.create(course=self.paid, title="PM")
        self.foreign_lesson = Lesson.objects.create(module=other_module, title="PL")

        self.enroll_url = reverse("course-enroll", args=[self.course.pk])

    def login(self, user):
        self.client.force_authenticate(user=user)

    def enroll(self, user=None, course=None):
        return Enrollment.objects.create(user=user or self.student, course=course or self.course)


# ------------------------------------------------------------------
# Enroll
# ------------------------------------------------------------------
class EnrollTests(EnrollmentBase):
    def test_anonymous_cannot_enroll(self):
        res = self.client.post(self.enroll_url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_can_enroll_in_free_course(self):
        self.login(self.student)
        res = self.client.post(self.enroll_url)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED, res.data)
        self.assertTrue(
            Enrollment.objects.filter(user=self.student, course=self.course).exists()
        )

    def test_enrolling_twice_does_not_duplicate(self):
        self.login(self.student)
        self.client.post(self.enroll_url)
        res = self.client.post(self.enroll_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK, res.data)
        self.assertFalse(res.data["created"])
        self.assertEqual(
            Enrollment.objects.filter(user=self.student, course=self.course).count(), 1
        )

    def test_paid_course_cannot_be_enrolled_directly(self):
        self.login(self.student)
        res = self.client.post(reverse("course-enroll", args=[self.paid.pk]))
        self.assertEqual(res.status_code, status.HTTP_402_PAYMENT_REQUIRED, res.data)
        self.assertFalse(
            Enrollment.objects.filter(user=self.student, course=self.paid).exists()
        )

    def test_missing_course_returns_404(self):
        self.login(self.student)
        res = self.client.post(reverse("course-enroll", args=[99999]))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)


# ------------------------------------------------------------------
# Complete lesson
# ------------------------------------------------------------------
class CompleteLessonTests(EnrollmentBase):
    def url(self, lesson):
        return reverse("lesson-progress", args=[lesson.pk])

    def test_enrolled_student_can_complete_lesson(self):
        self.enroll()
        self.login(self.student)
        res = self.client.post(self.url(self.lesson1))
        self.assertEqual(res.status_code, status.HTTP_200_OK, res.data)
        self.assertTrue(res.data["is_finished"])
        self.assertIsNotNone(res.data["completed_at"])

    def test_completing_twice_keeps_one_record(self):
        self.enroll()
        self.login(self.student)
        self.client.post(self.url(self.lesson1))
        self.client.post(self.url(self.lesson1))
        self.assertEqual(LessonProgress.objects.count(), 1)

    def test_not_enrolled_user_gets_404(self):
        self.login(self.other)
        res = self.client.post(self.url(self.lesson1))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(LessonProgress.objects.count(), 0)

    def test_lesson_of_unenrolled_course_returns_404(self):
        self.enroll()
        self.login(self.student)
        # URL says course = free course, but the lesson belongs to the paid one
        res = self.client.post(self.url(self.foreign_lesson))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(LessonProgress.objects.count(), 0)

    def test_anonymous_cannot_complete(self):
        res = self.client.post(self.url(self.lesson1))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


# ------------------------------------------------------------------
# Progress + my courses
# ------------------------------------------------------------------
class ProgressTests(EnrollmentBase):
    def test_progress_after_completing_one_of_two_lessons(self):
        self.enroll()
        self.login(self.student)
        self.client.post(reverse("lesson-progress", args=[self.lesson1.pk]))
        res = self.client.get(reverse("course-progress", args=[self.course.pk]))
        self.assertEqual(res.status_code, status.HTTP_200_OK, res.data)
        self.assertEqual(res.data, {"total": 2, "done": 1, "percent": 50})

    def test_progress_starts_at_zero(self):
        self.enroll()
        self.login(self.student)
        res = self.client.get(reverse("course-progress", args=[self.course.pk]))
        self.assertEqual(res.data["percent"], 0)

    def test_progress_for_not_enrolled_user_returns_404(self):
        self.login(self.other)
        res = self.client.get(reverse("course-progress", args=[self.course.pk]))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_my_courses_lists_only_my_enrollments(self):
        self.enroll(user=self.student)
        self.enroll(user=self.other)
        self.login(self.student)
        res = self.client.get(reverse("my-courses"))
        self.assertEqual(res.status_code, status.HTTP_200_OK, res.data)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["course"]["id"], self.course.pk)
        self.assertIn("progress", res.data[0])

    def test_my_courses_requires_login(self):
        res = self.client.get(reverse("my-courses"))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_completed_lessons_lists_finished_ids(self):
        self.enroll()
        self.login(self.student)
        self.client.post(reverse("lesson-progress", args=[self.lesson1.pk]))
        res = self.client.get(reverse("course-completed-lessons", args=[self.course.pk]))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data, [self.lesson1.pk])

    def test_lesson_state_before_and_after_finishing(self):
        self.enroll()
        self.login(self.student)
        url = reverse("lesson-progress", args=[self.lesson1.pk])
        self.assertFalse(self.client.get(url).data["is_finished"])
        self.client.post(url)
        self.assertTrue(self.client.get(url).data["is_finished"])

# ------------------------------------------------------------------
# الملف الشخصي وطلب المدرّس
# ------------------------------------------------------------------
class ProfileTests(APITestCase):
    def setUp(self):
        self.user = make_user("me_user")
        other = make_user("someone")
        other.email = "taken@example.com"
        other.save()
        self.me_url = reverse("user-me")
        self.request_url = reverse("instructorprofile-create")

    def test_anonymous_cannot_read_me(self):
        res = self.client.get(self.me_url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_own_data(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.get(self.me_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["id"], self.user.pk)

    def test_patch_updates_own_profile(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.patch(
            self.me_url, {"first_name": "Ali", "bio": "Hello"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Ali")

    def test_cannot_take_another_users_email(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.patch(
            self.me_url, {"email": "taken@example.com"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", res.data)

    def test_keeping_own_email_is_allowed(self):
        self.user.email = "mine@example.com"
        self.user.save()
        self.client.force_authenticate(user=self.user)
        res = self.client.patch(
            self.me_url, {"email": "mine@example.com"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_instructor_request_starts_pending(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.post(
            self.request_url,
            {"degree": "masters", "specialization": "Math"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["status"], "pending")

    def test_status_in_request_is_ignored(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.post(
            self.request_url,
            {"degree": "phd", "specialization": "X", "status": "approved"},
            format="json",
        )
        self.assertEqual(res.data["status"], "pending")

    def test_second_request_returns_400(self):
        self.client.force_authenticate(user=self.user)
        data = {"degree": "masters", "specialization": "Math"}
        self.client.post(self.request_url, data, format="json")
        res = self.client.post(self.request_url, data, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)