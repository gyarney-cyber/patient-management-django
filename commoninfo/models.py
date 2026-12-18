from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class UserInfo(models.Model):
    """Patient record linked to Django's built-in auth user.

    The course model stores a unique identifier and date of birth.
    ``username`` on the related user is the same value as ``uniqueID``.
    """

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    uniqueID = models.CharField(max_length=50, unique=True)
    date_of_birth = models.DateField()

    class Meta:
        verbose_name = "patient"
        verbose_name_plural = "patients"

    def __str__(self):
        return self.uniqueID

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}".strip()


class Clinician(models.Model):
    name = models.CharField(max_length=120)
    specialty = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} · {self.specialty}"


class Appointment(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    patient = models.ForeignKey(UserInfo, on_delete=models.CASCADE, related_name="appointments")
    clinician = models.ForeignKey(Clinician, on_delete=models.PROTECT, related_name="appointments")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=30)
    reason = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]

    def __str__(self):
        return f"{self.patient.uniqueID} with {self.clinician.name} at {self.starts_at}"

    def save(self, *args, **kwargs):
        self.ends_at = self.starts_at + timedelta(minutes=self.duration_minutes)
        super().save(*args, **kwargs)

    def overlaps(self):
        return (
            Appointment.objects.filter(
                clinician=self.clinician,
                status=self.Status.SCHEDULED,
                starts_at__lt=self.ends_at,
                ends_at__gt=self.starts_at,
            )
            .exclude(pk=self.pk)
            .exists()
        )

    @property
    def is_upcoming(self):
        return self.status == self.Status.SCHEDULED and self.ends_at >= timezone.now()
