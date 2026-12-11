# EventHub

EventHub is a responsive event discovery and ticket booking application built for the Incubyte TDD assessment. The repository keeps a React/Vite client and a FastAPI service in separate directories. This delivery covers the Phase 1 foundation and the assessment's core event booking flows; it does not include payment processing or external integrations.

## Problem and scope

Attendees need to find events, see current availability, reserve tickets, and manage their bookings. Administrators need to publish events and review inventory and bookings. EventHub provides these local application workflows while keeping the booking and inventory rules on the API.

### Included

- Account registration, login, and bearer-token session handling.
- Public event listing, search, category/date/price filters, and event details.
- Admin event create, edit, delete, and inventory adjustment.
- Ticket booking, attendee booking history, and cancellation with inventory restoration.
- Admin event creation and management, a booking-status filtered booking desk, booking cancellation, ticket inventory controls, and gross ticket sales summaries by event.
- SQLite persistence and health reporting.

### Out of scope

Payment processing, email delivery, social sign-in, deployment infrastructure, and production-grade account recovery are not part of this phase.

## Technology

- **Frontend:** React, JavaScript, Vite, Tailwind CSS, React Router, Axios
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic
- **Storage:** SQLite
- **Tests:** Pytest and HTTPX; Vitest and React Testing Library

## Architecture

```text
frontend/src/{components,context,pages,services}  React UI and API client
backend/app/{routes,services,schemas,models}       HTTP, rules, validation, ORM
backend/app/{core,dependencies}                    JWT/password security and guards
backend/tests                                      isolated API and database tests
```

The API owns validation and booking rules. SQLAlchemy models describe users, events, and bookings. Test fixtures use a temporary SQLite database, separate from the local development database. SQLite foreign keys are enabled. Ticket reservation is performed as a conditional database update so concurrent requests cannot sell the same last seat twice. Cancellation changes the booking state and restores inventory in the same transaction.

The admin dashboard totals gross ticket sales from confirmed bookings, both overall and per event. Cancelled bookings remain in the history and are excluded from these totals. The application does not process payments, so the dashboard reports booking value rather than settled cash or net profit.

### Data model

- **User:** name, unique email, password hash, attendee/admin role.
- **Event:** unique code, title, description, category, venue, start time, ticket price, available seats.
- **Booking:** attendee, event, ticket quantity, server-calculated total, status, timestamps.

Passwords are bcrypt-hashed. Signed access tokens use an environment-provided JWT secret. Admins are provisioned through a local interactive CLI rather than an open public role-selection field.

## API overview

Interactive API documentation is available at `/docs` when the backend is running.

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/api/health` | Public | Application and database connectivity |
| POST | `/api/auth/register` | Public | Create attendee account |
| POST | `/api/auth/login` | Public | Obtain access token |
| GET | `/api/auth/me` | Signed in | Read current account |
| GET | `/api/events` | Public | Browse and filter upcoming events |
| GET | `/api/events/{event_id}` | Public | Event details |
| POST | `/api/events` | Admin | Create event |
| PUT | `/api/events/{event_id}` | Admin | Update event |
| DELETE | `/api/events/{event_id}` | Admin | Delete event without booking history |
| POST | `/api/events/{event_id}/book` | Signed in | Reserve tickets |
| GET | `/api/bookings/me` | Signed in | Current attendee's bookings |
| POST | `/api/bookings/{booking_id}/cancel` | Owner | Cancel an eligible booking |
| GET | `/api/events/admin` | Admin | All event inventory |
| GET | `/api/bookings` | Admin | Booking overview |
| GET | `/api/admin/dashboard` | Admin | Booking counts, tickets sold, and gross ticket sales by event |
| POST | `/api/admin/bookings/{booking_id}/cancel` | Admin | Cancel an upcoming booking and restore its seats |

## Prerequisites

- Python 3.11+
- Node.js 20.19+ or 22.12+ and npm (Vite runtime requirement)
- Git

## Setup

Run these commands from the repository root in PowerShell:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/Activate.ps1
python -m pip install -r backend/requirements.txt
Copy-Item .env.example .env
```

Replace the example JWT secret in `.env` with a private random value of at least 32 bytes. For example, generate one without putting it in source control:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Set `JWT_SECRET_KEY` in `.env` to the generated value. The default SQLite file is `backend/data/eventhub.sqlite3`; its absolute path is resolved relative to the backend application, independent of the current terminal directory. `DATABASE_URL` is optional. `FRONTEND_ORIGINS` defaults to local Vite origins.

### Start the backend

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

API: <http://localhost:8000> · API docs: <http://localhost:8000/docs> · Health: <http://localhost:8000/api/health>

Create the first administrator interactively:

```powershell
Push-Location backend
python -m app.cli create-admin --name "Event Admin" --email admin@example.com
Pop-Location
```

### Start the frontend

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Vite serves the app at <http://localhost:5173>. It uses `http://localhost:8000` by default. To point it to another backend, set `VITE_API_BASE_URL` in `frontend/.env.local` (for example, `VITE_API_BASE_URL=http://localhost:8000`).

## Tests and build

From the repository root:

```powershell
python -m pytest -c backend/pytest.ini backend
cd frontend
npm test
npm run build
```

Backend tests use isolated temporary databases and cover validation, authentication/authorization, event management, ticket availability, attendee/admin cancellation, sales summaries, and health. Frontend tests cover the rendered application, page flows, dashboard metrics, booking cancellation, and route protections. Test-first RED runs were captured during implementation; the recorded progression is summarized in `TEST_REPORT.md`.

## Screenshots

The running EventHub page was visually checked locally. No image captures have been saved under `screenshots/` yet; capture the real running page and add those image files there before sharing a visual walkthrough.

## Environment and Git hygiene

Copy `.env.example` to `.env` for local settings. Never commit `.env`, virtual environments, `node_modules`, SQLite files, build output, or test caches. `.gitignore` excludes these paths.

## Deployment preparation

For a deployment, provide a private `JWT_SECRET_KEY` of at least 32 bytes and a `DATABASE_URL` pointing to persistent storage; set `FRONTEND_ORIGINS` to the deployed frontend origin and build the frontend with `VITE_API_BASE_URL` set to the deployed API root. Start the API with `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000` from the repository root, and build the client with `npm run build` from `frontend/`. This repository has not been deployed; SQLite persistence and HTTPS termination must be provisioned by the target host.

## AI usage

- **Tool:** OpenAI Codex in this chat, running GPT-6.
- **Assistance:** Repository inspection, architecture and implementation planning, test authoring, feature implementation, debugging, and documentation.
- **Review and verification in this session:** The agent inspected API authorization and transaction rules, wrote tests before the related implementation, reviewed the resulting files, ran backend/frontend suites and the production build, and checked the local health endpoint, SQLite connection, and live EventHub UI. See `TEST_REPORT.md` for the actual results and limitations.
- **Human review:** This README does not claim that the assessment candidate has completed a personal line-by-line review or can explain all implementation choices. The candidate should do so before submission.
- **Mistakes and limits found:** The expanded app shell initially had a health-check client but no visible connection state; a test-first follow-up added it. Admin sales show confirmed booking value, not settled payments or net profit, because no payment or event-cost data exists. Some initial RED output was not saved as full logs; see `TEST_REPORT.md`.

The official Incubyte article describing its assessment says AI tools are allowed and emphasizes explaining how they were used and understanding the submitted code. See [Incubyte's assessment interview article](https://incubyte.co/wait-were-actually-building-something/).

The visible user/assistant message transcript and the complete attached assessment prompt are saved in [prompts/conversation.md](prompts/conversation.md). The export omits private system/developer instructions, internal reasoning, and raw tool output items.

## Known limitations

- No payment, email, password reset, refresh-token rotation, or deployed hosting environment.
- Admin provisioning is a local CLI operation; no public role escalation is exposed.
- SQLite is appropriate for this assessment and local use, not a horizontally scaled booking deployment.
- No sample event data is seeded; create an admin and add events to explore the workflows.
