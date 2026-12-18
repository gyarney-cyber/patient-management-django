from django.contrib import admin

from .models import Appointment, Clinician, UserInfo


@admin.register(UserInfo)
class UserInfoAdmin(admin.ModelAdmin):
    list_display = ("uniqueID", "full_name", "date_of_birth")
    search_fields = ("uniqueID", "user__first_name", "user__last_name")

    @admin.display(description="Name")
    def full_name(self, obj):
        return obj.full_name


@admin.register(Clinician)
class ClinicianAdmin(admin.ModelAdmin):
    list_display = ("name", "specialty", "is_active")
    list_filter = ("is_active", "specialty")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "clinician", "starts_at", "duration_minutes", "status", "reason")
    list_filter = ("status", "clinician")
    search_fields = ("patient__uniqueID", "reason", "clinician__name")
