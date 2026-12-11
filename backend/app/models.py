import datetime


def _utcnow_naive() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.orm import relationship
from backend.app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="CUSTOMER")  # "ADMIN", "ORGANIZER", "CUSTOMER"
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=_utcnow_naive)

    bookings = relationship("Booking", back_populates="user")
    waitlists = relationship("Waitlist", back_populates="user")


class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    location = Column(String, nullable=False)
    layout_json = Column(String, nullable=False)

    events = relationship("Event", back_populates="venue")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    category = Column(String, nullable=False, default="General", index=True)
    event_type = Column(String, nullable=False, default="CONCERT")
    venue_name = Column(String, nullable=False, index=True)
    venue_location = Column(String, nullable=True)
    date_time = Column(DateTime, nullable=False, index=True)
    ticket_price = Column(Float, nullable=False, default=0.0, index=True)
    total_seats = Column(Integer, nullable=False, default=0)
    available_seats = Column(Integer, nullable=False, default=0)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pricing_json = Column(String, nullable=True)
    status = Column(String, default="ACTIVE", index=True)  # "ACTIVE", "CANCELLED"
    created_at = Column(DateTime, default=_utcnow_naive)

    __table_args__ = (
        CheckConstraint("ticket_price >= 0", name="ck_event_price_non_negative"),
        CheckConstraint("total_seats >= 0", name="ck_event_total_seats_non_negative"),
        CheckConstraint("available_seats >= 0", name="ck_event_available_seats_non_negative"),
    )

    venue = relationship("Venue", back_populates="events")
    seats = relationship("ShowSeat", back_populates="event", cascade="all, delete-orphan")
    waitlists = relationship("Waitlist", back_populates="event", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="event", cascade="all, delete-orphan")


class ShowSeat(Base):
    __tablename__ = "show_seats"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, index=True)
    row = Column(String, nullable=False)
    col = Column(Integer, nullable=False)
    category = Column(String, nullable=False)
    status = Column(String, default="AVAILABLE")
    held_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    held_until = Column(DateTime, nullable=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=True)

    event = relationship("Event", back_populates="seats")
    booking = relationship("Booking", back_populates="seats")
    held_by = relationship("User")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    reference = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False, default=0.0)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default="CONFIRMED", index=True)  # "CONFIRMED", "CANCELLED"
    created_at = Column(DateTime, default=_utcnow_naive)
    cancelled_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_booking_quantity_positive"),
        CheckConstraint("total_amount >= 0", name="ck_booking_total_non_negative"),
        Index("ix_bookings_user_status", "user_id", "status"),
        Index("ix_bookings_event_status", "event_id", "status"),
    )

    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")
    seats = relationship("ShowSeat", back_populates="booking")


class Waitlist(Base):
    __tablename__ = "waitlists"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category = Column(String, nullable=False)
    queue_position = Column(Integer, nullable=False)
    status = Column(String, default="PENDING")
    offered_until = Column(DateTime, nullable=True)
    offered_seat_id = Column(Integer, ForeignKey("show_seats.id"), nullable=True)
    created_at = Column(DateTime, default=_utcnow_naive)

    user = relationship("User", back_populates="waitlists")
    event = relationship("Event", back_populates="waitlists")
    offered_seat = relationship("ShowSeat")


class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, index=True)
    recipient = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body_html = Column(String, nullable=False)
    qr_code_base64 = Column(String, nullable=True)
    created_at = Column(DateTime, default=_utcnow_naive)
