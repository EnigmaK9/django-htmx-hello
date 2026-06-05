from django.urls import path

from . import views

app_name = "hello"
urlpatterns = [
    # Page
    path("", views.index, name="index"),
    # Todo CRUD
    path("todos/", views.todo_list, name="todo_list"),
    path("todos/add/", views.todo_add, name="todo_add"),
    path("todos/<int:pk>/toggle/", views.todo_toggle, name="todo_toggle"),
    path("todos/<int:pk>/delete/", views.todo_delete, name="todo_delete"),
    path("todos/<int:pk>/edit-form/", views.todo_edit_form, name="todo_edit_form"),
    path("todos/<int:pk>/edit/", views.todo_edit, name="todo_edit"),
    path("todos/clear-completed/", views.todo_clear_completed, name="todo_clear_completed"),
    # HTMX demos
    path("greeting/", views.greeting, name="greeting"),
    path("counter/", views.counter, name="counter"),
    path("reset/", views.reset, name="reset"),
]
