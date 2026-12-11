# EventHub — Event Discovery & Ticket Booking Platform

A full-stack event discovery and ticket booking application built for the **Incubyte TDD Assessment**. EventHub enables attendees to discover events, check ticket availability, reserve seats, and manage bookings, while administrators can manage event listings, inventory, bookings, and sales summaries.

The application is built with **React, FastAPI, and SQLite**, with booking and inventory rules enforced at the API and database layers.

<p align="center">
  <strong>EventHub</strong><br/>
  Discover events. Reserve your seat. Be part of the experience.
</p>

---

## Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Application Screenshots](#application-screenshots)
- [Demo](#demo)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Core Engineering Decisions](#core-engineering-decisions)
- [Data Model](#data-model)
- [API Reference](#api-reference)
- [Getting Started](#getting-started)
- [Running the Tests](#running-the-tests)
- [Environment Configuration](#environment-configuration)
- [Project Structure](#project-structure)
- [Security Considerations](#security-considerations)
- [Known Limitations](#known-limitations)
- [AI Usage & Development Transparency](#ai-usage--development-transparency)

---

## Project Overview

Event booking systems need to keep event availability accurate while handling multiple users attempting to reserve tickets. They also need clear separation between attendee and administrator capabilities.

EventHub addresses these requirements through a role-based application with:

- A responsive React frontend for event discovery and booking.
- A FastAPI backend responsible for validation, authorization, and business rules.
- SQLAlchemy models backed by SQLite for persistent storage.
- Automated backend and frontend tests.
- Transaction-safe ticket reservation and cancellation workflows.

**Project scope:** This delivery covers the Phase 1 foundation and the assessment's core event-booking workflows. Payment processing and external integrations are intentionally excluded.

## Features

### Attendee experience

- Register and log in securely.
- Browse upcoming events and view event details.
- Search events and filter by category, date, and price.
- Check current ticket availability.
- Select a ticket quantity and reserve seats.
- View personal booking history.
- Cancel eligible bookings before an event begins.

### Administrator experience

- Create, update, and delete events.
- Manage ticket inventory and add seats.
- View all events and booking records.
- Filter bookings by booking status.
- Cancel eligible upcoming bookings.
- Review booking counts, tickets sold, and gross booking value.
- View sales summaries at overall and event level.

### Platform capabilities

- Persistent SQLite storage.
- JWT-based authentication.
- Role-based authorization.
- Password hashing with bcrypt.
- API health endpoint and interactive Swagger documentation.
- Automated backend and frontend test suites.

## Application Screenshots

Screenshots from the locally running application are available in the [`ss/`](./ss/) directory.

> The images below can be embedded individually once their exact filenames are known.

**Suggested screenshot coverage:**
- Event discovery and home page
- Event details and ticket selection
- Booking confirmation
- My Bookings / My Tickets
- Organizer Dashboard
- Admin Command Center

[Browse the screenshots](./ss/)

## Demo

A walkthrough video demonstrates the primary EventHub user journeys, including event discovery, ticket booking, booking management, and administrator workflows.

https://app.heygen.com/videos/eventra-project-demo-male-indian-english-voiceover-58af0da40fb8c60cd22efc1e2142d967



## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Styling | Tailwind CSS |
| Routing | React Router |
| API communication | Axios |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Database | SQLite |
| Authentication | JWT, bcrypt |
| Backend testing | Pytest, HTTPX |
| Frontend testing | Vitest, React Testing Library |

## Architecture

EventHub follows a frontend–backend architecture. The frontend handles presentation and user interaction, while the backend owns business logic, validation, authorization, and persistence.

```text
                 ┌──────────────────────────┐
                 │       React Client       │
                 │                          │
                 │  Pages · Components      │
                 │  Context · API Services  │
                 └────────────┬─────────────┘
                              │
                         HTTP / JSON
                              │
                 ┌────────────▼─────────────┐
                 │       FastAPI API        │
                 │                          │
                 │  Routes · Dependencies   │
                 │  Authentication          │
                 │  Business Services       │
                 │  Pydantic Schemas        │
                 └────────────┬─────────────┘
                              │
                         SQLAlchemy
                              │
                 ┌────────────▼─────────────┐
                 │        SQLite DB         │
                 │                          │
                 │  Users · Events          │
                 │  Bookings                │
                 └──────────────────────────┘
```

The backend is divided into routes, services, schemas, models, core security utilities, and dependencies. This separation keeps HTTP handling, business rules, validation, and persistence responsibilities distinct.

## Core Engineering Decisions

### 1. Transaction-safe ticket reservation

A booking must never reduce available inventory below zero. Instead of relying only on an application-level availability check, the reservation uses a conditional database update.

This ensures that the inventory is updated only when sufficient seats remain, reducing the risk of two concurrent booking requests reserving the same final seats.

### 2. Atomic cancellation

Cancellation updates the booking status and restores the corresponding ticket inventory within the same database transaction.

This keeps booking history and event availability consistent. A cancelled booking cannot be cancelled again.

### 3. Server-side price calculation

The backend calculates the booking total using the event's stored ticket price and requested quantity. The client does not determine the authoritative booking amount.

### 4. Role-based access control

Attendee and administrator permissions are enforced by the backend. Administrator accounts are provisioned through a local CLI command rather than a public role-selection field during registration.

### 5. Isolated test database

Backend tests use temporary SQLite databases instead of the local development database. This prevents test execution from modifying local application data.

### 6. Meaningful sales reporting

The admin dashboard reports gross booking value from confirmed bookings, both overall and per event. Cancelled bookings are excluded.

Since the application does not process payments, these figures represent booking value—not settled cash, revenue recognition, or net profit.

## Data Model

The application uses three primary entities.

| Entity | Important fields | Purpose |
|---|---|---|
| User | Name, email, password hash, role | Stores attendee and administrator accounts |
| Event | Code, title, description, category, venue, start time, ticket price, available seats | Stores event details and inventory |
| Booking | User, event, quantity, total, status, timestamps | Records ticket reservations and their lifecycle |

**Relationships:**
- A user can have multiple bookings.
- An event can have multiple bookings.
- Each booking belongs to one attendee and one event.

Event codes and user email addresses are unique. Booking totals are calculated by the backend.

## API Reference

Interactive API documentation is available at `/docs` when the backend is running.

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/health` | Public | Application and database health |
| POST | `/api/auth/register` | Public | Register an attendee |
| POST | `/api/auth/login` | Public | Authenticate and obtain an access token |
| GET | `/api/auth/me` | Authenticated | Get current account |
| GET | `/api/events` | Public | Browse and filter events |
| GET | `/api/events/{event_id}` | Public | Get event details |
| POST | `/api/events` | Admin | Create an event |
| PUT | `/api/events/{event_id}` | Admin | Update an event |
| DELETE | `/api/events/{event_id}` | Admin | Delete an event without booking history |
| POST | `/api/events/{event_id}/book` | Authenticated | Reserve tickets |
| GET | `/api/bookings/me` | Authenticated | View personal bookings |
| POST | `/api/bookings/{booking_id}/cancel` | Booking owner | Cancel an eligible booking |
| GET | `/api/events/admin` | Admin | View all event inventory |
| GET | `/api/bookings` | Admin | View booking records |
| GET | `/api/admin/dashboard` | Admin | View booking and sales summaries |
| POST | `/api/admin/bookings/{booking_id}/cancel` | Admin | Cancel an eligible booking |

## Getting Started

### Prerequisites

- Python 3.11 or later
- Node.js 20.19+ or 22.12+
- npm
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/vanshul04/incubyte-event-ticket-booking.git
cd incubyte-event-ticket-booking
```

### 2. Configure the backend

Create and activate a virtual environment:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r backend/requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Generate a private JWT secret:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Add the generated value to `.env` as `JWT_SECRET_KEY`. Do not commit the real secret.

### 3. Start the backend

From the repository root:

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

Backend services:

| Service | URL |
|---|---|
| API | http://localhost:8000 |
| Swagger documentation | http://localhost:8000/docs |
| Health endpoint | http://localhost:8000/api/health |

### 4. Create an administrator

Run:

```powershell
Push-Location backend
python -m app.cli create-admin --name "Event Admin" --email admin@example.com
Pop-Location
```

Follow the CLI prompts to complete administrator provisioning.

### 5. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite development URL:

**http://localhost:5173**

The frontend uses `http://localhost:8000` as its default API base URL. To configure another API URL, set `VITE_API_BASE_URL` in `frontend/.env.local`.

## Running the Tests

The project includes separate backend and frontend test suites.

### Backend

From the repository root:

```powershell
python -m pytest -c backend/pytest.ini backend
```

Backend coverage includes:

- Authentication and authorization
- Event creation and management
- Input validation
- Ticket availability and booking
- Attendee and administrator cancellation
- Inventory restoration
- Sales summaries
- Health reporting

### Frontend

From the repository root:

```powershell
cd frontend
npm test
```

Frontend tests cover rendered application behavior, page flows, dashboard metrics, booking cancellation, and route protections.

### Production build

```powershell
npm run build
```

Run this command from the `frontend/` directory.

See [`TEST_REPORT.md`](./TEST_REPORT.md) for the recorded test-first progression, verification results, and known testing limitations.

## Environment Configuration

| Variable | Purpose |
|---|---|
| `JWT_SECRET_KEY` | Secret used to sign access tokens |
| `DATABASE_URL` | Optional database connection URL |
| `FRONTEND_ORIGINS` | Allowed frontend origins |
| `VITE_API_BASE_URL` | Frontend API base URL |

The default database is stored at:

```text
backend/data/eventhub.sqlite3
```

The database path is resolved relative to the backend application. SQLite foreign-key enforcement is enabled.

## Project Structure

```text
EventHub/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── schemas/
│   │   ├── models/
│   │   ├── core/
│   │   ├── dependencies/
│   │   └── cli.py
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── pytest.ini
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   ├── package.json
│   └── vite.config.js
│
├── ss/
│   └── Application screenshots
│
├── prompts/
│   └── conversation.md
│
├── .env.example
├── .gitignore
├── README.md
└── TEST_REPORT.md
```

## Security Considerations

- Passwords are stored as bcrypt hashes, not plaintext.
- Authentication uses signed JWT access tokens.
- Protected operations require authentication.
- Administrator operations require administrator authorization.
- Booking ownership is checked before attendee cancellation.
- Booking totals are calculated server-side.
- Secrets and local environment files are excluded from version control.

## Known Limitations

This is an assessment-focused implementation, not a production payment platform.

- No payment gateway or payment settlement.
- No email notifications or delivery.
- No social sign-in or password recovery.
- No refresh-token rotation.
- Administrator provisioning is performed locally through the CLI.
- No deployed hosting environment is included.
- SQLite is suitable for local assessment use but is not intended as the database for a horizontally scaled booking deployment.
- No sample events are seeded automatically; an administrator must create events before attendees can book tickets.

## Deployment Preparation

For deployment:

1. Configure a private `JWT_SECRET_KEY` of at least 32 bytes.
2. Configure `DATABASE_URL` to point to persistent storage.
3. Set `FRONTEND_ORIGINS` to the deployed frontend origin.
4. Build the frontend with the deployed API URL configured through `VITE_API_BASE_URL`.
5. Run the backend with an appropriate production ASGI server configuration.
6. Provision HTTPS termination and persistent database storage through the hosting environment.

The repository has not been deployed. These are preparation instructions, not a claim of a live production deployment.

## AI Usage & Development Transparency

OpenAI Codex was used as a development assistant during this assessment.

**Areas where AI assistance was used:**
- Repository inspection and implementation planning.
- Architecture and feature planning.
- Test authoring and implementation support.
- Debugging and validation.
- Documentation and code review assistance.

**Verification performed during development:**
- Backend and frontend test suites were run.
- The frontend production build was checked.
- API health and SQLite connectivity were checked locally.
- The running EventHub interface was visually inspected.
- Authentication, authorization, booking, cancellation, and inventory behavior were reviewed.

**Development transparency:**
- Test-first RED runs were captured during implementation, with the recorded progression summarized in `TEST_REPORT.md`.
- Some initial RED output was not preserved as full logs; this limitation is documented in the test report.
- The visible conversation transcript and attached assessment prompt are available in [`prompts/conversation.md`](./prompts/conversation.md). This is not a raw export of every internal system instruction, reasoning trace, or tool output.
- AI assistance is disclosed rather than presenting AI-generated work as exclusively human-authored.
- The candidate should personally review the implementation and be prepared to explain the architecture, database transactions, authorization rules, and testing decisions.

The official [Incubyte assessment article](https://incubyte.co/wait-were-actually-building-something/) discusses the use of AI tools and the importance of understanding and explaining submitted work.

---

## Assessment Focus

EventHub demonstrates a full-stack implementation of the core event-booking lifecycle, with particular attention to:

- Separation of frontend and backend responsibilities.
- Server-side validation and role-based access control.
- Transaction-safe ticket inventory management.
- Booking ownership and cancellation rules.
- Automated testing and documented development decisions.

**Built as part of the Incubyte TDD Assessment.**
