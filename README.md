# Django Task Management System

Simple Django project using:
- Django
- SQLite
- HTML
- Basic CSS
- Django Forms
- Django Authentication
- Role based access

Roles:
1. Admin
2. Manager
3. Employee

Main features:
- Employee CRUD
- Manager creation
- Project CRUD
- Employee to Project assignment
- Task CRUD
- Task assignment
- Status and priority
- Due date validation
- Filter and sort
- Overdue tasks
- UUID task ID
- created_at / updated_at
- Role based pages

## Setup

python -m venv env

Windows:
env\Scripts\activate

pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate

Create an admin:
python manage.py createsuperuser

Run:
python manage.py runserver

Open:
http://127.0.0.1:8000/

The Django admin can be opened at:
http://127.0.0.1:8000/admin/

## Important

For the custom application login, create a normal Django user and then create
a Profile for that user with role=admin/manager/employee through Django admin.

For a quick admin application login, a superuser is treated as Admin.

Task status:
todo -> in_progress -> done
A done task can be reopened.
