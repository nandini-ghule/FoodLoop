# FoodLoop

**Good food goes further.** FoodLoop is a Django platform concept for helping local food businesses share safe surplus food with nearby community organisations.

This repository is being developed milestone by milestone as an undergraduate project. The landing page describes the intended product; it does not imply active partner organisations, live listings, or measured impact.

## Current milestone

**Milestone 3, Step 3B — Receiver requests and donor decisions**

- Verified donors can publish surplus food listings with category, quantity, pickup location and deadline.
- Verified receivers can request a quantity; donors can review, approve or decline incoming requests.
- Approvals lock the listing while checking allocated quantities to prevent over-allocation.
- Account registration, profile updates and staff organisation review are in place.
- Matching and pickups are not implemented yet.

## Technology

- Python 3.11 or later
- Django 5.2
- PostgreSQL
- Django Templates, Bootstrap 5, CSS and small amounts of vanilla JavaScript

## Local setup

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env`. Set a private Django secret and the PostgreSQL password for the `foodloop` role. Django loads this local file automatically; it is ignored by Git.
4. Create the PostgreSQL database and user as described in the [first-run guide](docs/first_run_guide.md).
5. Run `python manage.py migrate` to create the FoodLoop account tables and Django tables.
6. Start the development server with `python manage.py runserver` and visit `http://127.0.0.1:8000/`.

The development-only fallback secret in settings must be replaced for any shared or deployed environment. Set `DJANGO_DEBUG=False` and configure hosts, HTTPS and production security settings before deployment.

## Project layout

```text
config/                 Django settings, URLs and server entry points
apps/core/              Shared site views and routes
apps/donations/         Surplus food listings
templates/              Django page templates
static/css/             FoodLoop visual system
docs/                   Project requirements and design documentation
```

## Documentation

Start with the [first-run guide](docs/first_run_guide.md) to learn the file layout, run the local database and start the site. The [architecture notes](docs/architecture.md) describe the application boundaries and data model.

Project requirements, database diagrams and workflow documentation will be added under `docs/` as their corresponding milestones are implemented.
