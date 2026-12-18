from django.db import migrations


RENAMES = [
    ("Dr. Efua Boateng", "Dr. Emily Carter", "General medicine"),
    ("Dr. Kwame Asare", "Dr. James Walker", "Orthopedics"),
    ("Adjoa Owusu, RN", "Hannah Brooks, RN", "Triage"),
]


def rename_clinicians(apps, schema_editor):
    Clinician = apps.get_model("commoninfo", "Clinician")
    for old_name, new_name, specialty in RENAMES:
        updated = Clinician.objects.filter(name=old_name).update(name=new_name)
        if not updated:
            Clinician.objects.get_or_create(name=new_name, defaults={"specialty": specialty})


def restore_clinicians(apps, schema_editor):
    Clinician = apps.get_model("commoninfo", "Clinician")
    for old_name, new_name, specialty in RENAMES:
        Clinician.objects.filter(name=new_name, specialty=specialty).update(name=old_name)


class Migration(migrations.Migration):

    dependencies = [
        ("commoninfo", "0003_seed_clinicians"),
    ]

    operations = [
        migrations.RunPython(rename_clinicians, restore_clinicians),
    ]
