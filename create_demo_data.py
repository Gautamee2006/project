import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "TaskManagement.settings")
django.setup()

from django.contrib.auth.models import User
from taskapp.models import Profile

users = [
    ("admin", "admin123", "admin"),
    ("manager", "manager123", "manager"),
    ("employee", "employee123", "employee"),
]

for username, password, role in users:
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password(password)
        user.save()
    Profile.objects.update_or_create(user=user, defaults={"role": role})
    print(f"{role}: {username} / {password}")

print("Demo users ready.")
