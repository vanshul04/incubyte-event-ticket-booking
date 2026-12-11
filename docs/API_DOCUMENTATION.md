# Eventra API Documentation

Interactive OpenAPI documentation is available at `/docs` when the backend is running.

- `POST /api/auth/register` — Register a `CUSTOMER` account.
- `POST /api/auth/login` — Authenticate and receive a JWT access token.
- `GET /api/auth/me` — Get current authenticated user.
- `GET /api/events` — List/search/filter upcoming events (`q`, `category`, `venue`, `min_price`, `max_price`, `start_date`, `end_date`, `include_past`).
- `GET /api/events/{id}` — Get event details.
- `POST /api/events` — Create event (`ADMIN` / `ORGANIZER`).
- `PUT /api/events/{id}` — Update event (`ADMIN` / `ORGANIZER`).
- `DELETE /api/events/{id}` — Delete event (`ADMIN` / `ORGANIZER`).
- `POST /api/events/{id}/seats/add` — Add seats (`ADMIN` / `ORGANIZER`).
- `PATCH /api/events/{id}/availability` — Update event status (`ACTIVE` / `CANCELLED`).
- `POST /api/bookings` — Book tickets (`event_id`, `quantity`).
- `GET /api/bookings/me` — List current user's bookings.
- `GET /api/bookings/{id}` — Get booking details (owner or `ADMIN`).
- `POST /api/bookings/{id}/cancel` — Cancel booking and restore seats.
- `GET /api/admin/stats` — Admin dashboard statistics (`ADMIN`).
- `GET /api/admin/bookings` — All bookings (`ADMIN`).
