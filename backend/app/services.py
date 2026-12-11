import datetime
import uuid
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy import and_, or_, text
from sqlalchemy.orm import Session

from backend.app import auth, models, schemas


def _utcnow() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def _naive(dt: datetime.datetime) -> datetime.datetime:
    if dt.tzinfo is not None:
        return dt.astimezone(datetime.timezone.utc).replace(tzinfo=None)
    return dt


# --- User Services ---

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email.lower().strip()).first()


def create_user(db: Session, user_in: schemas.UserCreate, role_override: Optional[str] = None) -> models.User:
    role = role_override if role_override else "CUSTOMER"
    db_user = models.User(
        email=user_in.email.lower().strip(),
        password_hash=auth.hash_password(user_in.password),
        role=role,
        name=user_in.name.strip(),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# --- Event Services ---

def create_event(db: Session, event_in: schemas.EventCreate, organizer_id: int) -> models.Event:
    existing = db.query(models.Event).filter(models.Event.event_code == event_in.event_code.strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event code '{event_in.event_code}' already exists.",
        )

    event = models.Event(
        event_code=event_in.event_code.strip(),
        title=event_in.title.strip(),
        description=event_in.description,
        category=event_in.category.strip(),
        event_type=event_in.event_type.strip(),
        venue_name=event_in.venue_name.strip(),
        venue_location=event_in.venue_location,
        date_time=_naive(event_in.date_time),
        ticket_price=event_in.ticket_price,
        total_seats=event_in.total_seats,
        available_seats=event_in.total_seats,
        venue_id=event_in.venue_id,
        organizer_id=organizer_id,
        pricing_json=event_in.pricing_json,
        status="ACTIVE",
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_events(
    db: Session,
    q: Optional[str] = None,
    category: Optional[str] = None,
    venue: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    start_date: Optional[datetime.datetime] = None,
    end_date: Optional[datetime.datetime] = None,
    include_past: bool = False,
) -> List[models.Event]:
    query = db.query(models.Event)

    if not include_past:
        query = query.filter(models.Event.date_time >= _utcnow(), models.Event.status == "ACTIVE")

    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(
                models.Event.title.ilike(pattern),
                models.Event.venue_name.ilike(pattern),
                models.Event.category.ilike(pattern),
                models.Event.event_code.ilike(pattern),
            )
        )
    if category:
        query = query.filter(models.Event.category.ilike(f"%{category.strip()}%"))
    if venue:
        query = query.filter(models.Event.venue_name.ilike(f"%{venue.strip()}%"))
    if min_price is not None:
        query = query.filter(models.Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(models.Event.ticket_price <= max_price)
    if start_date is not None:
        query = query.filter(models.Event.date_time >= _naive(start_date))
    if end_date is not None:
        query = query.filter(models.Event.date_time <= _naive(end_date))

    return query.order_by(models.Event.date_time.asc()).all()


def get_event_or_404(db: Session, event_id: int) -> models.Event:
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")
    return event


def update_event(db: Session, event_id: int, event_in: schemas.EventUpdate) -> models.Event:
    event = get_event_or_404(db, event_id)
    update_data = event_in.model_dump(exclude_unset=True)
    if "date_time" in update_data and update_data["date_time"] is not None:
        update_data["date_time"] = _naive(update_data["date_time"])
    for field, value in update_data.items():
        setattr(event, field, value)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event_or_404(db, event_id)
    db.delete(event)
    db.commit()


def add_seats_to_event(db: Session, event_id: int, additional_seats: int) -> models.Event:
    if additional_seats <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Additional seats must be greater than zero.",
        )
    if db.bind and db.bind.dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")
    event.total_seats += additional_seats
    event.available_seats += additional_seats
    db.commit()
    db.refresh(event)
    return event


def update_event_availability(db: Session, event_id: int, new_status: str) -> models.Event:
    event = get_event_or_404(db, event_id)
    event.status = new_status
    db.commit()
    db.refresh(event)
    return event


# --- Booking & Cancellation Services ---

def _serialize_booking(booking: models.Booking) -> schemas.BookingResponse:
    return schemas.BookingResponse(
        id=booking.id,
        reference=booking.reference,
        user_id=booking.user_id,
        event_id=booking.event_id,
        quantity=booking.quantity,
        unit_price=booking.unit_price,
        total_amount=booking.total_amount,
        status=booking.status,
        created_at=booking.created_at,
        cancelled_at=booking.cancelled_at,
        event_title=booking.event.title if booking.event else None,
        event_code=booking.event.event_code if booking.event else None,
        event_date_time=booking.event.date_time if booking.event else None,
        venue_name=booking.event.venue_name if booking.event else None,
        user_email=booking.user.email if booking.user else None,
        user_name=booking.user.name if booking.user else None,
    )


def create_booking(db: Session, user_id: int, booking_in: schemas.BookingCreate) -> schemas.BookingResponse:
    if booking_in.quantity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be greater than zero.")

    # Use SQLite BEGIN IMMEDIATE / atomic conditional UPDATE to prevent overselling
    if db.bind and db.bind.dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    event = db.query(models.Event).filter(models.Event.id == booking_in.event_id).first()
    if not event:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")

    if event.status != "ACTIVE":
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Event is not active for booking.")

    if _naive(event.date_time) <= _utcnow():
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot book tickets for a past event.")

    # Atomic conditional seat decrement
    updated = (
        db.query(models.Event)
        .filter(
            and_(
                models.Event.id == event.id,
                models.Event.available_seats >= booking_in.quantity,
            )
        )
        .update({models.Event.available_seats: models.Event.available_seats - booking_in.quantity})
    )
    if updated == 0:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient seats available. Requested {booking_in.quantity}, available {event.available_seats}.",
        )

    unit_price = float(event.ticket_price)
    total_amount = round(unit_price * booking_in.quantity, 2)
    booking = models.Booking(
        reference=f"EVT-{uuid.uuid4().hex[:8].upper()}",
        user_id=user_id,
        event_id=event.id,
        quantity=booking_in.quantity,
        unit_price=unit_price,
        total_amount=total_amount,
        status="CONFIRMED",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return _serialize_booking(booking)


def cancel_booking(db: Session, booking_id: int, current_user: models.User) -> schemas.BookingResponse:
    if db.bind and db.bind.dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")

    if booking.user_id != current_user.id and current_user.role != "ADMIN":
        db.rollback()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only cancel your own bookings.")

    if booking.status == "CANCELLED":
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Booking is already cancelled.")

    event = db.query(models.Event).filter(models.Event.id == booking.event_id).first()
    if event and _naive(event.date_time) <= _utcnow():
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel booking after the event has started.",
        )

    # Atomically mark cancelled and restore seats in one transaction
    booking.status = "CANCELLED"
    booking.cancelled_at = _utcnow()
    if event:
        event.available_seats = min(event.total_seats, event.available_seats + booking.quantity)

    db.commit()
    db.refresh(booking)
    return _serialize_booking(booking)


def get_user_bookings(db: Session, user_id: int) -> List[schemas.BookingResponse]:
    bookings = (
        db.query(models.Booking)
        .filter(models.Booking.user_id == user_id)
        .order_by(models.Booking.created_at.desc())
        .all()
    )
    return [_serialize_booking(b) for b in bookings]


def get_booking_detail(db: Session, booking_id: int, current_user: models.User) -> schemas.BookingResponse:
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")
    if booking.user_id != current_user.id and current_user.role != "ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return _serialize_booking(booking)


def get_all_bookings(db: Session) -> List[schemas.BookingResponse]:
    bookings = db.query(models.Booking).order_by(models.Booking.created_at.desc()).all()
    return [_serialize_booking(b) for b in bookings]


def get_admin_stats(db: Session) -> schemas.AdminStatsResponse:
    events = db.query(models.Event).all()
    bookings = db.query(models.Booking).all()

    confirmed = [b for b in bookings if b.status == "CONFIRMED"]
    cancelled = [b for b in bookings if b.status == "CANCELLED"]
    total_revenue = round(sum(b.total_amount for b in confirmed), 2)

    event_items = []
    for ev in events:
        ev_confirmed = [b for b in confirmed if b.event_id == ev.id]
        ev_revenue = round(sum(b.total_amount for b in ev_confirmed), 2)
        event_items.append(
            schemas.EventStatItem(
                event_id=ev.id,
                event_code=ev.event_code,
                title=ev.title,
                total_seats=ev.total_seats,
                available_seats=ev.available_seats,
                booked_seats=max(0, ev.total_seats - ev.available_seats),
                revenue=ev_revenue,
                status=ev.status,
            )
        )

    return schemas.AdminStatsResponse(
        total_events=len(events),
        active_events=sum(1 for e in events if e.status == "ACTIVE"),
        total_bookings=len(bookings),
        confirmed_bookings=len(confirmed),
        cancelled_bookings=len(cancelled),
        total_revenue=total_revenue,
        events=event_items,
    )
