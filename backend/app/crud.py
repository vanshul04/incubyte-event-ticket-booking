import datetime
import json
import random
import string
from sqlalchemy import text, and_, or_, func
from sqlalchemy.orm import Session
from backend.app.models import User, Venue, Event, ShowSeat, Booking, Waitlist
from backend.app.auth import hash_password
from backend.app.email_service import send_booking_email, send_waitlist_offer_email

OFFER_TTL_MINUTES = 2  # 2 minutes for testing/demo waitlist offers
HOLD_TTL_MINUTES = 2   # 2 minutes for testing/demo seat holds

def generate_booking_reference() -> str:
    """Generates a random booking reference code (e.g., BK-A7C8E2)."""
    chars = string.ascii_uppercase + string.digits
    code = ''.join(random.choices(chars, k=6))
    return f"BK-{code}"

# --- User CRUD ---
def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, user_in):
    # Ensure role is capitalized
    role = user_in.role.upper()
    if role not in ["ADMIN", "ORGANIZER", "CUSTOMER"]:
        role = "CUSTOMER"
        
    db_user = User(
        email=user_in.email,
        password_hash=hash_password(user_in.password),
        role=role,
        name=user_in.name
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Venue CRUD ---
def create_venue(db: Session, venue_in):
    db_venue = Venue(
        name=venue_in.name,
        location=venue_in.location,
        layout_json=venue_in.layout_json
    )
    db.add(db_venue)
    db.commit()
    db.refresh(db_venue)
    return db_venue

def get_venues(db: Session):
    return db.query(Venue).all()

def get_venue_by_id(db: Session, venue_id: int):
    return db.query(Venue).filter(Venue.id == venue_id).first()

# --- Event CRUD ---
def create_event(db: Session, event_in, organizer_id: int):
    db_event = Event(
        title=event_in.title,
        description=event_in.description,
        event_type=event_in.event_type.upper(),
        date_time=event_in.date_time,
        venue_id=event_in.venue_id,
        organizer_id=organizer_id,
        pricing_json=event_in.pricing_json,
        status="ACTIVE"
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    # Now, automatically generate ShowSeat records based on the Venue layout
    venue = db.query(Venue).filter(Venue.id == db_event.venue_id).first()
    if venue:
        layout = json.loads(venue.layout_json)
        rows = layout.get("rows", [])  # List of strings e.g., ["A", "B", "C"]
        cols = layout.get("cols", 10)  # Number of columns per row
        categories = layout.get("categories", {})  # Map: Category -> List of Rows

        # Loop through rows and columns to generate seats
        for row in rows:
            # Determine category for this row
            seat_category = "Standard"  # Default
            for cat_name, cat_rows in categories.items():
                if row in cat_rows:
                    seat_category = cat_name
                    break

            for col in range(1, cols + 1):
                seat = ShowSeat(
                    event_id=db_event.id,
                    row=row,
                    col=col,
                    category=seat_category,
                    status="AVAILABLE"
                )
                db.add(seat)
        db.commit()

    return db_event

def get_events(db: Session, event_type: str = None, active_only: bool = True):
    query = db.query(Event)
    if active_only:
        query = query.filter(Event.status == "ACTIVE")
    if event_type:
        query = query.filter(Event.event_type == event_type.upper())
    return query.all()

def get_event_by_id(db: Session, event_id: int):
    return db.query(Event).filter(Event.id == event_id).first()

def get_event_seating(db: Session, event_id: int):
    return db.query(ShowSeat).filter(ShowSeat.event_id == event_id).all()

# --- Concurrency-Protected Seat Holds ---
def hold_seats(db: Session, event_id: int, seat_ids: list[int], user_id: int) -> list[ShowSeat]:
    """Acquires a database lock, checks seat availability, and reserves seats for 10 minutes.

    Runs inside an IMMEDIATE transaction to prevent concurrent processes from double-booking.
    """
    # Force SQLite write serialization lock
    db.execute(text("BEGIN IMMEDIATE;"))
    try:
        now = datetime.datetime.utcnow()
        until = now + datetime.timedelta(minutes=HOLD_TTL_MINUTES)

        # Retrieve and lock seats
        seats = db.query(ShowSeat).filter(
            ShowSeat.id.in_(seat_ids),
            ShowSeat.event_id == event_id
        ).all()

        if len(seats) != len(seat_ids):
            db.rollback()
            raise ValueError("One or more seat IDs do not exist for this event.")

        # Ensure all seats are currently AVAILABLE
        for seat in seats:
            if seat.status != "AVAILABLE":
                db.rollback()
                raise ValueError(f"Seat {seat.row}{seat.col} is not available for hold.")

        # Set status to HELD
        for seat in seats:
            seat.status = "HELD"
            seat.held_by_user_id = user_id
            seat.held_until = until

        db.commit()
        return seats
    except Exception as e:
        db.rollback()
        raise e

# --- Concurrency-Protected Booking ---
def book_seats(db: Session, event_id: int, seat_ids: list[int], user_id: int, waitlist_id: int = None) -> Booking:
    """Confirms hold on selected seats, registers booking, generates a QR code, and triggers email."""
    db.execute(text("BEGIN IMMEDIATE;"))
    try:
        now = datetime.datetime.utcnow()

        # Retrieve event
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            raise ValueError("Event not found.")

        # Check waitlist status if waitlist_id is supplied
        waitlist_entry = None
        if waitlist_id:
            waitlist_entry = db.query(Waitlist).filter(
                Waitlist.id == waitlist_id,
                Waitlist.user_id == user_id,
                Waitlist.status == "OFFERED"
            ).first()
            if not waitlist_entry:
                raise ValueError("Waitlist offer not found, expired, or unauthorized.")
            if waitlist_entry.offered_until < now:
                # Mark expired
                waitlist_entry.status = "EXPIRED"
                db.commit()
                raise ValueError("This waitlist booking offer has expired.")

        # Retrieve and verify seats
        seats = db.query(ShowSeat).filter(
            ShowSeat.id.in_(seat_ids),
            ShowSeat.event_id == event_id
        ).all()

        if len(seats) != len(seat_ids):
            raise ValueError("Incorrect seat list.")

        # Verify that all seats are HELD by this user and not expired
        for seat in seats:
            if seat.status != "HELD" or seat.held_by_user_id != user_id:
                raise ValueError(f"Seat {seat.row}{seat.col} is not held by you.")
            if seat.held_until and seat.held_until < now:
                raise ValueError(f"Hold on seat {seat.row}{seat.col} has expired.")

        # Calculate pricing
        pricing = json.loads(event.pricing_json)
        total_amount = 0.0
        for seat in seats:
            total_amount += pricing.get(seat.category, 0.0)

        # Create Booking
        booking_ref = generate_booking_reference()
        db_booking = Booking(
            reference=booking_ref,
            user_id=user_id,
            event_id=event_id,
            total_amount=total_amount,
            status="CONFIRMED"
        )
        db.add(db_booking)
        db.flush()  # Generates ID for db_booking

        # Update seats status to BOOKED and tie to booking
        seats_str_list = []
        for seat in seats:
            seat.status = "BOOKED"
            seat.booking_id = db_booking.id
            seat.held_by_user_id = None
            seat.held_until = None
            seats_str_list.append(f"{seat.row}{seat.col} ({seat.category})")

        # Resolve waitlist
        if waitlist_entry:
            waitlist_entry.status = "COMPLETED"

        db.commit()

        # Trigger QR Code generation and receipt email
        user = db.query(User).filter(User.id == user_id).first()
        seats_str = ", ".join(seats_str_list)
        date_str = event.date_time.strftime("%B %d, %Y at %I:%M %p")
        send_booking_email(
            db=db,
            recipient_email=user.email,
            recipient_name=user.name,
            event_title=event.title,
            date_time_str=date_str,
            booking_ref=booking_ref,
            seats_str=seats_str,
            total_amount=total_amount
        )

        return db_booking
    except Exception as e:
        db.rollback()
        raise e

# --- Waitlist Enrollment ---
def enroll_waitlist(db: Session, event_id: int, user_id: int, category: str) -> Waitlist:
    """Registers user on the queue when a seat category is fully booked/held."""
    # Ensure there are indeed NO available seats in this category
    avail_seats = db.query(ShowSeat).filter(
        ShowSeat.event_id == event_id,
        ShowSeat.category == category,
        ShowSeat.status == "AVAILABLE"
    ).count()

    if avail_seats > 0:
        raise ValueError("Cannot join waitlist. Seats are still available in this category.")

    # Calculate queue position
    max_pos = db.query(func.max(Waitlist.queue_position)).filter(
        Waitlist.event_id == event_id,
        Waitlist.category == category
    ).scalar() or 0

    new_pos = max_pos + 1

    db_waitlist = Waitlist(
        event_id=event_id,
        user_id=user_id,
        category=category,
        queue_position=new_pos,
        status="PENDING"
    )
    db.add(db_waitlist)
    db.commit()
    db.refresh(db_waitlist)
    return db_waitlist

# --- Booking Cancellation & Automatic Promotion ---
def cancel_booking(db: Session, booking_id: int, user_id: int) -> bool:
    """Cancels a customer booking and automatically routes freed seats to waitlisted queues."""
    db.execute(text("BEGIN IMMEDIATE;"))
    try:
        now = datetime.datetime.utcnow()
        # Retrieve booking
        booking = db.query(Booking).filter(
            Booking.id == booking_id,
            Booking.user_id == user_id,
            Booking.status == "CONFIRMED"
        ).first()

        if not booking:
            raise ValueError("Booking not found or already cancelled.")

        booking.status = "CANCELLED"
        seats = db.query(ShowSeat).filter(ShowSeat.booking_id == booking.id).all()

        for seat in seats:
            # Check if there is a PENDING waitlist user for this event and category
            next_waitlist = db.query(Waitlist).filter(
                Waitlist.event_id == booking.event_id,
                Waitlist.category == seat.category,
                Waitlist.status == "PENDING"
            ).order_by(Waitlist.queue_position.asc()).first()

            if next_waitlist:
                # Offer seat to waitlist user
                offer_expires = now + datetime.timedelta(minutes=OFFER_TTL_MINUTES)
                
                seat.status = "HELD"
                seat.held_by_user_id = next_waitlist.user_id
                seat.held_until = offer_expires
                seat.booking_id = None

                next_waitlist.status = "OFFERED"
                next_waitlist.offered_until = offer_expires
                next_waitlist.offered_seat_id = seat.id

                # Email waitlist user
                event = db.query(Event).filter(Event.id == booking.event_id).first()
                user = db.query(User).filter(User.id == next_waitlist.user_id).first()
                date_str = event.date_time.strftime("%B %d, %Y at %I:%M %p")
                expires_str = offer_expires.strftime("%I:%M:%S %p UTC")
                
                send_waitlist_offer_email(
                    db=db,
                    recipient_email=user.email,
                    recipient_name=user.name,
                    event_title=event.title,
                    date_time_str=date_str,
                    category=seat.category,
                    seat_name=f"{seat.row}{seat.col}",
                    waitlist_id=next_waitlist.id,
                    expires_at_str=expires_str
                )
            else:
                # Revert seat to AVAILABLE
                seat.status = "AVAILABLE"
                seat.booking_id = None
                seat.held_by_user_id = None
                seat.held_until = None

        db.commit()
        return True
    except Exception as e:
        db.rollback()
        raise e
