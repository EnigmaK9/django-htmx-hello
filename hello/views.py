from django.shortcuts import get_object_or_404, render

from .models import Todo


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _todo_list_context():
    """Return the context dict needed by the todo-list partial."""
    todos = Todo.objects.all()
    return {
        "todos": todos,
        "completed_count": todos.filter(completed=True).count(),
    }


def _todo_response(request, toast_message, toast_type="success"):
    """Render the todo list + a toast notification via OOB swap."""
    ctx = _todo_list_context()
    ctx["toast_message"] = toast_message
    ctx["toast_type"] = toast_type
    return render(request, "hello/partials/todo_response.html", ctx)


# ---------------------------------------------------------------------------
# Page view
# ---------------------------------------------------------------------------

def index(request):
    """Full page load."""
    return render(request, "hello/index.html", _todo_list_context())


# ---------------------------------------------------------------------------
# Todo CRUD (ORM demos)
# ---------------------------------------------------------------------------

def todo_add(request):
    """CREATE — Model.objects.create(**fields)"""
    title = request.POST.get("title", "").strip()
    if title:
        Todo.objects.create(title=title)
        return _todo_response(request, f"Added “{title}”")
    return render(request, "hello/partials/todo_list.html", _todo_list_context())


def todo_toggle(request, pk):
    """UPDATE — .get(pk=…) + .save()"""
    todo = Todo.objects.get(pk=pk)
    todo.completed = not todo.completed
    todo.save()
    verb = "Completed" if todo.completed else "Reopened"
    return _todo_response(request, f"{verb} “{todo.title}”")


def todo_delete(request, pk):
    """DELETE — .filter(pk=…).delete()"""
    todo = Todo.objects.get(pk=pk)
    title = todo.title
    todo.delete()
    return _todo_response(request, f"Deleted “{title}”")


def todo_clear_completed(request):
    """Bulk DELETE — .filter(completed=True).delete()"""
    count, _ = Todo.objects.filter(completed=True).delete()
    if count:
        return _todo_response(request, f"Cleared {count} completed task{'' if count == 1 else 's'}")
    return render(request, "hello/partials/todo_list.html", _todo_list_context())


def todo_edit_form(request, pk):
    """READ (single) — returns the inline-edit form."""
    todo = get_object_or_404(Todo, pk=pk)
    return render(request, "hello/partials/todo_edit.html", {"todo": todo})


def todo_edit(request, pk):
    """UPDATE — change title, instance.save()"""
    todo = get_object_or_404(Todo, pk=pk)
    old_title = todo.title
    title = request.POST.get("title", "").strip()
    if title and title != old_title:
        todo.title = title
        todo.save()
        return _todo_response(request, f"Renamed to “{title}”")
    return render(request, "hello/partials/todo_list.html", _todo_list_context())


def todo_list(request):
    """Returns the full todo list partial (used for cancel edit, etc.)."""
    return render(request, "hello/partials/todo_list.html", _todo_list_context())


# ---------------------------------------------------------------------------
# HTMX-only demos (no database)
# ---------------------------------------------------------------------------

def greeting(request):
    """HTMX partial — returns a greeting fragment."""
    name = request.GET.get("name", "World")
    return render(request, "hello/partials/greeting.html", {"name": name})


def counter(request):
    """HTMX partial — increments a session-stored counter (signed cookie)."""
    count = request.session.get("count", 0) + 1
    request.session["count"] = count
    return render(request, "hello/partials/counter.html", {"count": count})


def reset(request):
    """HTMX partial — resets the session counter."""
    request.session["count"] = 0
    return render(request, "hello/partials/counter.html", {"count": 0})
