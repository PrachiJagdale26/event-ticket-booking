# Turnstile: Event Ticket Booking System

A full-stack ticket booking app built test-first for the Incubyte TDD kata. People sign up, browse upcoming events, filter them by name, venue, category, date and price, and book tickets. Afterwards they can review or cancel their bookings. Admins create, edit and delete events and add seats.

**Live demo:** https://turnstile-tickets.onrender.com (free Render instance, so the first visit after a quiet spell can take up to a minute to wake up).

![Events dashboard](docs/screenshots/02-events.jpg)

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Running it locally](#running-it-locally)
- [Deployment](#deployment)
- [API reference](#api-reference)
- [Business rules and design decisions](#business-rules-and-design-decisions)
- [Tests and test report](#tests-and-test-report)
- [Screenshots](#screenshots)
- [Project structure](#project-structure)
- [My AI Usage](#my-ai-usage)

## Features

**Everyone (logged in)**
- Register and log in. Sessions use JWT bearer tokens.
- Browse upcoming events, shown as ticket stubs colour-coded by category.
- Search and filter by event name, venue or city, category, date range and price range.
- Book tickets with a quantity picker. The total updates as you choose, and the count can't go over the seats left.
- The Book button is disabled when an event is sold out or has already started.
- "My bookings" splits bookings into upcoming and past/cancelled. Each booking can be cancelled, after a confirmation step, until the event starts.

**Admins**
- Create, edit and delete events.
- Add seats to an event, e.g. to reopen a sold-out show.
- Admin accounts are created from the command line only. Nobody can sign up as an admin.

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2 |
| Database | SQLite file by default; PostgreSQL works via `DATABASE_URL` (driver included) |
| Auth | bcrypt password hashes, JWT (PyJWT), `Authorization: Bearer <token>` |
| Backend tests | pytest, pytest-cov, FastAPI TestClient. Each test gets its own SQLite **file** database. |
| Frontend | React 19, TypeScript, Tailwind CSS 4, React Router 7, Vite 6 |
| Frontend tests | Vitest, React Testing Library, user-event, jsdom |

## Running it locally

### Prerequisites
- Python 3.12+
- Node.js 20+ and npm

### 1. Backend (API on http://localhost:8000)

```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate      macOS/Linux:  source .venv/bin/activate
pip install -r requirements-dev.txt

cp .env.example .env                   # optional: edit JWT_SECRET / DATABASE_URL

# Create an admin account and some sample events
python -m app.cli create-admin --name "Admin" --email admin@turnstile.test --password "admin-pass-123"
python -m app.cli seed-demo

# Start the API
uvicorn app.main:create_app --factory --reload --port 8000
```

Interactive API docs: http://localhost:8000/docs

The database is `backend/tickets.db`, created automatically. To use PostgreSQL instead, set e.g.
`DATABASE_URL=postgresql+psycopg2://tickets:tickets@localhost:5432/tickets` in `backend/.env`.

### 2. Frontend (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server forwards `/api` to `http://localhost:8000`, so no CORS setup is needed in development. If the API is hosted somewhere else, set `VITE_API_URL` and add the frontend's origin to `CORS_ORIGINS` in `backend/.env`.

Log in with the admin account created above, or register a normal user from the sign-up page.

### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///backend/tickets.db` | SQLAlchemy database URL |
| `JWT_SECRET` | dev-only value | **Change in production.** Signs access tokens. |
| `JWT_EXPIRE_MINUTES` | `120` | Token lifetime |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated browser origins allowed to call the API |
| `VITE_API_URL` (frontend) | empty (same origin) | Base URL of the API |

## Deployment

The app deploys as one Docker service: the image builds the React app, and FastAPI serves both the API and the UI from the same address, so no CORS setup is needed.

**Render + Neon (free, no card):**

1. Create a free Postgres project on [Neon](https://neon.tech) and copy its connection string (`postgresql://…?sslmode=require`).
2. On [Render](https://render.com), choose **New → Blueprint** and pick this repository. Render reads [`render.yaml`](render.yaml).
3. Fill in the values it asks for: `DATABASE_URL` (the Neon string), `ADMIN_EMAIL` and `ADMIN_PASSWORD` (the first admin, created on startup). `JWT_SECRET` is generated for you and `SEED_DEMO=true` adds the sample events.

Tables are created on first start. The free Render service sleeps after 15 idle minutes, so the first request after that takes up to a minute.

`railway.json` covers the same image on Railway, and any host that runs a Dockerfile and sets `PORT` will work.

| Extra variable | Purpose |
|---|---|
| `FRONTEND_DIST` | Folder of the built UI. Set inside the image. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME` | Create or promote this admin on startup |
| `SEED_DEMO` | `true` adds the sample events, skipping any that already exist |

## API reference

All endpoints except register and login need `Authorization: Bearer <token>`. Errors always come back as `{"detail": "<readable message>"}`.

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/api/auth/register` | anyone | `{name, email, password}` → 201 user. Email is case-insensitive and must be unique (409). |
| POST | `/api/auth/login` | anyone | `{email, password}` → `{access_token, token_type, user}`. 401 on bad credentials. |
| GET | `/api/auth/me` | user | The logged-in user |
| GET | `/api/events` | user | Upcoming events, soonest first |
| GET | `/api/events/search` | user | Query params: `name`, `venue` (partial, case-insensitive), `category`, `date_from`, `date_to` (YYYY-MM-DD, inclusive, UTC), `min_price`, `max_price` (inclusive) |
| GET | `/api/events/:id` | user | One event |
| POST | `/api/events` | admin | Create. 409 if the event code exists. |
| PUT | `/api/events/:id` | admin | Partial update of any field except seats. 409 on a duplicate code. |
| DELETE | `/api/events/:id` | admin | 204. 409 if the event has confirmed bookings. |
| POST | `/api/events/:id/add-seats` | admin | `{seats}`: a whole number ≥ 1 |
| POST | `/api/events/:id/book` | user | `{tickets}`: a whole number ≥ 1 and ≤ seats available → 201 booking |
| GET | `/api/bookings/me` | user | Your bookings, newest first, including cancelled ones |
| POST | `/api/bookings/:id/cancel` | owner | Cancels and returns the seats |

An event looks like:
```json
{ "id": 3, "event_code": "PYCON-IN", "name": "PyCon India", "venue": "NIMHANS Convention Centre, Bengaluru",
  "category": "conference", "description": "…", "starts_at": "2027-01-14T04:00:00Z",
  "ticket_price": 3500.0, "seats_available": 600 }
```

## Business rules and design decisions

Every rule from the brief has its own tests in `backend/tests/`.

| Rule | How it's enforced |
|---|---|
| **Unique event code** | Codes are trimmed and upper-cased, so `rock-1` and `ROCK-1` clash. A friendly pre-check runs first, then a unique index in the database catches races. Updating an event while keeping its own code is not a conflict. |
| **Ticket count** | `StrictInt ≥ 1`, so `0`, `-1`, `2.5`, `"2"`, `true` and `null` are all rejected (422). Asking for more tickets than seats available gives 400 `Only N seats available`. Seats never change on a failed request. |
| **No past events** | Booking an event whose start time has passed gives 400 `This event has already started`. The server's clock decides, never the browser's. |
| **Booking record** | Each booking stores the user, event, tickets, `unit_price` (the price when booked), `total_price`, `booked_at`, `status` and `cancelled_at`. Later price changes don't affect existing bookings. |
| **Cancellation** | Only the owner can cancel (403 for anyone else, admins included), only before the event starts (400), and only once (409). Cancelling returns the seats. |

**Overbooking under concurrency.** Seats are reserved with a single conditional statement:
`UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n AND starts_at > now RETURNING ticket_price`.
If two people race for the last seats, the database lets only one through, and the price snapshot comes from the same atomic step. `test_bookings_concurrency.py` has 12 threads compete for 5 seats; exactly 5 succeed. Cancelling is conditional on `status = 'confirmed'` in the same way, so a double click can't return seats twice.

**Other decisions**
- **Admins:** `role` in the register body is ignored. Admins come from `python -m app.cli create-admin`, which creates a new admin or promotes an existing user.
- **Deleting events:** refused (409) while any booking is confirmed, so customers never lose a booking silently. Events whose bookings are all cancelled can be deleted, and those cancelled bookings go with them.
- **Seat counts in PUT:** not allowed. Seats change only through add-seats, so an edit can't overwrite seats that were sold in the meantime.
- **Events in the past:** cannot be created, and an event cannot be moved into the past.
- **Time:** stored as UTC on every database (custom `UTCDateTime` column type). The API only accepts timezone-aware datetimes and always returns `…Z`. The UI shows local time.
- **Money:** `Decimal` / `NUMERIC(10,2)` internally, a JSON number on the wire, shown in ₹.
- **Search:** only upcoming events are matched. Text filters escape SQL `LIKE` wildcards, so searching `%` doesn't match everything.
- **Login errors:** an unknown email and a wrong password give the same message, so the API doesn't reveal which emails are registered.
- **Layering:** routers (HTTP) → services (business rules, which raise domain errors such as `ConflictError`) → SQLAlchemy models. One error handler maps domain errors to status codes, so the services don't depend on FastAPI.

**Known limitations**
- Tables are created at startup with `create_all`. A real deployment should add Alembic migrations.
- The admin screen lists upcoming events only (the same `GET /api/events` the brief defines).
- Tokens are kept in `localStorage`. An httpOnly cookie would be safer against XSS, but this project keeps the brief's bearer-token design.

## Tests and test report

```bash
# Backend: 99 tests, 96% line coverage
cd backend && pytest --cov=app --cov-report=term-missing

# Frontend: 43 tests
cd frontend && npm test            # or: npm run coverage
```

Full output from the latest run is saved in [`docs/test-report/backend.txt`](docs/test-report/backend.txt) and [`docs/test-report/frontend.txt`](docs/test-report/frontend.txt).

| Suite | Tests | Result | Coverage |
|---|---|---|---|
| Backend (pytest) | 99 | all passing | 96% lines |
| Frontend (Vitest) | 43 | all passing | 84% lines |

The backend tests are API tests: they go through HTTP into a real SQLite file database, so they exercise validation, auth, services and SQL together. They cover auth and token edge cases, event CRUD, uniqueness, search, every booking and cancellation rule, the delete-with-bookings rule, the CLI and concurrent booking. The frontend tests cover the availability rules, the API client, the ticket card, the booking dialog, the event form, the route guards and each page's main flows.

**TDD in the history.** Almost every feature is a `test: …` commit, with the new tests failing, followed by a `feat: …` commit that makes them pass, with `refactor: …` commits where useful. See `git log --oneline`.

## Screenshots

| | |
|---|---|
| ![Login](docs/screenshots/01-login.jpg) Log in | ![Events](docs/screenshots/02-events.jpg) What's on, with filters |
| ![Booking](docs/screenshots/03-booking-dialog.jpg) Booking dialog with live total | ![My bookings](docs/screenshots/04-my-bookings.jpg) My bookings, with a cancelled booking |
| ![Admin](docs/screenshots/05-admin-events.jpg) Manage events (admin) | ![New event](docs/screenshots/06-admin-new-event.jpg) New event form |

Mobile:

<img src="docs/screenshots/07-mobile.jpg" alt="Events page on a phone" width="280">

## Project structure

```
backend/
  app/
    main.py            app factory: settings, database, routers, error handlers
    config.py          settings from environment / backend/.env
    database.py        engine, sessions, get_db dependency
    models.py          User, Event, Booking (+ UTC datetime column type)
    security.py        bcrypt + JWT
    deps.py            get_current_user, require_admin
    errors.py          domain errors → JSON responses
    schemas/           Pydantic request/response models
    services/          auth, event and booking business logic
    routers/           HTTP routes
    cli.py             create-admin, seed-demo
  tests/               pytest suite (one SQLite file per test)
frontend/
  src/
    api/               fetch client, endpoint functions, types
    auth/              AuthContext (token, current user)
    components/        TicketStub, BookingDialog, EventForm, FilterBar, Modal, Layout…
    pages/             Login, Register, Events, My bookings, Admin
    lib/               availability rules, formatting, categories
docs/
  screenshots/  test-report/
prompts/               raw AI chat history (see My AI Usage)
```

## My AI Usage

### Tools I used
- **Claude Code** (Anthropic's coding agent, running the Claude Opus 5.5 model) in the Claude desktop app, for the whole project.

### How I used it
- **Understanding the brief:** I gave Claude the assessment PDF and used it as a sparring partner. It summarised the requirements and pointed out hidden traps: overbooking under concurrency, strict ticket-count validation, price snapshots, admin bootstrapping, route ordering for `/search`, and time zones. It also proposed a plan and a stack.
- **Test-first implementation:** For each slice (auth, events, search, bookings, then frontend components and pages), Claude wrote the failing tests, committed them, wrote the code to make them pass, and committed again. It ran the suites after every step.
- **Debugging:** Claude diagnosed tooling problems along the way. The newest Vite and jsdom don't run on Node 20.16, so it pinned versions that do. It also replaced a deprecated httpx test client, fixed an escaping bug in the LIKE-wildcard handling, and turned on `clearMocks` when mock call counts leaked between tests.
- **Design:** Claude proposed the "ticket stub" visual identity (palette, type, perforated stub). It then checked the running app in a browser, ran the book → cancel flow end to end, and captured the screenshots in this README.
- **Docs:** Claude drafted this README and generated the test reports.

Every commit where AI helped carries a `Co-authored-by: Claude Opus 5.5 <AI@users.noreply.github.com>` trailer. The full, unedited chat history is in [`prompts/`](prompts/).

### Reflection

> **TODO (Prachi):** write this part in your own words before submitting. For example: what you checked or changed yourself, where the AI's first answer was wrong or needed steering, what you learned (e.g. atomic UPDATEs for concurrency), and how AI changed your speed and the way you worked.
