from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("add", views.addUserInfo, name="addUserInfo"),
    path("fetch", views.fetchUserInfo, name="fetchUserInfo"),
    path("names", views.staff_names, name="staff_names"),
    path("patients/<str:unique_id>", views.patient_chart, name="patient_chart"),
    path("patients/<str:unique_id>/name", views.update_patient_name, name="update_patient_name"),
    path("patients/<str:unique_id>/remove", views.remove_patient, name="remove_patient"),
    path("clinicians/<int:clinician_id>/remove", views.remove_clinician, name="remove_clinician"),
    path("schedule", views.schedule_appointment, name="schedule_appointment"),
    path("calendar", views.appointment_calendar, name="appointment_calendar"),
    path("appointments", views.appointment_board, name="appointment_board"),
    path("appointments/<int:appointment_id>/cancel", views.cancel_appointment, name="cancel_appointment"),
]
