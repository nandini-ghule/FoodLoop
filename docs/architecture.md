# FoodLoop architecture

## Overview

FoodLoop uses a single Django project backed by PostgreSQL. Django views handle HTTP requests, templates render HTML, and reusable service functions will own workflows such as matching and quantity allocation. The browser uses Bootstrap, custom CSS and small vanilla JavaScript enhancements. Leaflet/OpenStreetMap is planned for the donation discovery milestone.

## Application boundaries

| Django app | Responsibility |
|---|---|
| `accounts` | Users, organisation profiles, roles and verification |
| `donations` | Food listings, eligibility and lifecycle history |
| `requests` | Receiver requests, donor decisions and safe allocation |
| `matching` | Explainable proximity, capacity, category and urgency scoring |
| `pickups` | Collector assignments and collection/handover confirmation |
| `notifications` | In-app user notifications |
| `analytics` | Listed and collected quantities, trends and role-based dashboards |
| `core` | Shared public pages and site-level views |

These are planned boundaries. Only `core` exists in Milestone 1.

## Initial data model direction

- A custom Django user stores a role; an organisation is a separate entity with verification state and can be related to multiple users.
- Receiver-specific capacity and preferences belong in a receiver profile.
- A donation records its owner, food and quantity details, collection location and deadline, and current lifecycle state.
- Requests link a receiver organisation to a donation and record the requested amount, decision and timestamps.
- Pickups link an approved request to an optional volunteer and record actual handoff times.
- Donation status history records every transition, actor and timestamp.
- Notifications reference a recipient and related workflow object.
- Reports let users flag a listing for administrator review.

Quantities use explicit units. Allocation uses a transaction and row lock so concurrent approvals cannot reserve more than the donation's available amount. Listed quantity and successfully collected quantity are reported separately.

## Security direction

Roles and organisation verification are checked on the server for every protected workflow. Django CSRF protection, template autoescaping, ORM parameterisation, password validators and uploaded-file validation are retained. Secrets and database credentials are environment-configured rather than committed.
