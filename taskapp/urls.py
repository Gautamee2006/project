from django.urls import path
from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("login/", views.login_view, name="login_page"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),

    path("employees/", views.employee_list, name="employee_list"),
    path("employees/add/", views.employee_add, name="employee_add"),
    path("employees/<int:user_id>/edit/", views.user_edit, name="user_edit"),
    path("employees/<int:user_id>/delete/", views.user_delete, name="user_delete"),

    path("managers/", views.manager_list, name="manager_list"),
    path("managers/add/", views.manager_add, name="manager_add"),

    path("projects/", views.project_list, name="project_list"),
    path("projects/add/", views.project_add, name="project_add"),
    path("projects/<int:project_id>/edit/", views.project_edit, name="project_edit"),
    path("projects/<int:project_id>/delete/", views.project_delete, name="project_delete"),
    path("projects/<int:project_id>/assign/", views.project_assign, name="project_assign"),

    path("tasks/", views.task_list, name="task_list"),
    path("tasks/add/", views.task_add, name="task_add"),
    path("tasks/<uuid:task_id>/edit/", views.task_edit, name="task_edit"),
    path("tasks/<uuid:task_id>/delete/", views.task_delete, name="task_delete"),
    path("tasks/overdue/", views.overdue_tasks, name="overdue_tasks"),
]
