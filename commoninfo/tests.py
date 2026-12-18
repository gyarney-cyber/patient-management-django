from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Appointment, Clinician, UserInfo


class PatientFlowTests(TestCase):
    def test_home_has_register_and_check(self):
        response = self.client.get(reverse("index"))
        self.assertContains(response, "Register")
        self.assertContains(response, "Check")
        self.assertContains(response, reverse("addUserInfo"))
        self.assertContains(response, reverse("fetchUserInfo"))

    def test_register_creates_user_and_userinfo(self):
        response = self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1994-03-12",
                "password": "clinic-pass-42",
            },
        )
        self.assertContains(response, "successfully added!!")
        user = User.objects.get(username="ABH-10042")
        info = UserInfo.objects.get(uniqueID="ABH-10042")
        self.assertEqual(info.user_id, user.id)
        self.assertEqual(user.first_name, "Sarah")
        self.assertEqual(str(info.date_of_birth), "1994-03-12")

    def test_duplicate_unique_id_is_rejected(self):
        self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1994-03-12",
                "password": "clinic-pass-42",
            },
        )
        response = self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Daniel",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1990-01-01",
                "password": "another-pass-42",
            },
        )
        self.assertContains(response, "already exists")
        self.assertEqual(UserInfo.objects.filter(uniqueID="ABH-10042").count(), 1)

    def test_fetch_shows_name_uid_and_dob(self):
        self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1994-03-12",
                "password": "clinic-pass-42",
            },
        )
        response = self.client.post(reverse("fetchUserInfo"), {"query": "ABH-10042"})
        self.assertContains(response, "Sarah Mitchell")
        self.assertContains(response, "ABH-10042")
        self.assertContains(response, "March 12, 1994")

    def test_fetch_by_name(self):
        self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1994-03-12",
                "password": "clinic-pass-42",
            },
        )
        response = self.client.post(reverse("fetchUserInfo"), {"query": "sarah mitchell"})
        self.assertContains(response, "ABH-10042")
        self.assertContains(response, "March 12, 1994")

    def test_fetch_partial_name_lists_matches(self):
        self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1994-03-12",
                "password": "clinic-pass-42",
            },
        )
        self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Nguyen",
                "uniqueID": "ABH-10043",
                "date_of_birth": "1988-07-02",
                "password": "clinic-pass-43",
            },
        )
        response = self.client.post(reverse("fetchUserInfo"), {"query": "Sarah"})
        self.assertContains(response, "2 matches")
        self.assertContains(response, "ABH-10042")
        self.assertContains(response, "ABH-10043")

    def test_rename_and_remove_patient(self):
        self.client.post(
            reverse("addUserInfo"),
            {
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "uniqueID": "ABH-10042",
                "date_of_birth": "1994-03-12",
                "password": "clinic-pass-42",
            },
        )
        renamed = self.client.post(
            reverse("update_patient_name", args=["ABH-10042"]),
            {"first_name": "Sara", "last_name": "Mitchell"},
        )
        self.assertEqual(renamed.status_code, 302)
        self.assertEqual(User.objects.get(username="ABH-10042").first_name, "Sara")

        removed = self.client.post(reverse("remove_patient", args=["ABH-10042"]))
        self.assertEqual(removed.status_code, 302)
        self.assertFalse(UserInfo.objects.filter(uniqueID="ABH-10042").exists())
        self.assertFalse(User.objects.filter(username="ABH-10042").exists())

    def test_fetch_missing_patient(self):
        response = self.client.post(reverse("fetchUserInfo"), {"query": "MISSING"})
        self.assertContains(response, "Patient not found")


class AppointmentTests(TestCase):
    def setUp(self):
        self.clinician = Clinician.objects.create(name="Dr. Emily Carter", specialty="General medicine")
        user = User.objects.create_user(
            username="ABH-10042",
            password="clinic-pass-42",
            first_name="Sarah",
            last_name="Mitchell",
        )
        self.patient = UserInfo.objects.create(
            user=user,
            uniqueID="ABH-10042",
            date_of_birth="1994-03-12",
        )
        self.starts = timezone.now().replace(microsecond=0) + timedelta(days=2, hours=1)

    def _post(self, starts):
        local = timezone.localtime(starts)
        return self.client.post(
            reverse("schedule_appointment"),
            {
                "uniqueID": "ABH-10042",
                "clinician": self.clinician.id,
                "starts_at": local.strftime("%Y-%m-%dT%H:%M"),
                "duration_minutes": 30,
                "reason": "Routine checkup",
            },
        )

    def test_calendar_shows_scheduled_visit(self):
        self._post(self.starts)
        local = timezone.localtime(self.starts)
        response = self.client.get(
            reverse("appointment_calendar"),
            {"year": local.year, "month": local.month},
        )
        self.assertContains(response, "Sarah Mitchell")
        self.assertContains(response, local.strftime("%B %Y"))

    def test_schedule_and_cancel(self):
        response = self._post(self.starts)
        self.assertContains(response, "Visit booked")
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.reason, "Routine checkup")
        self.assertEqual(appointment.patient_id, self.patient.id)

        cancel = self.client.post(reverse("cancel_appointment", args=[appointment.id]))
        self.assertEqual(cancel.status_code, 302)
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CANCELLED)

    def test_overlapping_slot_is_rejected(self):
        self._post(self.starts)
        response = self._post(self.starts + timedelta(minutes=15))
        self.assertContains(response, "already has a visit")
        self.assertEqual(Appointment.objects.count(), 1)

    def test_add_and_remove_clinician(self):
        added = self.client.post(
            reverse("staff_names"),
            {"name": "Dr. Noah Bennett", "specialty": "Cardiology"},
        )
        self.assertEqual(added.status_code, 302)
        clinician = Clinician.objects.get(name="Dr. Noah Bennett")
        removed = self.client.post(reverse("remove_clinician", args=[clinician.id]))
        self.assertEqual(removed.status_code, 302)
        self.assertFalse(Clinician.objects.filter(name="Dr. Noah Bennett").exists())

    def test_clinician_with_visits_cannot_be_removed(self):
        self._post(self.starts)
        response = self.client.post(reverse("remove_clinician", args=[self.clinician.id]))
        self.assertContains(response, "still has visits")
        self.assertTrue(Clinician.objects.filter(pk=self.clinician.id).exists())

    def test_unknown_patient_cannot_book(self):
        local = timezone.localtime(self.starts)
        response = self.client.post(
            reverse("schedule_appointment"),
            {
                "uniqueID": "NO-SUCH",
                "clinician": self.clinician.id,
                "starts_at": local.strftime("%Y-%m-%dT%H:%M"),
                "duration_minutes": 30,
                "reason": "Follow up",
            },
        )
        self.assertContains(response, "Register them first")
        self.assertEqual(Appointment.objects.count(), 0)
