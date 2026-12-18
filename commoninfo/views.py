import calendar
from datetime import date, datetime, time

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AppointmentForm, ClinicianForm, PatientNameForm, PatientRegistrationForm, PatientSearchForm
from .models import Appointment, Clinician, UserInfo


def index(request):
    upcoming = (
        Appointment.objects.filter(status=Appointment.Status.SCHEDULED, ends_at__gte=timezone.now())
        .select_related("patient__user", "clinician")
        .order_by("starts_at")[:5]
    )
    return render(
        request,
        "commoninfo/index.html",
        {
            "patient_count": UserInfo.objects.count(),
            "upcoming_count": Appointment.objects.filter(
                status=Appointment.Status.SCHEDULED,
                ends_at__gte=timezone.now(),
            ).count(),
            "upcoming": upcoming,
        },
    )


def addUserInfo(request):
    success_message = None
    error_message = None
    form = PatientRegistrationForm()

    if request.method == "POST":
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            unique_id = form.cleaned_data["uniqueID"]
            if UserInfo.objects.filter(uniqueID=unique_id).exists() or User.objects.filter(username=unique_id).exists():
                error_message = "A patient with this Unique ID already exists."
            else:
                try:
                    with transaction.atomic():
                        user = User.objects.create_user(
                            username=unique_id,
                            password=form.cleaned_data["password"],
                            first_name=form.cleaned_data["first_name"],
                            last_name=form.cleaned_data["last_name"],
                        )
                        UserInfo.objects.create(
                            user=user,
                            uniqueID=unique_id,
                            date_of_birth=form.cleaned_data["date_of_birth"],
                        )
                    success_message = "successfully added!!"
                    form = PatientRegistrationForm()
                except IntegrityError:
                    error_message = "A patient with this Unique ID already exists."

    return render(
        request,
        "commoninfo/add.html",
        {
            "form": form,
            "success_message": success_message,
            "error_message": error_message,
        },
    )


def patients_matching(term):
    """Match a unique ID exactly, or a first name, last name, or full name."""
    lookup = (
        Q(uniqueID__iexact=term)
        | Q(user__first_name__icontains=term)
        | Q(user__last_name__icontains=term)
    )
    parts = term.split()
    if len(parts) >= 2:
        lookup |= Q(user__first_name__icontains=parts[0], user__last_name__icontains=" ".join(parts[1:]))
    return UserInfo.objects.select_related("user").filter(lookup).order_by("user__last_name", "user__first_name")


def fetchUserInfo(request):
    patient = None
    matches = None
    not_found = False
    appointments = None
    form = PatientSearchForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        found = patients_matching(form.cleaned_data["query"])
        count = found.count()
        if count == 0:
            not_found = True
        elif count == 1:
            patient = found.first()
            appointments = patient.appointments.select_related("clinician").order_by("-starts_at")
        else:
            matches = found

    return render(
        request,
        "commoninfo/fetch.html",
        {
            "form": form,
            "patient": patient,
            "matches": matches,
            "not_found": not_found,
            "appointments": appointments,
            "name_form": PatientNameForm(
                initial={"first_name": patient.user.first_name, "last_name": patient.user.last_name}
            )
            if patient
            else None,
        },
    )


def _chart_context(patient, name_form=None):
    return {
        "form": PatientSearchForm(initial={"query": patient.uniqueID}),
        "patient": patient,
        "matches": None,
        "not_found": False,
        "appointments": patient.appointments.select_related("clinician").order_by("-starts_at"),
        "name_form": name_form
        or PatientNameForm(initial={"first_name": patient.user.first_name, "last_name": patient.user.last_name}),
    }


def patient_chart(request, unique_id):
    patient = get_object_or_404(UserInfo.objects.select_related("user"), uniqueID=unique_id)
    return render(request, "commoninfo/fetch.html", _chart_context(patient))


@require_POST
def update_patient_name(request, unique_id):
    patient = get_object_or_404(UserInfo.objects.select_related("user"), uniqueID=unique_id)
    form = PatientNameForm(request.POST)
    if form.is_valid():
        patient.user.first_name = form.cleaned_data["first_name"]
        patient.user.last_name = form.cleaned_data["last_name"]
        patient.user.save(update_fields=["first_name", "last_name"])
        return redirect("patient_chart", unique_id=patient.uniqueID)
    return render(request, "commoninfo/fetch.html", _chart_context(patient, form))


@require_POST
def remove_patient(request, unique_id):
    patient = get_object_or_404(UserInfo.objects.select_related("user"), uniqueID=unique_id)
    patient.user.delete()
    return redirect("fetchUserInfo")


def staff_names(request):
    form = ClinicianForm()
    error_message = None
    if request.method == "POST":
        form = ClinicianForm(request.POST)
        if form.is_valid():
            Clinician.objects.create(name=form.cleaned_data["name"], specialty=form.cleaned_data["specialty"])
            return redirect("staff_names")
    return render(
        request,
        "commoninfo/names.html",
        {
            "form": form,
            "clinicians": Clinician.objects.all(),
            "patients": UserInfo.objects.select_related("user").order_by("user__last_name", "user__first_name"),
            "error_message": error_message,
        },
    )


@require_POST
def remove_clinician(request, clinician_id):
    clinician = get_object_or_404(Clinician, pk=clinician_id)
    if clinician.appointments.exists():
        return render(
            request,
            "commoninfo/names.html",
            {
                "form": ClinicianForm(),
                "clinicians": Clinician.objects.all(),
                "patients": UserInfo.objects.select_related("user").order_by("user__last_name", "user__first_name"),
                "error_message": f"{clinician.name} still has visits on the board. Cancel those visits before removing the name.",
            },
        )
    clinician.delete()
    return redirect("staff_names")


def schedule_appointment(request):
    created = None
    form = AppointmentForm()
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            patient = UserInfo.objects.get(uniqueID=form.cleaned_data["uniqueID"])
            created = Appointment.objects.create(
                patient=patient,
                clinician=form.cleaned_data["clinician"],
                starts_at=form.cleaned_data["starts_at"],
                duration_minutes=form.cleaned_data["duration_minutes"],
                reason=form.cleaned_data["reason"],
            )
            form = AppointmentForm()
    return render(
        request,
        "commoninfo/schedule.html",
        {"form": form, "created": created},
    )


def appointment_calendar(request):
    today = timezone.localdate()
    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
        date(year, month, 1)
    except (TypeError, ValueError):
        year, month = today.year, today.month
    month_start = date(year, month, 1)
    next_month = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    previous = date(year - 1, 12, 1) if month == 1 else date(year, month - 1, 1)
    tz = timezone.get_current_timezone()
    window_start = timezone.make_aware(datetime.combine(month_start, time.min), tz)
    window_end = timezone.make_aware(datetime.combine(next_month, time.min), tz)
    visits = (
        Appointment.objects.filter(
            status=Appointment.Status.SCHEDULED,
            starts_at__gte=window_start,
            starts_at__lt=window_end,
        )
        .select_related("patient__user", "clinician")
        .order_by("starts_at")
    )
    by_day = {}
    for visit in visits:
        by_day.setdefault(timezone.localtime(visit.starts_at).date(), []).append(visit)
    weeks = []
    for week in calendar.Calendar(firstweekday=calendar.SUNDAY).monthdatescalendar(year, month):
        weeks.append(
            [
                {
                    "date": day,
                    "in_month": day.month == month,
                    "is_today": day == today,
                    "visits": by_day.get(day, []),
                }
                for day in week
            ]
        )
    return render(
        request,
        "commoninfo/calendar.html",
        {
            "weeks": weeks,
            "month_label": month_start.strftime("%B %Y"),
            "previous": previous,
            "next_month": next_month,
            "today": today,
        },
    )


def appointment_board(request):
    status = request.GET.get("status", "scheduled")
    allowed = {choice.value for choice in Appointment.Status}
    if status not in allowed and status != "all":
        status = "scheduled"
    qs = Appointment.objects.select_related("patient__user", "clinician")
    if status != "all":
        qs = qs.filter(status=status)
    return render(
        request,
        "commoninfo/appointments.html",
        {"appointments": qs.order_by("starts_at"), "status": status},
    )


@require_POST
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, pk=appointment_id)
    if appointment.status == Appointment.Status.SCHEDULED:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status", "ends_at"])
    return redirect("appointment_board")
