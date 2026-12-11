import io
import base64
import qrcode
from sqlalchemy.orm import Session
from backend.app.models import EmailLog

def send_booking_email(
    db: Session,
    recipient_email: str,
    recipient_name: str,
    event_title: str,
    date_time_str: str,
    booking_ref: str,
    seats_str: str,
    total_amount: float
):
    """Generates a QR code image representing the booking reference, compiles the confirmation

    email in HTML, and writes to the DB logs for in-app mail checking.

    """
    # 1. Generate QR Code image
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(booking_ref)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 2. Convert to PNG base64 Data URL
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_bytes = buf.getvalue()
    qr_base64 = base64.b64encode(qr_bytes).decode('utf-8')
    
    # 3. Create elegant HTML email
    body_html = f"""
    <div style="font-family: 'Outfit', 'Inter', sans-serif; background-color: #0b0d19; color: #e2e8f0; padding: 30px; border-radius: 12px; max-width: 600px; margin: 0 auto; border: 1px solid #1f2937; box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);">
        <h1 style="color: #818cf8; text-align: center; margin-bottom: 20px; font-weight: 700;">Ticket Confirmed!</h1>
        <p>Dear <strong>{recipient_name}</strong>,</p>
        <p>Your booking for <strong>{event_title}</strong> is confirmed. Below are your booking details:</p>
        
        <div style="background-color: #111827; padding: 20px; border-radius: 8px; border-left: 4px solid #6366f1; margin: 20px 0;">
            <p style="margin: 5px 0;"><strong>Booking Reference:</strong> <span style="font-family: monospace; color: #a5b4fc; font-size: 1.1em; font-weight: bold;">{booking_ref}</span></p>
            <p style="margin: 5px 0;"><strong>Date & Time:</strong> {date_time_str}</p>
            <p style="margin: 5px 0;"><strong>Selected Seats:</strong> {seats_str}</p>
            <p style="margin: 5px 0;"><strong>Total Price Paid:</strong> ${total_amount:.2f}</p>
        </div>
        
        <p style="text-align: center; margin-top: 30px; font-size: 0.95em;">Scan this QR code at the venue entrance:</p>
        <div style="text-align: center; margin: 20px 0;">
            <img src="data:image/png;base64,{qr_base64}" alt="QR Ticket" style="border: 4px solid #1f2937; border-radius: 8px; max-width: 200px; background-color: white; padding: 5px;" />
        </div>
        
        <p style="font-size: 0.85em; color: #9ca3af; text-align: center; margin-top: 40px; border-top: 1px solid #1f2937; padding-top: 15px;">
            Thank you for booking with us!<br/>
            <strong>The Antigravity Ticket Team</strong>
        </p>
    </div>
    """
    
    email_log = EmailLog(
        recipient=recipient_email,
        subject=f"Your Tickets for {event_title} [Ref: {booking_ref}]",
        body_html=body_html,
        qr_code_base64=qr_base64
    )
    db.add(email_log)
    db.commit()


def send_waitlist_offer_email(
    db: Session,
    recipient_email: str,
    recipient_name: str,
    event_title: str,
    date_time_str: str,
    category: str,
    seat_name: str,
    waitlist_id: int,
    expires_at_str: str
):
    """Sends a time-limited ticket booking link to a waitlisted customer who got promoted."""
    body_html = f"""
    <div style="font-family: 'Outfit', 'Inter', sans-serif; background-color: #0b0d19; color: #e2e8f0; padding: 30px; border-radius: 12px; max-width: 600px; margin: 0 auto; border: 1px solid #1f2937; box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);">
        <h1 style="color: #fbbf24; text-align: center; margin-bottom: 20px; font-weight: 700;">Waitlist Seat Available!</h1>
        <p>Dear <strong>{recipient_name}</strong>,</p>
        <p>Great news! A seat in your waitlisted category (<strong>{category}</strong>) is now available for <strong>{event_title}</strong>.</p>
        
        <div style="background-color: #111827; padding: 20px; border-radius: 8px; border-left: 4px solid #f59e0b; margin: 20px 0;">
            <p style="margin: 5px 0;"><strong>Event:</strong> {event_title}</p>
            <p style="margin: 5px 0;"><strong>Date & Time:</strong> {date_time_str}</p>
            <p style="margin: 5px 0;"><strong>Seat Category:</strong> {category}</p>
            <p style="margin: 5px 0;"><strong>Seat Assignment:</strong> {seat_name}</p>
            <p style="margin: 5px 0; color: #f87171; font-weight: bold;"><strong>Claim Deadline:</strong> {expires_at_str} (Hurry, offer expires!)</p>
        </div>
        
        <p style="text-align: center; margin-top: 30px;">Click the button below to purchase your seat directly:</p>
        <div style="text-align: center; margin: 25px 0;">
            <button onclick="window.location.hash='#claim-waitlist-offer?waitlist_id={waitlist_id}'" style="background-color: #fbbf24; color: #0b0d19; padding: 12px 24px; text-decoration: none; font-weight: bold; border-radius: 6px; border: none; cursor: pointer; font-size: 1.05em; box-shadow: 0 0 10px rgba(251, 191, 36, 0.3);">
                Claim and Book Seat
            </button>
        </div>
        
        <p style="font-size: 0.85em; color: #9ca3af; text-align: center; margin-top: 40px; border-top: 1px solid #1f2937; padding-top: 15px;">
            If you do not complete the booking before the deadline, this offer will expire, and the seat will automatically be offered to the next person in line.<br/>
            <strong>The Antigravity Ticket Team</strong>
        </p>
    </div>
    """
    
    email_log = EmailLog(
        recipient=recipient_email,
        subject=f"ACTION REQUIRED: Waitlist Seat Available for {event_title}!",
        body_html=body_html,
        qr_code_base64=None
    )
    db.add(email_log)
    db.commit()
