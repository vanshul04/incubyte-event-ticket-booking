import asyncio
import datetime
from sqlalchemy import text
from backend.app.database import SessionLocal
from backend.app.models import ShowSeat, Waitlist, Event, User
from backend.app.websocket_manager import manager
from backend.app.email_service import send_waitlist_offer_email

async def run_cleanup():
    """Runs a single pass of cleaning up expired holds and promoted waitlists."""
    db = SessionLocal()
    try:
        now = datetime.datetime.utcnow()
        
        # 1. Process expired waitlist offers
        expired_offers = db.query(Waitlist).filter(
            Waitlist.status == "OFFERED",
            Waitlist.offered_until < now
        ).all()
        
        for offer in expired_offers:
            db.execute(text("BEGIN IMMEDIATE;"))
            try:
                # Re-fetch within locked transaction
                offer = db.query(Waitlist).filter(Waitlist.id == offer.id).first()
                if not offer or offer.status != "OFFERED":
                    db.execute(text("COMMIT;"))
                    continue
                
                offer.status = "EXPIRED"
                seat = db.query(ShowSeat).filter(ShowSeat.id == offer.offered_seat_id).first()
                
                # Check for the next user on the waitlist queue
                next_waitlist = db.query(Waitlist).filter(
                    Waitlist.event_id == offer.event_id,
                    Waitlist.category == offer.category,
                    Waitlist.status == "PENDING"
                ).order_by(Waitlist.queue_position.asc()).first()
                
                if next_waitlist:
                    # Promote next waitlisted user
                    offer_expires = now + datetime.timedelta(minutes=2) # 2 minutes offer expiration for testing
                    if seat:
                        seat.status = "HELD"
                        seat.held_by_user_id = next_waitlist.user_id
                        seat.held_until = offer_expires
                    
                    next_waitlist.status = "OFFERED"
                    next_waitlist.offered_until = offer_expires
                    next_waitlist.offered_seat_id = offer.offered_seat_id
                    
                    # Load details for email
                    event = db.query(Event).filter(Event.id == offer.event_id).first()
                    user = db.query(User).filter(User.id == next_waitlist.user_id).first()
                    date_str = event.date_time.strftime("%B %d, %Y at %I:%M %p")
                    expires_str = offer_expires.strftime("%I:%M:%S %p UTC")
                    
                    send_waitlist_offer_email(
                        db=db,
                        recipient_email=user.email,
                        recipient_name=user.name,
                        event_title=event.title,
                        date_time_str=date_str,
                        category=offer.category,
                        seat_name=f"{seat.row}{seat.col}" if seat else "Unknown",
                        waitlist_id=next_waitlist.id,
                        expires_at_str=expires_str
                    )
                else:
                    # No more waitlisted users, set seat back to AVAILABLE
                    if seat:
                        seat.status = "AVAILABLE"
                        seat.held_by_user_id = None
                        seat.held_until = None
                
                db.commit()
                
                # Broadcast updated status
                if seat:
                    await manager.broadcast_to_event(offer.event_id, {
                        "type": "seat_update",
                        "seat": {
                            "id": seat.id,
                            "row": seat.row,
                            "col": seat.col,
                            "category": seat.category,
                            "status": seat.status,
                            "held_by_user_id": seat.held_by_user_id
                        }
                    })
            except Exception as e:
                db.execute(text("ROLLBACK;"))
                print(f"[Scheduler] Error processing expired waitlist {offer.id}: {e}")

        # 2. Process standard expired holds
        expired_seats = db.query(ShowSeat).filter(
            ShowSeat.status == "HELD",
            ShowSeat.held_until < now
        ).all()
        
        for seat in expired_seats:
            # Skip if this seat is tied to an active waitlist OFFERED flow (already handled above)
            is_waitlist_offer = db.query(Waitlist).filter(
                Waitlist.offered_seat_id == seat.id,
                Waitlist.status == "OFFERED"
            ).first()
            if is_waitlist_offer:
                continue
                
            db.execute(text("BEGIN IMMEDIATE;"))
            try:
                # Re-fetch within locked transaction
                seat = db.query(ShowSeat).filter(ShowSeat.id == seat.id).first()
                if seat and seat.status == "HELD" and seat.held_until < now:
                    seat.status = "AVAILABLE"
                    seat.held_by_user_id = None
                    seat.held_until = None
                    db.commit()
                    
                    # Broadcast update
                    await manager.broadcast_to_event(seat.event_id, {
                        "type": "seat_update",
                        "seat": {
                            "id": seat.id,
                            "row": seat.row,
                            "col": seat.col,
                            "category": seat.category,
                            "status": "AVAILABLE",
                            "held_by_user_id": None
                        }
                    })
                else:
                    db.execute(text("COMMIT;"))
            except Exception as e:
                db.execute(text("ROLLBACK;"))
                print(f"[Scheduler] Error processing seat hold {seat.id}: {e}")
                
    except Exception as e:
        print(f"[Scheduler] Database connection or select error: {e}")
    finally:
        db.close()

async def start_cleanup_scheduler():
    """Background loop that periodically executes cleanup tasks."""
    print("[Scheduler] Starting hold cleanup task loop...")
    while True:
        try:
            await asyncio.sleep(5)
            await run_cleanup()
        except asyncio.CancelledError:
            print("[Scheduler] Cleanup loop stopped.")
            break
        except Exception as e:
            print(f"[Scheduler] Cleanup loop encountered an exception: {e}")
