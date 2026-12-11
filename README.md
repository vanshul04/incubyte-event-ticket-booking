# Eventra – Event Ticket Booking System

A modern, concurrency-safe full-stack Event Ticket Booking System built with **FastAPI**, **SQLite + SQLAlchemy**, **React + Tailwind CSS**, and **Pytest**.

> **Developer:** Vanshul Lalwani

---

## Features
- **Authentication & RBAC:** Per-user salted PBKDF2-SHA256 password hashing, JWT access tokens, and role-based access (`ADMIN`, `ORGANIZER`, `CUSTOMER`). Public registration is restricted to `CUSTOMER`.
- **Event Management:** Unique `event_code`, categories, venue details, pricing, seat capacity, search (`q`, `category`, `venue`), and range filtering (`min_price`, `max_price`, `start_date`, `end_date`).
- **Concurrency-Safe Booking:** SQLite `BEGIN IMMEDIATE` + atomic conditional seat decrement (`available_seats >= quantity`) prevents overselling under concurrent requests.
- **Cancellation & Seat Restoration:** Owner-only cancellation before event start, duplicate-cancellation guard, and atomic seat restoration.
- **Admin Dashboard:** Event creation/editing/deletion, `+10` seat addition, availability toggling, and revenue/booking statistics.

## Tech Stack
- **Backend:** Python, FastAPI, SQLAlchemy 2.0, PyJWT, Uvicorn
- **Database:** SQLite (WAL mode, foreign keys enabled, busy timeout)
- **Frontend:** React 18, Vite, Tailwind CSS, React Router, Lucide Icons
- **Testing:** Pytest + FastAPI `TestClient`

## Local Development

### 1. Backend
```bash
pip install -r requirements.txt
python run.py
```
API runs at `http://127.0.0.1:8000` (Swagger UI at `/docs`).

### 2. Frontend
```bash
cd frontend
npm install
npm run build   # Builds dist/ served automatically by FastAPI at http://127.0.0.1:8000
npm run dev     # Optional dev server at http://localhost:5173 (proxies /api to 127.0.0.1:8000)
```

### 3. Running Tests
```bash
python -m pytest -v tests/test_eventra.py
```
Covers 25 automated API, RBAC, filtering, timezone, cancellation, and concurrency scenarios.

## Environment Variables
- `DATABASE_URL` (default: `sqlite:///./tickets.db`)
- `JWT_SECRET_KEY` (default: dev secret — override in production)
- `ACCESS_TOKEN_EXPIRE_MINUTES` (default: `1440`)
- `CORS_ORIGINS` (comma-separated allowed origins)

## Development Contributions and AI Usage
- **Developer:** Vanshul Lalwani — architecture design, requirements, review, and verification.
- **AI Assistance:** Used for scaffolding the React + Tailwind frontend, refactoring backend services/schemas, and generating the Pytest test suite, with all code and test results verified locally.
