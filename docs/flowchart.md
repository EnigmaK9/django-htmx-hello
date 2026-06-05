# Flowcharts

## 1. Full request lifecycle (full page load)

```
Browser                    Django URL Router         View                    ORM / DB              Template Engine
  │                              │                    │                        │                       │
  │  GET /                       │                    │                        │                       │
  │─────────────────────────────→│                    │                        │                       │
  │                              │  match '/'         │                        │                       │
  │                              │───────────────────→│                        │                       │
  │                              │                    │  Todo.objects.all()    │                       │
  │                              │                    │───────────────────────→│                       │
  │                              │                    │                        │  SELECT * FROM       │
  │                              │                    │                        │  hello_todo          │
  │                              │                    │                        │  ORDER BY            │
  │                              │                    │                        │  created_at DESC     │
  │                              │                    │←───────────────────────│                       │
  │                              │                    │  [Todo, Todo, ...]     │                       │
  │                              │                    │                                               │
  │                              │                    │  render(index.html, {todos, completed_count})│
  │                              │                    │──────────────────────────────────────────────→│
  │                              │                    │                                               │
  │                              │                    │  {HTML string}                                │
  │                              │                    │←──────────────────────────────────────────────│
  │                              │                    │                                               │
  │                              │  200 OK (HTML)     │                                               │
  │                              │←───────────────────│                                               │
  │  <!DOCTYPE html>...          │                    │                                               │
  │←─────────────────────────────│                    │                                               │
  │                              │                    │                                               │
  │  Browser renders page        │                    │                                               │
  │  htmx.org script loads       │                    │                                               │
  │  hx-* attributes are parsed  │                    │                                               │
```

## 2. HTMX partial request (add todo)

```
Browser (HTMX intercepts form submit)
  │
  │  POST /todos/add/  (title=Learn Django)
  │─────────────────────────────────────────→ Django
  │                                            │
  │                                            │  Todo.objects.create(title="Learn Django")
  │                                            │──────────────────────────→ SQLite
  │                                            │  INSERT INTO hello_todo   │
  │                                            │←──────────────────────────│
  │                                            │                            │
  │                                            │  _todo_response(request, "Added …")
  │                                            │  renders:                   │
  │                                            │    todo_list.html           │
  │                                            │    + toast.html (OOB)       │
  │                                            │                            │
  │  200 OK (HTML fragment)                    │                            │
  │←───────────────────────────────────────────│                            │
  │                                            │                            │
  │  HTMX processes response:                  │                            │
  │  ┌─────────────────────────────────────┐   │                            │
  │  │ 1. Find target "#todo-list"         │   │                            │
  │  │ 2. Swap outerHTML with new list     │   │                            │
  │  │ 3. Find OOB target "#toast-container"│  │                            │
  │  │ 4. Append toast to container        │   │                            │
  │  │ 5. Fire htmx:afterRequest event     │   │                            │
  │  │ 6. Form reset fires (hx-on:after)   │   │                            │
  │  └─────────────────────────────────────┘   │                            │
  │                                            │                            │
  │  Toast auto-dismisses via CSS animation    │                            │
  │  Cleanup script removes DOM node at 3s     │                            │
```

## 3. Inline edit flow

```
User double-clicks title "Learn Django"
  │
  │  GET /todos/3/edit-form/
  │─────────────────────────────→ Django
  │                                │  Todo.objects.get(pk=3)
  │                                │──────────────────────→ SQLite
  │                                │←──────────────────────│
  │                                │
  │                                │  render(todo_edit.html, {todo})
  │                                │  returns: <li> with <form> + <input>
  │                                │
  │  200 OK (<li> edit form)       │
  │←───────────────────────────────│
  │
  │  HTMX swaps #todo-3 outerHTML
  │  Input is focused (autofocus)
  │
  │  ┌─ User presses Enter ──────────────────────┐
  │  │                                            │
  │  │  POST /todos/3/edit/ (title=New Title)    │
  │  │─────────────────────────────→ Django       │
  │  │                                │            │
  │  │                                │  todo = Todo.objects.get(pk=3)
  │  │                                │  todo.title = "New Title"
  │  │                                │  todo.save()
  │  │                                │──────────────────→ SQLite
  │  │                                │  UPDATE hello_todo│
  │  │                                │←──────────────────│
  │  │                                │
  │  │  200 OK (todo list + toast)    │
  │  │←───────────────────────────────│
  │  │
  │  │  HTMX swaps #todo-list
  │  │  Toast: "Renamed to New Title"
  │  └────────────────────────────────────────────┘
  │
  │  ┌─ User presses Escape ─────────────────────┐
  │  │                                            │
  │  │  GET /todos/                               │
  │  │─────────────────────────────→ Django       │
  │  │                                │            │
  │  │  200 OK (todo list, unchanged) │            │
  │  │←───────────────────────────────│            │
  │  │                                │            │
  │  │  HTMX swaps #todo-list         │            │
  │  │  Edit is cancelled             │            │
  │  └────────────────────────────────────────────┘
```

## 4. ORM CRUD operations mapped to SQL

```
┌──────────────────────────────────────────────────────────────────┐
│ Django ORM                          │ SQL (SQLite dialect)       │
├─────────────────────────────────────┼────────────────────────────┤
│ Todo.objects.create(title="A")      │ INSERT INTO hello_todo     │
│                                     │   (title, completed,       │
│                                     │    created_at)             │
│                                     │ VALUES ('A', 0,            │
│                                     │   '2026-06-05 12:00:00')  │
├─────────────────────────────────────┼────────────────────────────┤
│ Todo.objects.all()                  │ SELECT * FROM hello_todo   │
│                                     │ ORDER BY created_at DESC   │
├─────────────────────────────────────┼────────────────────────────┤
│ Todo.objects.filter(completed=True) │ SELECT * FROM hello_todo   │
│                                     │ WHERE completed = 1        │
│                                     │ ORDER BY created_at DESC   │
├─────────────────────────────────────┼────────────────────────────┤
│ todo = Todo.objects.get(pk=3)       │ SELECT * FROM hello_todo   │
│                                     │ WHERE id = 3               │
├─────────────────────────────────────┼────────────────────────────┤
│ todo.completed = True               │ UPDATE hello_todo          │
│ todo.save()                         │ SET completed = 1          │
│                                     │ WHERE id = 3               │
├─────────────────────────────────────┼────────────────────────────┤
│ Todo.objects.filter(pk=3).delete()  │ DELETE FROM hello_todo     │
│                                     │ WHERE id = 3               │
├─────────────────────────────────────┼────────────────────────────┤
│ Todo.objects.filter(                │ DELETE FROM hello_todo     │
│   completed=True).delete()          │ WHERE completed = 1        │
└─────────────────────────────────────┴────────────────────────────┘
```

## 5. Template composition (how the page is built)

```
index.html
├── <!DOCTYPE html>
├── <head> (CSS, HTMX CDN)
├── <body>
│   ├── <nav class="navbar">...</nav>
│   └── <main class="main">
│       ├── <section class="card"> (Todo)
│       │   ├── <form hx-post="{% url 'hello:todo_add' %}">
│       │   ├── {% include "hello/partials/todo_list.html" %}
│       │   │   ├── {% if todos %}
│       │   │   │   ├── <div class="todo-progress">
│       │   │   │   ├── <ul class="todo-items">
│       │   │   │   │   └── {% for todo in todos %}
│       │   │   │   │       └── {% include "hello/partials/todo_item.html" %}
│       │   │   │   │           ├── <button class="todo-check" hx-post="toggle">
│       │   │   │   │           ├── <span class="todo-title" hx-get="edit-form">
│       │   │   │   │           ├── <span class="todo-meta"> (timestamp)
│       │   │   │   │           └── <button hx-post="delete">
│       │   │   │   └── </ul>
│       │   │   │   └── <div class="todo-footer"> (stats + clear)
│       │   │   └── {% else %}
│       │   │       └── <div class="empty-state">
│       │   └── <div class="inline-note">
│       ├── <section class="card"> (Greeting demo)
│       ├── <section class="card"> (Counter demo)
│       ├── <section class="card"> (Live typing demo)
│       └── <section class="card"> (Reference table)
│   └── </main>
├── <div id="toast-container">
└── <script> (toast cleanup)
```

## 6. Session counter flow

```
Browser                              Django
  │                                     │
  │  GET /counter/                      │
  │────────────────────────────────────→│
  │                                     │  read session cookie
  │                                     │  verify HMAC signature
  │                                     │  decode base64 → {"count": 5}
  │                                     │  count = 5 + 1 = 6
  │                                     │  encode → sign → set-cookie
  │                                     │
  │  200 OK                             │
  │  Set-Cookie: sessionid=.eJx...sig  │
  │  <span id="counter-target">6</span> │
  │←────────────────────────────────────│
  │                                     │
  │  HTMX swaps #counter-target         │
  │                                     │
  │  ...next click...                   │
  │                                     │
  │  GET /reset/                        │
  │────────────────────────────────────→│
  │                                     │  session["count"] = 0
  │                                     │
  │  200 OK                             │
  │  <span id="counter-target">0</span> │
  │←────────────────────────────────────│
```

No database query. The session data lives entirely in the signed cookie.
