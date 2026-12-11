# Eventra Implementation Plan

## Priorities & Phases
1. **Phase C — Authentication & Database Architecture:**
   - Move `SECRET_KEY`, `DATABASE_URL`, `CORS_ORIGINS` to environment-backed `config.py`.
   - Use per-user random salt PBKDF2-SHA256 password hashing.
   - Restrict public registration to `CUSTOMER` role (admin-only creation for `ADMIN`/`ORGANIZER` or seeded accounts).
   - Add `event_code` (unique, indexed), `category`, `venue_name`, `venue_location`, `ticket_price`, `total_seats`, `available_seats` to `Event`, plus `quantity` and `unit_price` to `Booking`.
   - Add indexes on `events(event_code, category, date_time, ticket_price)` and `bookings(user_id, event_id, status)`.
2. **Phase D — Event Management & Business Rules:**
   - CRUD endpoints for events (`POST /api/events`, `GET /api/events`, `GET /api/events/{id}`, `PUT /api/events/{id}`, `DELETE /api/events/{id}`).
   - Search & filtering (`q`, `category`, `venue`, `min_price`, `max_price`, `start_date`, `end_date`, `include_past`).
   - Admin seat management (`POST /api/events/{id}/seats/add`, `PATCH /api/events/{id}/availability`) and stats (`GET /api/admin/stats`).
3. **Phase E — Booking, Cancellation & Seat Management:**
   - Atomic SQLite `BEGIN IMMEDIATE` / conditional `UPDATE events SET available_seats = available_seats - :qty WHERE id = :id AND available_seats >= :qty` to prevent overselling under concurrency.
   - Validate quantity > 0, event is active & in the future, sufficient seats.
   - Calculate `total_amount = quantity * event.ticket_price` at booking time.
   - Cancellation: owner-only, before `event.date_time`, prevent duplicate cancellation, atomically restore `available_seats` and mark `CANCELLED`.
4. **Phase F — React + Tailwind CSS Frontend (Eventra):**
   - Vite + React + Tailwind CSS + React Router SPA in `frontend/`.
   - Pages: Login, Register, Event Discovery, Event Details & Booking, My Bookings, Booking Details, Admin Dashboard, Create/Edit Event.
   - Protected routes, expired token handling, loading/empty/error/success states.
5. **Phase G — Comprehensive Pytest Suite:**
   - `tests/conftest.py` with isolated SQLite test DB + `TestClient`.
   - Cover all 20+ required scenarios including concurrent booking.
6. **Phase H — Documentation & Verification:**
   - `README.md`, `docs/ARCHITECTURE.md`, `docs/API_DOCUMENTATION.md`, `docs/DATABASE_SCHEMA.md`, `docs/IMPLEMENTATION_NOTES.md`.
   - Run `pytest` and verify live server + frontend build.
