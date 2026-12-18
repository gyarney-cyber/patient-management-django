# Patient Management Application

Independent implementation of a hospital reception desk, written while studying a Django course-end exercise. The course asked for patient registration and lookup by unique ID. This repository keeps that behavior and adds name search, appointment scheduling, a month calendar, a day board, and a page for adding and removing names.

It is a study project. It is not affiliated with a hospital, and it is not a medical-records product.

## What it does

Reception staff can:

- Open a landing page with **Register** and **Check**.
- Register a first-time patient. A successful save shows `successfully added!!`.
- Reject a duplicate unique ID.
- Look up a patient by unique ID, first name, last name, or full name, and see name, unique ID, and date of birth.
- When several people share a name, pick the right chart from the match list.
- Change a patient's name, or remove the patient and that patient's visits.
- Add or remove a clinician. A clinician who still has visits stays on the list until those visits are cancelled.
- Book a visit with a clinician, including a reason and duration.
- See scheduled visits on a month calendar. Each visit opens that patient's chart.
- Cancel a scheduled visit from the board. Cancelled slots can be booked again.

## Framework

[Django](https://docs.djangoproject.com/) is a Python web framework. A request hits a URL route, a view function reads or writes the database through models, and a template renders HTML. This project uses that request path with Django’s built-in user table, the ORM, forms, the admin site, and SQLite.

The course brief named Python 2.7 and Django 1.8. Those releases are unsupported. This build uses **Python 3.14** and **Django 6.1.4**, with the same app name (`commoninfo`), model name (`UserInfo`), and the routes the exercise specified (`/commoninfo/`, `/commoninfo/add`, `/commoninfo/fetch`).

## Architecture

```mermaid
flowchart LR
    desk[Reception browser]
    urls[patient_management.urls]
    views[commoninfo views]
    forms[Django forms]
    db[(SQLite)]
    auth[auth_user]
    info[UserInfo]
    visit[Appointment]
    staff[Clinician]

    desk --> urls --> views --> forms
    views --> auth
    views --> info
    views --> visit
    visit --> info
    visit --> staff
    auth --> db
    info --> db
    visit --> db
    staff --> db
```

| Route | View | Purpose |
| --- | --- | --- |
| `/commoninfo/` | `index` | Register and Check, plus the next visits |
| `/commoninfo/add` | `addUserInfo` | Create `auth_user` and `UserInfo` |
| `/commoninfo/fetch` | `fetchUserInfo` | Lookup by unique ID or name |
| `/commoninfo/names` | `staff_names` | Add clinicians; remove patients or clinicians |
| `/commoninfo/patients/<uniqueID>` | `patient_chart` | Open one chart |
| `/commoninfo/schedule` | `schedule_appointment` | Book a visit |
| `/commoninfo/calendar` | `appointment_calendar` | Month view of scheduled visits |
| `/commoninfo/appointments` | `appointment_board` | Filter and cancel visits |
| `/admin/` | Django admin | Inspect patients, clinicians, and visits |

Registration writes two rows in one transaction: a Django `User` (`username` equals the unique ID) and a `UserInfo` row with `uniqueID` and `date_of_birth`. Changing a name updates `first_name` and `last_name` only. The unique ID stays the username. Appointments point at `UserInfo` and `Clinician`. Overlap checks compare `starts_at` and `ends_at` for the same clinician among visits that are still scheduled. The calendar groups those scheduled visits by local date.

## Sample input and output

Register `POST /commoninfo/add`:

| Field | Value |
| --- | --- |
| First name | Sarah |
| Last name | Mitchell |
| Unique ID | ABH-10042 |
| Date of birth | 1994-03-12 |
| Password | a password of your choosing |

Page text after a valid submit: `successfully added!!`

A second submit with unique ID `ABH-10042` stays on the form and reports that the patient already exists. One user row and one `UserInfo` row remain.

Lookup `POST /commoninfo/fetch` with unique ID `ABH-10042`, or with `Sarah Mitchell`, shows:

- Name: Sarah Mitchell
- Unique ID: ABH-10042
- Date of birth: March 12, 1994

A search for `Sarah` when two patients share that first name lists both charts. Opening one chart uses that patient's unique ID.

`POST /commoninfo/patients/ABH-10042/name` with first name `Sara` and last name `Mitchell` renames the chart. `POST /commoninfo/patients/ABH-10042/remove` deletes the user, the chart, and that patient's visits.

Scheduling requires a unique ID. Example: clinician Dr. Emily Carter, start two days ahead, 30 minutes, reason `Routine checkup`. The page confirms the booking. The same clinician and an overlapping window is rejected. The visit then appears on `/commoninfo/calendar` for that month and on the board. `POST` to the cancel URL sets the visit to cancelled, and it leaves the calendar.

Migrations seed three clinicians: Dr. Emily Carter (general medicine), Dr. James Walker (orthopedics), and Hannah Brooks, RN (triage). Add another from `/commoninfo/names`, for example Dr. Noah Bennett, cardiology.

## Screenshots

Captured from the local development server.

![Reception desk](docs/screenshots/home.png)

![Registration form](docs/screenshots/register.png)

![Patient lookup](docs/screenshots/lookup.png)

![Appointment board](docs/screenshots/board.png)

![December calendar](docs/screenshots/calendar.png)

![Names directory](docs/screenshots/names.png)

## Setup

Requires Python 3.14.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py test
python manage.py runserver
```

Open [http://127.0.0.1:8000/commoninfo/](http://127.0.0.1:8000/commoninfo/).

Optional environment variables (see `.env.example`):

| Variable | Role |
| --- | --- |
| `DJANGO_SECRET_KEY` | Signing key. Set a long random value before any shared deployment. |
| `DJANGO_DEBUG` | `true` for local development. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames. |

Django does not load `.env` by itself. Export the variables in your shell, or leave the development defaults in `settings.py` for a local run. The app does not call any external API. Do not commit `.env`, `db.sqlite3`, or a virtual environment. `.gitignore` already excludes them.

Create an admin login when you want `/admin/`:

```bash
python manage.py createsuperuser
```

The development server listens on port 8000. The course virtual machine forwarded that port to public port 80. Nothing here binds port 80.

## Technical decisions

- **Python 3.14 and Django 6.1.4.** Current releases that still run the course’s model, views, and URL names. Django 1.8 cannot be maintained on a current machine.
- **SQLite file `db.sqlite3`.** Matches the course database and needs no separate server. It is gitignored.
- **Unique ID as `username`.** `auth_user.username` is unique, which gives the course a simple identity key.
- **Passwords hashed by Django.** The form collects a password only so `create_user` can store a hash. There is no patient login screen.
- **Timezone `America/Chicago`.** Visit times are stored timezone-aware and shown in that zone, including on the calendar.
- **Overlap rule in the form.** Two scheduled visits for one clinician cannot overlap. A cancelled visit no longer blocks the slot.
- **Name changes do not rewrite the unique ID.** Lookup can use either the name or the ID. Removing a person deletes the related rows instead of hiding them.
- **MIT License.** You may use, modify, and sell this software, including hosting it or offering paid support. Anyone who redistributes it must keep the copyright and permission notice. See `LICENSE`.

## Limitations

- No authentication on the reception pages. Anyone who can open the server can register patients, read dates of birth, and delete charts.
- Not a clinical system. No diagnoses, medications, insurance, audit log, or access control.
- SQLite and the development server are for one local user. They are not a deployment.
- The development `SECRET_KEY` fallback must be replaced before the app is shared.
- Removing a patient deletes that chart and its visits. There is no undo.
- A clinician with remaining visits cannot be removed until those visits are cancelled.
- Completed visits are a status only. Nothing marks a visit complete from the board.
- The calendar shows scheduled visits only.
- Dates use a `datetime-local` field. Past start times are rejected.

## License

MIT. Copyright (c) 2026 Godfred Yarney. Commercial use is allowed.
