# Initial Codebase Audit

**Project:** Eventra – Event Ticket Booking System  
**Auditor:** Vanshul Lalwani  
**Date:** 2026-12-11  

---

## 1. Overview

Initial technical audit of the codebase prior to Eventra modernization.

---

## 2. Directory Structure & Existing Architecture

- **Backend (`backend/app/`):**
  - `main.py`: FastAPI application, lifespan seeding, auth/venue/event/seat/booking/waitlist/email routes, WebSocket endpoint, static file serving.
  - `database.py`: SQLAlchemy engine (`sqlite:///./tickets.db`) with `WAL` mode and `synchronous=NORMAL`.
  - `models.py`: `User`, `Venue`, `Event`, `ShowSeat`, `Booking`, `Waitlist`, `EmailLog`.
  - `schemas.py`: Pydantic v2 schemas for auth, venues, events, seats, bookings, waitlists, email logs.
  - `auth.py`: PBKDF2-SHA256 password hashing, PyJWT token creation/verification, `get_current_user`, `require_role`.
  - `crud.py`, `email_service.py`, `scheduler.py`, `websocket_manager.py`: Supporting CRUD, mock email/QR generation, background hold-expiry scheduler, and WebSocket broadcast manager.
- **Frontend (`frontend/`):**
  - Vanilla HTML/CSS/JS SPA (`index.html`, `css/style.css`, `js/app.js`). **No React or Tailwind CSS** is currently used.
- **Testing & DevOps:**
  - `test_scenarios.py`: Ad-hoc script using `requests` against a running server (`http://127.0.0.1:8000`). **No `pytest` or FastAPI `TestClient` suite.**
  - `Dockerfile`, `docker-compose.yml`, `deployment_instructions.md`, `requirements.txt`, `run.py`.
  - Stray artifacts: `backend/app/grep.exe.stackdump`, `.Rhistory`.

---

## 3. Identified Bugs, Security Weaknesses & Missing Features

### Security Weaknesses
1. **Hardcoded JWT Secret:** `SECRET_KEY` in `backend/app/auth.py` is hardcoded (`"SUPER_SECRET_TICKET_PLATFORM_KEY_DO_NOT_REVEAL"`).
2. **Static Password Salt:** `hash_password()` in `backend/app/auth.py` uses a fixed salt (`b"ticket_platform_salt_2026_super_secure"`) instead of a per-user random salt.
3. **Unrestricted Role Registration:** `POST /api/auth/register` accepts `role` directly from `UserCreate`, allowing any user to self-register as `ADMIN` or `ORGANIZER`.
4. **Permissive CORS:** `allow_origins=["*"]` with `allow_credentials=True` in `backend/app/main.py`.

### Missing / Incomplete Backend Features
1. **Event Model & Management:**
   - Missing unique `event_code`, `category`, `ticket_price`, `total_seats`, and `available_seats` fields for direct ticket-quantity booking.
   - Missing event update (`PUT`/`PATCH`), event deletion (`DELETE`), and admin seat/availability management endpoints.
   - Missing search (by event name, venue, category) and filtering (by date range, price range).
2. **Booking & Cancellation Rules:**
   - No validation preventing booking of past events.
   - Cancellation rules (owner-only, before event starts, duplicate cancellation guard, atomic seat restoration) need full verification and alignment.
3. **Database & Transactions:**
   - Missing composite/foreign-key indexes on high-query columns (`event_id`, `user_id`, `status`, `date_time`).

### Frontend Gaps
1. Currently vanilla HTML/CSS/JS rather than **React + Tailwind CSS**.
2. Missing dedicated, accessible pages for Login, Registration, Event Discovery, Event Details, Search/Filtering, Ticket Booking, My Bookings, Booking Details, Admin Dashboard, and Create/Edit Event forms.

### Testing Gaps
1. No automated `pytest` + `TestClient` suite covering auth, RBAC, event CRUD, search/filtering, booking/cancellation edge cases, and concurrency.
