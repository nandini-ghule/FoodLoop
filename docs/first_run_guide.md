# FoodLoop first-run guide

This guide explains how to open the project, start its local services and follow one browser request through Django. It assumes Windows PowerShell and the project setup already completed on this computer.

## The project in one picture

```text
Browser asks for /
      ↓
config/urls.py includes apps/core/urls.py
      ↓
apps/core/views.py chooses templates/core/home.html
      ↓
home.html extends templates/base.html and loads static/css/site.css
      ↓
Django sends the finished HTML back to the browser
```

This is the basic Django loop: a URL selects a view, and a view returns a response. Later, models and services will add database-backed workflows to the same path.

## File and folder map

| Path | What it does | Why it matters |
|---|---|---|
| `manage.py` | Runs Django commands for this project. | Use it for checks, tests, migrations and the development server. |
| `config/settings.py` | Holds installed apps, middleware, templates, database settings and static-file settings. | It configures how the whole Django project behaves. It reads private local values from `.env`. |
| `config/urls.py` | Maps top-level paths such as `/` and `/admin/` to URL sets. | This is the first routing step for every web request. |
| `config/wsgi.py`, `config/asgi.py` | Provide standard entry points for web servers. | They are part of Django’s deployment interface; you normally do not edit them during early milestones. |
| `apps/core/urls.py` | Maps `/` to the landing-page view. | Keeping routes near their app helps the project stay organised as it grows. |
| `apps/core/views.py` | Contains `landing_page`, which asks Django to render the home template. | A view receives a request and decides what response to return. |
| `apps/core/tests.py` | Checks that the home page returns successfully and contains expected copy. | Tests catch regressions when the project changes. |
| `apps/accounts/models.py` | Defines FoodLoop users, organisations and receiver capacity. | Models describe the records and relationships Django maps to PostgreSQL tables. |
| `apps/accounts/admin.py` | Makes account and organisation records manageable in Django admin. | It gives staff a review interface before FoodLoop has custom admin pages. |
| `apps/accounts/forms.py`, `views.py`, `urls.py` | Handle signup, authentication routing and signed-in profile updates. | Donor and receiver signups create pending organisations; receiver signups also create a capacity profile. |
| `templates/accounts/` | Contains the account forms and profile page. | These pages reuse FoodLoop's shared layout and styles. |
| `apps/donations/` | Defines surplus food listings and their donor/receiver pages. | Only verified donor organisations can publish; verified receivers can browse active offers. |
| `templates/donations/` | Contains the listing, create and access-required pages. | The listing flow shows quantity, pickup location and collection deadline. |
| `apps/requests/` | Handles receiver requests and donor approval or decline. | Approvals reserve quantities under a database row lock to prevent allocating more than a listing offers. |
| `templates/requests/` | Shows each organisation's incoming or submitted food requests. | Receivers can cancel pending requests; donors decide each pending request. |
| `templates/base.html` | Shared page structure, external CSS/Bootstrap links and template blocks. | Shared layout belongs in one place so future pages can reuse it. |
| `templates/core/home.html` | The landing page content. | Django combines this with the shared base template. |
| `static/css/site.css` | FoodLoop’s colours, layout, responsive rules and illustrations. | Static files are assets such as CSS, JavaScript and images; they are separate from page templates. |
| `requirements.txt` | Lists Python packages the project uses. | It lets a new environment install the same project dependencies. |
| `.venv/` | Project-local Python interpreter and installed packages. | It isolates FoodLoop from packages used by other projects. It is ignored by Git. |
| `.env` | Private local settings such as the PostgreSQL password. | It keeps credentials out of source files and is ignored by Git. Never share it or commit it. |
| `.env.example` | Safe template showing which settings are needed. | It documents names and example values without containing the real database password. |
| `docs/` | Project explanations and diagrams. | This is where design and learning notes accumulate as milestones are completed. |

## Start PostgreSQL

PostgreSQL runs as a Windows service in the background. The database server is separate from Django: closing a PowerShell window or stopping Django does not stop the PostgreSQL service.

Check its status in PowerShell:

```powershell
Get-Service postgresql-x64-18
```

The status should say `Running`. If it says `Stopped`, open **Services** from the Start menu, find **postgresql-x64-18**, and choose **Start**. You only need pgAdmin or `psql` when you want to inspect or manage the database directly; Django connects to it through the settings in `.env`.

For FoodLoop, the key connection pieces are:

- **Host** `127.0.0.1` means this same computer.
- **Port** `5432` is PostgreSQL’s local listening port.
- **Database** `foodloop` is where this project’s data belongs.
- **Role** `foodloop` is the login Django uses for that database.
- **Password** is stored in the ignored `.env` file. The separate `postgres` account is the database administrator account.

The project uses its own `foodloop` role so the web app does not connect as the all-powerful database administrator.

## Start Django and open the site

Open a terminal in VS Code (**Terminal → New Terminal**) or open PowerShell. Move into the project folder:

```powershell
Set-Location 'F:\nandini vscode\PythonProjects\FoodLoop'
```

Activate FoodLoop’s private Python environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

When it is active, PowerShell usually shows `(.venv)` at the start of the prompt. The `python` command now uses FoodLoop’s isolated interpreter and packages.

If PowerShell blocks activation, do not change the computer-wide script policy. You can run the same Django commands through the environment’s interpreter directly, for example:

```powershell
.\.venv\Scripts\python.exe manage.py check
```

Check the Django project configuration:

```powershell
python manage.py check
```

Expected result:

```text
System check identified no issues (0 silenced).
```

Start the local web server:

```powershell
python manage.py runserver
```

Leave that terminal open while you use the site. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser. The address is local to your computer; this development server is not a public deployment. To stop it, return to the terminal and press **Ctrl+C**. That stops Django; PostgreSQL keeps running as a service.

## Run the landing-page test

From the same project folder and activated environment, run:

```powershell
python manage.py test apps.core
```

Django creates a temporary PostgreSQL database named `test_foodloop`, runs the test there, and removes it afterward. This keeps test data away from the regular `foodloop` database. The current landing-page test has passed on this setup.

## Create the database tables

A model is Python’s description of database records; Django’s ORM uses models to work with rows and tables. A migration is Django’s versioned set of instructions for creating or changing those tables.

FoodLoop's custom user model is configured and its initial account migration is included in `apps/accounts/migrations/`. Django projects should choose the user model before applying the first permanent migration, because changing it later requires extra database work. With PostgreSQL running and settings configured, apply the migrations to create the account and built-in Django tables:

```powershell
python manage.py migrate
```

Public signup supports donors, receiving organisations and volunteers. Donor and receiver organisations begin pending review; staff can update their verification status in Django admin. Admin access requires a staff account.

## Small glossary

- **Project:** the Django configuration and set of apps that make up the whole website. Here it is `config/` plus the installed apps.
- **App:** one feature area inside the project. `core` owns public pages and `accounts` owns users and organisations; later apps will own donations and requests.
- **URL pattern:** a rule that connects a web path to a view.
- **View:** Python code that responds to a browser request.
- **Template:** an HTML file Django fills in and returns to the browser.
- **Static file:** a file such as CSS that styles or enhances a page.
- **ORM:** Django’s interface for reading and writing database records using Python models instead of writing SQL for every operation.
- **Migration:** a recorded database schema change generated from model changes.
- **Virtual environment:** an isolated Python installation for one project.
