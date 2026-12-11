# Eventra Architecture

- **Presentation Layer (`frontend/`):** React 18 + Tailwind CSS SPA communicating with `/api/*` via `fetch` and JWT Bearer tokens.
- **API Layer (`backend/app/main.py`):** Thin FastAPI route handlers delegating validation to Pydantic v2 (`schemas.py`) and business logic to `services.py`.
- **Service Layer (`backend/app/services.py`):** Encapsulates user creation, event search/filtering, atomic booking, cancellation, and admin statistics.
- **Data Layer (`backend/app/database.py`, `backend/app/models.py`):** SQLAlchemy ORM models backed by SQLite in WAL mode.
