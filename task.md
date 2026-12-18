# Patient Management Application

## Course-end Project 1

### Project Summary

AB Hospital needs a simple web application so the reception desk can register new patients and quickly check whether an existing patient is already registered. The application will be built with Django, store data in SQLite, and expose three user-facing pages:

- `/commoninfo`
- `/commoninfo/add`
- `/commoninfo/fetch`

### Objective

Build a Django application that allows hospital staff to:

- Register a new patient with name, unique ID, and date of birth.
- Store the patient's login/user record in Django's built-in `auth_user` table.
- Store patient-specific information in a `UserInfo` model.
- Search for a patient by unique ID.
- Display the patient's name, unique ID, and date of birth when found.

### Domain

Customer Support

## Required Libraries and Tools

Do not install these yet. Keep this list for separate installation.

### Assignment-specified stack

- Python 2.7
- Django 1.8
- SQLite

### Compatibility note

The assignment requests Python 2.7 and Django 1.8. Those versions are obsolete and may not run cleanly on a modern local Python environment. If the grading or course environment requires the original stack, use the assignment-specified versions. If building locally on a modern machine, use a supported Python and Django version while keeping the same project structure, models, URLs, views, and page behavior.

### Optional modern local-development stack (use thisd)

- Python 3.x
- Django
- SQLite

No extra UI library is required. The front end can be implemented with Django templates, HTML, and CSS to satisfy the requirement to change the layout and design.

## Planned Project Structure

Create a Django project and app with this structure:

```text
Patient Management Application/
├── manage.py
├── patient_management/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── commoninfo/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   └── migrations/
│       └── __init__.py
├── templates/
│   └── commoninfo/
│       ├── index.html
│       ├── add.html
│       └── fetch.html
└── static/
    └── commoninfo/
        └── styles.css
```

## Data Model Plan

### Built-in Django user table

Use Django's built-in `auth_user` table to store the patient's basic account identity:

- `first_name`
- `last_name`
- `username`
- `password`

For this assignment, `username` can be derived from or set equal to the patient's `uniqueID`, because `auth_user.username` must be unique.

### `UserInfo` model

Create a model named `UserInfo` in `commoninfo/models.py`.

Fields:

- `user`: one-to-one relationship with Django's built-in `User` model.
- `uniqueID`: unique patient identifier.
- `date_of_birth`: patient's date of birth.

Planned model shape:

```python
class UserInfo(models.Model):
    user = models.OneToOneField(User)
    uniqueID = models.CharField(max_length=50, unique=True)
    date_of_birth = models.DateField()

    def __unicode__(self):
        return self.uniqueID
```

If using modern Django, the model should use `on_delete=models.CASCADE` and `__str__` instead of `__unicode__`.

## URL Plan

### Project URL configuration

In `patient_management/urls.py`, include the app URLs under `/commoninfo/`.

Routes:

- `/commoninfo/`
- `/commoninfo/add`
- `/commoninfo/fetch`

### App URL configuration

In `commoninfo/urls.py`, map each route to the required view functions:

- `index` for `/commoninfo/`
- `addUserInfo` for `/commoninfo/add`
- `fetchUserInfo` for `/commoninfo/fetch`

## View Logic Plan

### `index`

Purpose:

- Render a landing page with two buttons.
- Button 1 links to `/commoninfo/add`.
- Button 2 links to `/commoninfo/fetch`.

Template:

- `templates/commoninfo/index.html`

### `addUserInfo`

Purpose:

- Render the patient registration form.
- Accept submitted patient information.
- Create a Django `User` record in `auth_user`.
- Create a linked `UserInfo` record.
- Show `successfully added!!` after a successful registration.

Expected form fields:

- First name
- Last name
- Unique ID
- Date of birth
- Password, if needed for `auth_user`

Validation:

- Require all fields.
- Prevent duplicate `uniqueID`.
- Use the same `uniqueID` as the `username` value so each patient can be uniquely identified.

Success behavior:

- Display `successfully added!!`
- Keep the user on the registration page or provide a link back to `/commoninfo`.

### `fetchUserInfo`

Purpose:

- Render a search form with one textbox for UID.
- Search `UserInfo` by `uniqueID`.
- Display patient name, unique ID, and DOB when found.
- Display a clear "patient not found" message when no matching record exists.

Expected form field:

- Unique ID

Success output:

- Patient name
- Unique ID
- DOB

## Template and UI Plan

Use Django templates plus CSS for the front-end design.

### Shared design goals

- Clean hospital/reception desk style.
- Centered card layout.
- Clear headings and instructions.
- Large action buttons for Register and Check.
- User-friendly success and error messages.
- Consistent navigation back to the landing page.

### `/commoninfo`

Page content:

- Application title.
- Short instruction text.
- Register button.
- Check button.

### `/commoninfo/add`

Page content:

- Registration form.
- Submit button.
- Success message area.
- Duplicate UID error message area.
- Back link.

### `/commoninfo/fetch`

Page content:

- UID search textbox.
- Submit button.
- Results section.
- Not-found message area.
- Back link.

## Build Steps

1. Create the Django project named `patient_management`.
2. Create the Django app named `commoninfo`.
3. Add `commoninfo` to `INSTALLED_APPS` in `settings.py`.
4. Confirm SQLite is configured in `settings.py`.
5. Create the `UserInfo` model in `commoninfo/models.py`.
6. Create migrations for the app.
7. Run database migrations.
8. Create the URL mappings for `/commoninfo`, `/commoninfo/add`, and `/commoninfo/fetch`.
9. Implement `index`, `addUserInfo`, and `fetchUserInfo` in `commoninfo/views.py`.
10. Add Django templates for all three pages.
11. Add CSS under `static/commoninfo/styles.css`.
12. Run the Django development server on port 8000.
13. Verify all required pages in the browser.

## Commands to Run Later

Do not run these until the requested libraries are installed and the project files are ready.

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

If using the original assignment stack, use the Python command available in that environment:

```bash
python manage.py migrate
```

## Acceptance Checklist

- `/commoninfo` displays Register and Check buttons.
- `/commoninfo/add` displays the registration form.
- Submitting a valid registration creates a row in `auth_user`.
- Submitting a valid registration creates a linked row in `UserInfo`.
- Successful registration displays `successfully added!!`.
- Duplicate unique IDs are handled with a clear error message.
- `/commoninfo/fetch` displays a UID textbox.
- Searching by an existing UID displays patient name, unique ID, and DOB.
- Searching by a missing UID displays a clear not-found message.
- SQLite is used as the database.
- The UI has a custom layout and design using templates and CSS.

## Original Environment Details

- OS Version: Ubuntu 16.04 LTS
- Memory: 1 GB - 4 GB RAM
- CPU: 1 - 4 vCPU
- Application port: 8000 mapped to port 80

The application server runs on port 8000 in the virtual machine. This port is forwarded to port 80 publicly.

## Build and Preview

- Click on the build button.
- View the live preview by appending `/commoninfo` to the live preview URL: `<LivePreviewURL>/commoninfo`.
- Visit the registration page at `<LivePreviewURL>/commoninfo/add`.
- Visit the patient lookup page at `<LivePreviewURL>/commoninfo/fetch`.
