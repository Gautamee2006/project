from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Case, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .decorators import role_required
from .forms import LoginForm, ProjectForm, TaskForm, UserForm
from .models import Profile, Project, ProjectMember, Task


def get_role(user):
    if user.is_superuser:
        return "admin"
    profile = getattr(user, "profile", None)
    return profile.role if profile else "employee"


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard")

    return render(request, "taskapp/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard(request):
    role = get_role(request.user)

    if role == "admin":
        tasks = Task.objects.all()
        projects = Project.objects.all()
        employees = User.objects.filter(profile__role="employee")
        managers = User.objects.filter(profile__role="manager")
    elif role == "manager":
        projects = Project.objects.filter(members=request.user).distinct()
        # Managers can see projects where they are members; task access is broader for simple learning.
        tasks = Task.objects.filter(
            Q(project__in=projects) | Q(assigned_to=request.user)
        ).distinct()
        employees = User.objects.filter(profile__role="employee")
        managers = User.objects.none()
    else:
        tasks = Task.objects.filter(assigned_to=request.user)
        projects = Project.objects.filter(members=request.user).distinct()
        employees = User.objects.none()
        managers = User.objects.none()

    context = {
        "role": role,
        "task_count": tasks.count(),
        "project_count": projects.count(),
        "employee_count": employees.count(),
        "manager_count": managers.count(),
        "pending_count": tasks.exclude(status="done").count(),
        "done_count": tasks.filter(status="done").count(),
        "overdue_count": tasks.filter(
            due_date__lt=timezone.localdate()
        ).exclude(status="done").count(),
    }
    return render(request, "taskapp/dashboard.html", context)


@role_required("admin")
def employee_list(request):
    employees = User.objects.filter(profile__role="employee").order_by("id")
    return render(request, "taskapp/employees.html", {
        "users": employees,
        "title": "Employees",
        "add_url": "employee_add",
    })


@role_required("admin")
def manager_list(request):
    managers = User.objects.filter(profile__role="manager").order_by("id")
    return render(request, "taskapp/employees.html", {
        "users": managers,
        "title": "Managers",
        "add_url": "manager_add",
    })


@role_required("admin")
def employee_add(request):
    form = UserForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Profile.objects.create(user=user, role="employee")
        messages.success(request, "Employee added successfully.")
        return redirect("employee_list")
    return render(request, "taskapp/user_form.html", {
        "form": form,
        "title": "Add Employee",
    })


@role_required("admin")
def manager_add(request):
    form = UserForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Profile.objects.create(user=user, role="manager")
        messages.success(request, "Manager added successfully.")
        return redirect("manager_list")
    return render(request, "taskapp/user_form.html", {
        "form": form,
        "title": "Add Manager",
    })


@role_required("admin")
def user_edit(request, user_id):
    user = get_object_or_404(User, id=user_id)
    form = UserForm(request.POST or None, instance=user)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User updated successfully.")
        return redirect("employee_list" if get_role(user) == "employee" else "manager_list")

    return render(request, "taskapp/user_form.html", {
        "form": form,
        "title": "Edit User",
    })


@role_required("admin")
def user_delete(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        role = get_role(user)
        user.delete()
        messages.success(request, "User deleted successfully.")
        return redirect("employee_list" if role == "employee" else "manager_list")

    return render(request, "taskapp/confirm_delete.html", {
        "object": user,
        "type": "user",
    })


@role_required("admin", "manager")
def project_list(request):
    projects = Project.objects.all().order_by("-created_at")
    return render(request, "taskapp/projects.html", {"projects": projects})


@role_required("admin", "manager")
def project_add(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save()
        messages.success(request, "Project added successfully.")
        return redirect("project_list")
    return render(request, "taskapp/project_form.html", {
        "form": form,
        "title": "Add Project",
    })


@role_required("admin", "manager")
def project_edit(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    form = ProjectForm(request.POST or None, instance=project)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Project updated successfully.")
        return redirect("project_list")

    return render(request, "taskapp/project_form.html", {
        "form": form,
        "title": "Edit Project",
    })


@role_required("admin", "manager")
def project_delete(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == "POST":
        project.delete()
        messages.success(request, "Project deleted successfully.")
        return redirect("project_list")

    return render(request, "taskapp/confirm_delete.html", {
        "object": project,
        "type": "project",
    })


@role_required("admin", "manager")
def project_assign(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    employees = User.objects.filter(profile__role="employee").order_by("username")

    if request.method == "POST":
        employee_id = request.POST.get("employee")
        employee = get_object_or_404(
            User, id=employee_id, profile__role="employee"
        )
        ProjectMember.objects.get_or_create(
            project=project,
            employee=employee,
        )
        messages.success(request, "Employee assigned to project.")
        return redirect("project_list")

    return render(request, "taskapp/assign_employee.html", {
        "project": project,
        "employees": employees,
    })


@login_required
def task_list(request):
    role = get_role(request.user)

    tasks = Task.objects.select_related("project", "assigned_to").all()

    if role == "employee":
        tasks = tasks.filter(assigned_to=request.user)

    status = request.GET.get("status", "")
    priority = request.GET.get("priority", "")
    sort = request.GET.get("sort", "")

    if status:
        tasks = tasks.filter(status=status)
    if priority:
        tasks = tasks.filter(priority=priority)

    if sort == "due_date":
        tasks = tasks.order_by("due_date")
    elif sort == "priority":
        tasks = tasks.order_by(
            Case(
                When(priority="high", then=1),
                When(priority="medium", then=2),
                When(priority="low", then=3),
            )
        )
    else:
        tasks = tasks.order_by("-created_at")

    return render(request, "taskapp/tasks.html", {
        "tasks": tasks,
        "status": status,
        "priority": priority,
        "sort": sort,
        "role": role,
    })


@role_required("admin", "manager")
def task_add(request):
    form = TaskForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Task created successfully.")
        return redirect("task_list")

    return render(request, "taskapp/task_form.html", {
        "form": form,
        "title": "Add Task",
    })


@login_required
def task_edit(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    role = get_role(request.user)

    if role == "employee" and task.assigned_to != request.user:
        messages.error(request, "You can edit only your assigned tasks.")
        return redirect("task_list")

    if role == "employee":
        form = TaskForm(request.POST or None, instance=task)
        for field in ["project", "assigned_to", "title", "description", "priority", "due_date"]:
            form.fields[field].disabled = True
        form.fields["status"].disabled = False
    else:
        form = TaskForm(request.POST or None, instance=task)

    if request.method == "POST" and form.is_valid():
        if role == "employee":
            task.status = form.cleaned_data["status"]
            task.save()
        else:
            form.save()
        messages.success(request, "Task updated successfully.")
        return redirect("task_list")

    return render(request, "taskapp/task_form.html", {
        "form": form,
        "title": "Edit Task",
    })


@role_required("admin", "manager")
def task_delete(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted successfully.")
        return redirect("task_list")

    return render(request, "taskapp/confirm_delete.html", {
        "object": task,
        "type": "task",
    })


@login_required
def overdue_tasks(request):
    tasks = Task.objects.filter(
        due_date__lt=timezone.localdate()
    ).exclude(status="done")

    if get_role(request.user) == "employee":
        tasks = tasks.filter(assigned_to=request.user)

    return render(request, "taskapp/overdue.html", {"tasks": tasks})
