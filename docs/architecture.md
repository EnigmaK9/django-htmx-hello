# Architecture

## The stack

```
Browser (HTMX)  ←──→  Django  ←──→  SQLite
  no JS written        Python ORM      single file
```

No REST API. No JSON. No JavaScript framework. HTMX sends plain HTTP requests, Django returns HTML fragments, and HTMX swaps them into the page.

## How Django is wired (the MVT pattern)

Django uses **Model-View-Template** instead of MVC. Here's the difference:

```
  MVC (Rails / Laravel)          MVT (Django)
  ─────────────────────          ─────────────
  Model    → database            Model    → database (same)
  View     → HTML templates      Template → HTML files
  Controller → request logic     View     → request logic
```

So in Django, the "view" is the controller, and the "template" is the view. Keep that swap in your head.

### Request lifecycle

```
Browser                Django                Database
  │                       │                      │
  │  GET /                 │                      │
  │──────────────────────→│                      │
  │                       │  SELECT * FROM todo  │
  │                       │─────────────────────→│
  │                       │←─────────────────────│
  │                       │  render(index.html)  │
  │  200 OK (full page)   │                      │
  │←──────────────────────│                      │
  │                       │                      │
  │  POST /todos/add/     │                      │
  │──────────────────────→│                      │
  │                       │  INSERT INTO todo    │
  │                       │─────────────────────→│
  │                       │←─────────────────────│
  │                       │  render(todo_list)   │
  │  200 OK (HTML frag)   │                      │
  │←──────────────────────│                      │
  │                       │                      │
  │  HTMX swaps fragment  │                      │
  │  into #todo-list div  │                      │
```

### HTMX request flow (the key insight)

A traditional SPA would do this:
```
  Browser → fetch('/api/todos', {method:'POST'}) → JSON response
  Browser → JSON.parse() → update DOM manually
```

HTMX does this instead:
```
  Browser → POST /todos/add/ (normal HTTP form POST)
  Server → returns HTML fragment (not JSON)
  Browser → HTMX swaps fragment into target div
```

The server owns all the rendering. The browser just places fragments where the attributes say.

### What HTMX attributes mean

| Attribute | What it does |
|---|---|
| `hx-get="/url/"` | Fire a GET request to /url/ when triggered |
| `hx-post="/url/"` | Fire a POST request to /url/ when triggered |
| `hx-target="#id"` | Put the response HTML into the element with id="id" |
| `hx-swap="outerHTML"` | Replace the entire target element (default is innerHTML) |
| `hx-trigger="click"` | Trigger on click (default for buttons; forms default to submit) |
| `hx-trigger="keyup changed delay:300ms"` | Trigger after 300ms of no typing |
| `hx-include="input[name='x']"` | Send extra form values alongside the request |
| `hx-swap-oob="true"` | Out-of-band swap — this element targets a different element than hx-target |

## Project structure (annotated)

```
django-htmx-hello/
│
├── manage.py                    # Django's CLI. Every command starts here.
│
├── core/                        # Project package (config, not app logic)
│   ├── settings.py              # Installed apps, middleware, database, sessions
│   ├── urls.py                  # Root URLconf — delegates to hello.urls
│   ├── wsgi.py                  # Production entry point (not used in dev)
│   └── asgi.py                  # Async entry point (not used in this project)
│
├── hello/                       # The app package (all business logic here)
│   ├── apps.py                  # AppConfig — Django discovers this automatically
│   ├── models.py                # Todo model — one class = one database table
│   ├── views.py                 # Request handlers — the "controller" in MVT
│   ├── urls.py                  # URL patterns for this app
│   ├── migrations/              # Auto-generated schema changes
│   │   └── 0001_initial.py      # The migration that created the Todo table
│   └── templates/hello/         # HTML templates (Django looks here because APP_DIRS=True)
│       ├── index.html           # Full page — the only "full" template
│       └── partials/            # HTML fragments returned by HTMX endpoints
│           ├── todo_list.html   # The todo list + progress bar + footer
│           ├── todo_item.html   # Single todo row (checkbox, title, delete)
│           ├── todo_edit.html   # Inline edit form (replaces todo_item on double-click)
│           ├── todo_response.html # Wrapper: todo_list + toast via OOB swap
│           ├── toast.html       # Single toast notification
│           ├── greeting.html    # "Hello, {name}!" fragment
│           └── counter.html     # Counter value fragment
│
└── db.sqlite3                   # SQLite database file (created by migrate)
```

## Data model

```
┌─────────────────────────────────────┐
│ Todo                                │
├─────────────────────────────────────┤
│ id          INTEGER (PK, auto)      │
│ title       VARCHAR(200)            │
│ completed   BOOLEAN (default False) │
│ created_at  DATETIME (auto_now_add)  │
└─────────────────────────────────────┘
```

One Django model class = one database table. Each attribute is a column.

```python
class Todo(models.Model):
    title = models.CharField(max_length=200)     # → VARCHAR(200)
    completed = models.BooleanField(default=False) # → BOOLEAN
    created_at = models.DateTimeField(auto_now_add=True) # → DATETIME
```

## URL routing table

| URL | Method | View | Returns |
|---|---|---|---|
| `/` | GET | `index` | Full page |
| `/todos/` | GET | `todo_list` | Todo list partial |
| `/todos/add/` | POST | `todo_add` | List + toast |
| `/todos/<pk>/toggle/` | POST | `todo_toggle` | List + toast |
| `/todos/<pk>/delete/` | POST | `todo_delete` | List + toast |
| `/todos/<pk>/edit-form/` | GET | `todo_edit_form` | Edit form partial |
| `/todos/<pk>/edit/` | POST | `todo_edit` | List + toast |
| `/todos/clear-completed/` | POST | `todo_clear_completed` | List + toast |
| `/greeting/` | GET | `greeting` | Greeting fragment |
| `/counter/` | GET | `counter` | Counter fragment |
| `/reset/` | GET | `reset` | Counter fragment |

## Session strategy

The counter demo needs server-side state but shouldn't require a database row. Django's signed-cookie session backend stores the session data in a cryptographically signed cookie — the data lives in the browser, but the signature prevents tampering.

```python
# settings.py
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
```

No database table needed. No Redis. Just a cookie with a signature.
