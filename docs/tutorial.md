# Tutorial

A step-by-step walkthrough of every concept in this project. Read the files alongside this document.

## 1. How Django starts

When you run `python manage.py runserver`:

1. `manage.py` sets `DJANGO_SETTINGS_MODULE=core.settings` and calls `execute_from_command_line`
2. Django reads `core/settings.py` — discovers installed apps, middleware, database config
3. Django imports `hello/apps.py` → registers the `hello` app
4. Django imports `hello/models.py` → registers the `Todo` model
5. Django imports `core/urls.py` → includes `hello/urls.py` → builds the URL routing table
6. The dev server starts listening on port 8000

**Key file:** `manage.py`, `core/settings.py`

## 2. The first request (GET /)

A browser hits `http://127.0.0.1:8000/`.

1. Django's URL router matches `/` → `hello/urls.py` → `views.index`
2. `index(request)` calls `_todo_list_context()` which does `Todo.objects.all()` — this is the ORM
3. The ORM generates `SELECT * FROM hello_todo ORDER BY created_at DESC` and runs it against SQLite
4. Django renders `hello/templates/hello/index.html` with the todo data
5. The template includes `{% include "hello/partials/todo_list.html" %}` — partials compose the page
6. The HTML response (with inline CSS and HTMX attributes) is sent to the browser
7. The browser loads HTMX from the CDN, parses the `hx-*` attributes, and attaches event listeners

**Key files:** `hello/urls.py`, `hello/views.py` (line 23), `hello/templates/hello/index.html`

## 3. Adding a todo (POST /todos/add/)

The user types a title and presses Enter (or clicks "Add task").

1. The `<form>` has `hx-post="{% url 'hello:todo_add' %}"` — HTMX intercepts the submit event
2. HTMX sends a POST request with the form data (`title=...`)
3. Django routes to `views.todo_add`
4. `Todo.objects.create(title=title)` — one line inserts a row. The ORM generates `INSERT INTO hello_todo (title, completed, created_at) VALUES (...)`
5. `_todo_response()` is called, which renders the todo list partial AND a toast partial
6. The toast uses `hx-swap-oob="beforeend"` on `#toast-container` — it's an out-of-band swap
7. HTMX receives the response: swaps the new list into `#todo-list`, appends the toast to `#toast-container`
8. The form is reset via `hx-on--after-request="this.reset()"`

**Key files:** `hello/views.py` (line 32), `hello/templates/hello/partials/todo_response.html`

## 4. The ORM in detail

Every database operation in this project is a single line of Python.

### Create (INSERT)
```python
Todo.objects.create(title="Learn Django")
# SQL: INSERT INTO hello_todo (title, completed, created_at)
#      VALUES ('Learn Django', 0, '2026-06-05 12:00:00')
```

### Read (SELECT)
```python
Todo.objects.all()
# SQL: SELECT * FROM hello_todo ORDER BY created_at DESC

Todo.objects.filter(completed=True)
# SQL: SELECT * FROM hello_todo WHERE completed = 1 ORDER BY created_at DESC

Todo.objects.get(pk=3)
# SQL: SELECT * FROM hello_todo WHERE id = 3
#      (raises DoesNotExist if no match)
```

### Update (UPDATE)
```python
todo = Todo.objects.get(pk=3)
todo.title = "New title"
todo.save()
# SQL: UPDATE hello_todo SET title = 'New title' WHERE id = 3
```

### Delete (DELETE)
```python
Todo.objects.filter(pk=3).delete()
# SQL: DELETE FROM hello_todo WHERE id = 3

Todo.objects.filter(completed=True).delete()
# SQL: DELETE FROM hello_todo WHERE completed = 1
```

### QuerySet chaining
`.objects.all()` and `.objects.filter()` return a QuerySet — a lazy representation of a SQL query. It doesn't hit the database until you iterate over it or call a method like `.count()`, `.delete()`, or render it in a template.

**Key file:** `hello/models.py`, `hello/views.py`

## 5. Partials — the HTMX contract

A **partial** is just an HTML fragment. The key rule:

> A partial must be a valid HTML snippet that makes sense when swapped into the target element. No `<html>`, no `<head>`, no `<body>`.

Example: `greeting.html`
```html
<span style="font-weight:600;">Hello, {{ name }}!</span>
```

When HTMX swaps this into the target `<div>`, the user sees just the greeting. The rest of the page stays exactly as it was.

Contrast this with a traditional server-rendered app: EVERY user action reloads the ENTIRE page. HTMX partials mean only the changed data travels over the wire.

**Key files:** All files in `hello/templates/hello/partials/`

## 6. Out-of-band swaps (toasts)

The toast notification system uses HTMX's OOB (out-of-band) swap:

```html
<!-- This is inside todo_response.html -->
{% include "hello/partials/todo_list.html" %}
<div id="toast-container" hx-swap-oob="beforeend">
  {% include "hello/partials/toast.html" %}
</div>
```

The first element (todo list) targets the element specified by `hx-target` on the button. The second element has `hx-swap-oob="beforeend"` and targets `#toast-container` — a different element entirely. One HTTP response updates two DOM locations.

The toast auto-dismisses via CSS animation:
```css
.toast {
  animation: toastIn .3s ease, toastOut .3s ease 2.5s forwards;
}
@keyframes toastOut { to { opacity: 0; transform: translateY(-8px); } }
```

A 6-line script removes the DOM node after the animation ends.

**Key files:** `hello/templates/hello/partials/todo_response.html`, `hello/templates/hello/partials/toast.html`

## 7. Inline editing (double-click)

Double-clicking a todo title triggers an HTMX request that swaps the entire `<li>` for an edit form:

```
Double-click on title
  → hx-get="/todos/3/edit-form/"
  → hx-target="#todo-3"
  → server returns <li class="todo-item"> containing a <form> with an <input>
  → HTMX swaps the old <li> for the edit-mode <li>
```

Then:
```
Press Enter (or blur the input)
  → hx-post="/todos/3/edit/"
  → server updates the title, returns the full todo list + toast
  → HTMX swaps the entire #todo-list
```

Press Escape:
```
  → hx-get="/todos/"
  → server returns the unmodified todo list
  → HTMX swaps it back, canceling the edit
```

**Key files:** `hello/views.py` (todo_edit_form, todo_edit), `hello/templates/hello/partials/todo_edit.html`

## 8. Sessions without a database

The counter demo stores state in a signed cookie:

```python
def counter(request):
    count = request.session.get("count", 0) + 1   # read from signed cookie
    request.session["count"] = count               # write to signed cookie
    return render(request, "hello/partials/counter.html", {"count": count})
```

The cookie looks like `.eJx...signature...` in the browser. The user can see the data (it's base64-encoded JSON) but cannot modify it without invalidating the signature. This is how Django avoids a database lookup for session data — it's all in the cookie.

Configured in one line:
```python
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
```

**Key files:** `core/settings.py`, `hello/views.py` (counter, reset)

## 9. The template system

Django templates are HTML files with special tags:

| Tag | What it does |
|---|---|
| `{% url 'hello:index' %}` | Generates the URL for the named route |
| `{% include "path/to/file.html" %}` | Inserts another template inline |
| `{% for todo in todos %}...{% endfor %}` | Loops over the queryset |
| `{% if todos %}...{% else %}...{% endif %}` | Conditional rendering |
| `{% with total=todos\|length %}...{% endwith %}` | Creates a scoped variable |
| `{% widthratio a b c %}` | Computes (a / b) * c — used for percentage |
| `{{ variable }}` | Outputs a variable (auto-escaped) |
| `{{ todo.created_at\|date:"M j, g:i a" }}` | Formats a datetime with a filter |

Templates are found because `settings.py` has `APP_DIRS=True`, which tells Django to look in `<app>/templates/` for every installed app.

**Key files:** Every file in `hello/templates/`

## 10. The learning path

If you're new to Django, read the files in this order:

1. `core/settings.py` — understand what's configured
2. `core/urls.py` → `hello/urls.py` — understand routing
3. `hello/models.py` — understand the data layer (30 seconds)
4. `hello/views.py` — understand the request handlers
5. `hello/templates/hello/index.html` — see how the page is composed
6. `hello/templates/hello/partials/` — see how fragments work
7. Go back to `hello/views.py` — it'll make much more sense now
