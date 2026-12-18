from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Appointment, Clinician, UserInfo


class PatientRegistrationForm(forms.Form):
    first_name = forms.CharField(max_length=150, label="First name")
    last_name = forms.CharField(max_length=150, label="Last name")
    uniqueID = forms.CharField(max_length=50, label="Unique ID")
    date_of_birth = forms.DateField(
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    password = forms.CharField(label="Password", widget=forms.PasswordInput)

    def clean_date_of_birth(self):
        dob = self.cleaned_data["date_of_birth"]
        if dob > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return dob

    def clean_uniqueID(self):
        return self.cleaned_data["uniqueID"].strip()


class PatientNameForm(forms.Form):
    first_name = forms.CharField(max_length=150, label="First name")
    last_name = forms.CharField(max_length=150, label="Last name")

    def clean_first_name(self):
        return self.cleaned_data["first_name"].strip()

    def clean_last_name(self):
        return self.cleaned_data["last_name"].strip()


class ClinicianForm(forms.Form):
    name = forms.CharField(max_length=120, label="Name")
    specialty = forms.CharField(max_length=120, label="Specialty")

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if Clinician.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError("That name is already on the staff list.")
        return name

    def clean_specialty(self):
        return self.cleaned_data["specialty"].strip()


class PatientSearchForm(forms.Form):
    query = forms.CharField(max_length=150, label="Name or unique ID")

    def clean_query(self):
        return self.cleaned_data["query"].strip()


class AppointmentForm(forms.Form):
    uniqueID = forms.CharField(max_length=50, label="Patient unique ID")
    clinician = forms.ModelChoiceField(
        queryset=Clinician.objects.none(),
        label="Clinician",
        empty_label="Select a clinician",
    )
    starts_at = forms.DateTimeField(
        label="Starts",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
    )
    duration_minutes = forms.IntegerField(
        label="Duration (minutes)",
        min_value=15,
        max_value=180,
        initial=30,
    )
    reason = forms.CharField(max_length=200, label="Reason for visit")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["clinician"].queryset = Clinician.objects.filter(is_active=True)

    def clean_uniqueID(self):
        unique_id = self.cleaned_data["uniqueID"].strip()
        if not UserInfo.objects.filter(uniqueID=unique_id).exists():
            raise forms.ValidationError("No registered patient has this Unique ID. Register them first.")
        return unique_id

    def clean(self):
        cleaned = super().clean()
        starts_at = cleaned.get("starts_at")
        clinician = cleaned.get("clinician")
        duration = cleaned.get("duration_minutes")
        if not starts_at or not clinician or not duration:
            return cleaned
        if starts_at < timezone.now():
            self.add_error("starts_at", "Choose a start time in the future.")
            return cleaned
        ends_at = starts_at + timedelta(minutes=duration)
        conflict = Appointment.objects.filter(
            clinician=clinician,
            status=Appointment.Status.SCHEDULED,
            starts_at__lt=ends_at,
            ends_at__gt=starts_at,
        ).exists()
        if conflict:
            self.add_error("starts_at", f"{clinician.name} already has a visit in that window.")
        return cleaned
