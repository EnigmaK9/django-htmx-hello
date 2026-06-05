# Django + HTMX — Documentation

A minimal Django project that teaches the stack through a working todo app.

## Docs

| File | What it covers |
|---|---|
| [run.md](run.md) | How to run it. 6 commands. |
| [architecture.md](architecture.md) | Project structure, MVT pattern, request lifecycle, URL routing table, data model, session strategy |
| [tutorial.md](tutorial.md) | Step-by-step walkthrough: Django startup, first request, ORM in detail, partials, OOB swaps, inline editing, sessions, template system, learning path |
| [flowchart.md](flowchart.md) | Visual flowcharts: full page load, HTMX partial, inline edit, ORM→SQL mapping, template composition tree, session flow |

## Quick reference

```
django-htmx-hello/
├── core/          # Django project config (settings, root URLs)
├── hello/         # The app (models, views, URLs, templates)
│   └── templates/hello/
│       ├── index.html          # Full page
│       └── partials/           # HTMX fragments
└── docs/          # You are here
```

## Concepts covered

- Django models, migrations, ORM (CRUD)
- URL routing, views, template rendering
- HTMX: `hx-get`, `hx-post`, `hx-target`, `hx-swap`, `hx-trigger`, `hx-include`, `hx-swap-oob`
- Template partials and composition
- Signed-cookie sessions (no database)
- SQLite database (zero config)
- Toast notifications via OOB swaps
- Inline editing with HTMX
