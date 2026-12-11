from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Authentication Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    name: str = Field(..., min_length=1, max_length=120)
    role: Optional[str] = Field(default="CUSTOMER", description="Public registration is restricted to CUSTOMER")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    name: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    name: str
    email: str
    user_id: int


# --- Venue Schemas ---
class VenueCreate(BaseModel):
    name: str = Field(..., min_length=1)
    location: str = Field(..., min_length=1)
    layout_json: str


class VenueResponse(BaseModel):
    id: int
    name: str
    location: str
    layout_json: str

    model_config = ConfigDict(from_attributes=True)


# --- Event Schemas ---
class EventCreate(BaseModel):
    event_code: str = Field(..., min_length=2, max_length=50)
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: str = Field(..., min_length=1, max_length=80)
    event_type: str = Field(default="CONCERT")
    venue_name: str = Field(..., min_length=1, max_length=200)
    venue_location: Optional[str] = None
    date_time: datetime
    ticket_price: float = Field(..., ge=0)
    total_seats: int = Field(..., gt=0)
    venue_id: Optional[int] = None
    pricing_json: Optional[str] = None


class EventUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = Field(default=None, min_length=1, max_length=80)
    event_type: Optional[str] = None
    venue_name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    venue_location: Optional[str] = None
    date_time: Optional[datetime] = None
    ticket_price: Optional[float] = Field(default=None, ge=0)
    status: Optional[str] = Field(default=None, pattern="^(ACTIVE|CANCELLED)$")


class EventAddSeats(BaseModel):
    additional_seats: int = Field(..., gt=0, description="Number of seats to add")


class EventAvailabilityUpdate(BaseModel):
    status: str = Field(..., pattern="^(ACTIVE|CANCELLED)$")


class EventResponse(BaseModel):
    id: int
    event_code: str
    title: str
    description: Optional[str] = None
    category: str
    event_type: str
    venue_name: str
    venue_location: Optional[str] = None
    date_time: datetime
    ticket_price: float
    total_seats: int
    available_seats: int
    venue_id: Optional[int] = None
    organizer_id: int
    pricing_json: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- ShowSeat Schemas ---
class ShowSeatResponse(BaseModel):
    id: int
    event_id: int
    row: str
    col: int
    category: str
    status: str
    held_by_user_id: Optional[int] = None
    held_until: Optional[datetime] = None
    booking_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class SeatHoldRequest(BaseModel):
    seat_ids: List[int]


# --- Booking Schemas ---
class BookingCreate(BaseModel):
    event_id: int
    quantity: int = Field(..., gt=0, description="Number of tickets to book")


class ShowSeatBrief(BaseModel):
    id: int
    row: str
    col: int
    category: str

    model_config = ConfigDict(from_attributes=True)


class BookingResponse(BaseModel):
    id: int
    reference: str
    user_id: int
    event_id: int
    quantity: int
    unit_price: float
    total_amount: float
    status: str
    created_at: datetime
    cancelled_at: Optional[datetime] = None
    event_title: Optional[str] = None
    event_code: Optional[str] = None
    event_date_time: Optional[datetime] = None
    venue_name: Optional[str] = None
    user_email: Optional[str] = None
    user_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# --- Admin Stats ---
class EventStatItem(BaseModel):
    event_id: int
    event_code: str
    title: str
    total_seats: int
    available_seats: int
    booked_seats: int
    revenue: float
    status: str


class AdminStatsResponse(BaseModel):
    total_events: int
    active_events: int
    total_bookings: int
    confirmed_bookings: int
    cancelled_bookings: int
    total_revenue: float
    events: List[EventStatItem]
