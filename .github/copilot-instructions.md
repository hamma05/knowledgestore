# Copilot Instructions

## Working directory and environment

- The Django project root is `project/`; run all Django and seeding commands from that directory.
- The workspace virtual environment is at the repository root. Use
  `D:\django mini projet\knowledgestore\Scripts\python.exe` when a specific
  interpreter is needed, or activate the environment and use `python`.
- SQLite is stored at `project/db.sqlite3`. Local data and media should not be
  treated as source-controlled application artifacts.
- Dependencies are declared in `project/requirements.txt`. The installed
  virtualenv currently uses Django 6.0.2, while `project/requirements.txt`
  allows the compatible local deployment dependencies separately.

## Commands

Run these from `project/`:

- For local development, set `$env:DEBUG = "True"` in PowerShell before Django
  commands. Debug mode generates a temporary secret key if none is set.
- Production must provide a stable `SECRET_KEY` and set `DEBUG=False`; startup
  fails if the key is missing, and HTTP is redirected to HTTPS.
- Start the development server: `$env:DEBUG = "True"; python manage.py runserver`
- Run Django system checks: `$env:DEBUG = "True"; python manage.py check`
- Apply database migrations: `python manage.py migrate`
- Create migrations after model changes: `python manage.py makemigrations`
- Run the full Django test suite: `$env:DEBUG = "True"; python manage.py test`
- Run one app test module: `$env:DEBUG = "True"; python manage.py test knowledgestore.tests`
- Run one specific test: `$env:DEBUG = "True"; python manage.py test knowledgestore.tests.TestClass.test_method`
- Collect static assets: `python manage.py collectstatic --noinput`
- Seed the local catalog: `python knowledgestore/popultatebd.py`

Run frontend commands from the repository root:

- Install frontend dependencies: `npm install`
- Build production Tailwind CSS: `npm run build:css`
- Watch and rebuild Tailwind CSS: `npm run watch:css`

After building CSS, run `python manage.py collectstatic --noinput` from
`project/` so WhiteNoise serves the latest stylesheet.

There is currently no dedicated test runner, lint configuration, formatter,
or pre-commit configuration. Django's test command is the test entry point;
`tests.py` contains shop category-filter tests.

The seed script is a standalone Django script, not a management command.
Run it only from `project/`; it sets `DJANGO_SETTINGS_MODULE` itself and
preserves UTF-8 output for Arabic titles. It is idempotent by exact book title
and removes duplicate title rows.

## Architecture

- `project/project/settings.py` configures the Django project, SQLite database,
  custom user model, templates, static files, media, WhiteNoise, and security
  settings.
- `project/project/urls.py` mounts Django admin and delegates application URLs
  to `knowledgestore.urls`.
- `project/knowledgestore/` is the main application:
  - `models.py` owns the custom user and the book, cart, order, and order-line
    models.
  - `views.py` contains function-based request flows and route-level ownership
    checks.
  - `urls.py` is the named route table used throughout templates and redirects.
  - `forms.py` provides address editing through a `ModelForm`.
  - `ratelimit.py` provides a locmem-cache, IP-based login and registration
    limiter.
- `project/project/templates/` contains project-level templates; app templates
  live under `project/project/templates/shopi/`. `base.html` supplies the shared
  header, Tailwind design system, footer, and the `content`, `extra_head`, and
  `extra_scripts` blocks.
- Static project assets are under `project/project/static/`; book covers and
  generated author artwork are under
  `project/project/static/knowledgestore/images/`. Uploaded covers use
  `MEDIA_ROOT = project/media` and are served only in `DEBUG=True`.

The domain flow is: browse/search `Book` records, add them to `Panier`, confirm
delivery in `adresse`, create a `Commande` with `CommandeBooks` line records,
and view or remove those records through order routes.

## Repository-specific conventions

- `AUTH_USER_MODEL` is `knowledgestore.User`. It extends `AbstractUser` and adds
  address fields. Address editing uses `phone_number`; the model also retains a
  legacy `phone` field.
- `Book` has a `category` choice field used by the shop genre filter. Keep its
  values in sync with `Book.CATEGORY_CHOICES` and catalog entries in
  `popultatebd.py`. It supports both uploaded and static covers: `image` is an
  `ImageField` and `urlimg` is a static path string. Templates should prefer
  `image.url`, then `urlimg`, then show no-image fallback.
- Cart and order mutations are keyed by item IDs, not book titles. Titles are
  not unique, and a cart row is identified as `(user, book)` for quantity
  incrementing.
- Views are function-based. Protected views use
  `@login_required(login_url='login')`. Verify ownership by comparing the
  requested user ID or querying with `user=request.user`; do not rely only on
  template visibility.
- Preserve named URL usage and route names; several redirects and template links
  depend on names such as `panier`, `commande`, `adresse`, and
  `saved_addresses`.
- The header and mobile menu render user-specific URL reversals only inside
  `{% if request.user.is_authenticated %}`. Do not reverse `panier` or
  `commande` with `request.user.id` outside that guard.
- Checkout creates one `Commande` and one `CommandeBooks` row for the selected
  cart item, then deletes the cart item. Deleting an order item also deletes the
  empty parent `Commande`.
- The UI mixes English and French labels, and catalog data is primarily Arabic.
  Preserve Unicode data and the current mixed-language presentation when
  editing templates or seed data.
- Tailwind is built locally from `project/assets/css/tailwind.css` using
  `tailwind.config.js` and outputs `project/project/static/tailwind.css`.
  Content scanning includes project templates and app Python files (for form
  widget classes). Use the existing Knowledge Store color and typography
  utility names and Material Symbols markup.
- Search is title-author `icontains` filtering in `shop`; `/search/` is an alias
  to the same view.
- Run `makemigrations` and `migrate` after model changes and keep migration
  files with the application change.
