from django.db import migrations


CLINICIANS = [
    ("Dr. Emily Carter", "General medicine"),
    ("Dr. James Walker", "Orthopedics"),
    ("Hannah Brooks, RN", "Triage"),
]


def seed_clinicians(apps, schema_editor):
    Clinician = apps.get_model("commoninfo", "Clinician")
    for name, specialty in CLINICIANS:
        Clinician.objects.get_or_create(name=name, specialty=specialty)


def unseed_clinicians(apps, schema_editor):
    Clinician = apps.get_model("commoninfo", "Clinician")
    for name, specialty in CLINICIANS:
        Clinician.objects.filter(name=name, specialty=specialty).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("commoninfo", "0002_clinician_alter_userinfo_options_appointment"),
    ]

    operations = [
        migrations.RunPython(seed_clinicians, unseed_clinicians),
    ]
