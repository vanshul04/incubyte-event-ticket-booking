from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from backend.app import auth, models, schemas, services
from backend.app.config import settings
from backend.app.database import Base, SessionLocal, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("EVENTRA_TESTING") == "1":
        yield
        return

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.User).count() == 0:
            admin = services.create_user(
                db,
                schemas.UserCreate(email="admin@eventra.com", password="adminpassword", name="Eventra Admin"),
                role_override="ADMIN",
            )
            org = services.create_user(
                db,
                schemas.UserCreate(email="org@eventra.com", password="orgpassword", name="Eventra Organizer"),
                role_override="ORGANIZER",
            )
            services.create_user(
                db,
                schemas.UserCreate(email="customer@eventra.com", password="customerpassword", name="Eventra Customer"),
                role_override="CUSTOMER",
            )

            now = datetime.now(timezone.utc).replace(tzinfo=None)
            sample_events = [
                schemas.EventCreate(
                    event_code="EVT-TECH-2026",
                    title="Global AI & Cloud Summit 2026",
                    description="Keynotes, hands-on workshops, and networking with AI & cloud engineering leaders.",
                    category="Technology",
                    event_type="CONFERENCE",
                    venue_name="Grand Convention Center",
                    venue_location="Bengaluru, India",
                    date_time=now + timedelta(days=14),
                    ticket_price=1499.0,
                    total_seats=120,
                ),
                schemas.EventCreate(
                    event_code="EVT-MUSIC-101",
                    title="Midnight Symphony Live",
                    description="An unforgettable orchestral and electronic fusion concert under the stars.",
                    category="Music",
                    event_type="CONCERT",
                    venue_name="Skyline Amphitheatre",
                    venue_location="Mumbai, India",
                    date_time=now + timedelta(days=21),
                    ticket_price=899.0,
                    total_seats=200,
                ),
                schemas.EventCreate(
                    event_code="EVT-DESIGN-05",
                    title="Product Design & UX Conclave",
                    description="Deep dives into design systems, accessibility, and modern product craft.",
                    category="Design",
                    event_type="WORKSHOP",
                    venue_name="Innovation Hub Auditorium",
                    venue_location="Hyderabad, India",
                    date_time=now + timedelta(days=30),
                    ticket_price=599.0,
                    total_seats=80,
                ),
            ]
            for ev in sample_events:
                services.create_event(db, ev, organizer_id=admin.id)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Eventra – Event Ticket Booking System API",
    description="Reliable, concurrency-safe event discovery, ticket booking, and admin management API.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "Eventra API"}


# --- Authentication Routes ---

@app.post("/api/auth/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    if services.get_user_by_email(db, user_in.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email is already registered.",
        )
    return services.create_user(db, user_in, role_override="CUSTOMER")


@app.post("/api/auth/login", response_model=schemas.Token)
def login(login_in: schemas.UserLogin, db: Session = Depends(get_db)):
    user = services.get_user_by_email(db, login_in.email)
    if not user or not auth.verify_password(login_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    access_token = auth.create_access_token(
        data={"sub": user.email, "role": user.role},
        expires_delta=timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return schemas.Token(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        name=user.name,
        email=user.email,
        user_id=user.id,
    )


@app.get("/api/auth/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


# --- Event Routes ---

@app.get("/api/events", response_model=List[schemas.EventResponse])
def list_events(
    q: Optional[str] = Query(default=None, description="Search by title, venue, category, or event code"),
    category: Optional[str] = Query(default=None),
    venue: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    include_past: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    return services.list_events(
        db=db,
        q=q,
        category=category,
        venue=venue,
        min_price=min_price,
        max_price=max_price,
        start_date=start_date,
        end_date=end_date,
        include_past=include_past,
    )


@app.get("/api/events/{event_id}", response_model=schemas.EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    return services.get_event_or_404(db, event_id)


@app.post("/api/events", response_model=schemas.EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_in: schemas.EventCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN", "ORGANIZER"])),
):
    return services.create_event(db, event_in, organizer_id=current_user.id)


@app.put("/api/events/{event_id}", response_model=schemas.EventResponse)
def update_event(
    event_id: int,
    event_in: schemas.EventUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN", "ORGANIZER"])),
):
    return services.update_event(db, event_id, event_in)


@app.delete("/api/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN", "ORGANIZER"])),
):
    services.delete_event(db, event_id)
    return None


@app.post("/api/events/{event_id}/seats/add", response_model=schemas.EventResponse)
def add_seats(
    event_id: int,
    payload: schemas.EventAddSeats,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN", "ORGANIZER"])),
):
    return services.add_seats_to_event(db, event_id, payload.additional_seats)


@app.patch("/api/events/{event_id}/availability", response_model=schemas.EventResponse)
def update_availability(
    event_id: int,
    payload: schemas.EventAvailabilityUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN", "ORGANIZER"])),
):
    return services.update_event_availability(db, event_id, payload.status)


# --- Booking & Cancellation Routes ---

@app.post("/api/bookings", response_model=schemas.BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_in: schemas.BookingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.create_booking(db, current_user.id, booking_in)


@app.get("/api/bookings/me", response_model=List[schemas.BookingResponse])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.get_user_bookings(db, current_user.id)


@app.get("/api/bookings/{booking_id}", response_model=schemas.BookingResponse)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.get_booking_detail(db, booking_id, current_user)


@app.post("/api/bookings/{booking_id}/cancel", response_model=schemas.BookingResponse)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return services.cancel_booking(db, booking_id, current_user)


# --- Admin Routes ---

@app.get("/api/admin/stats", response_model=schemas.AdminStatsResponse)
def admin_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN"])),
):
    return services.get_admin_stats(db)


@app.get("/api/admin/bookings", response_model=List[schemas.BookingResponse])
def admin_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role(["ADMIN"])),
):
    return services.get_all_bookings(db)


# --- Frontend SPA Static Serving (Production / Docker) ---

_FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if (_FRONTEND_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=str(_FRONTEND_DIST / "assets")), name="frontend-assets")


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API endpoint not found.")
    index_file = _FRONTEND_DIST / "index.html"
    if index_file.is_file():
        return FileResponse(str(index_file))
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Frontend build not found.")
