import threading
import time
import requests
import datetime

BASE_URL = "http://127.0.0.1:8000"

def register_user(email, password, name, role):
    url = f"{BASE_URL}/api/auth/register"
    payload = {
        "email": email,
        "password": password,
        "name": name,
        "role": role
    }
    r = requests.post(url, json=payload)
    return r.status_code, r.json()

def login_user(email, password):
    url = f"{BASE_URL}/api/auth/login"
    payload = {
        "email": email,
        "password": password
    }
    r = requests.post(url, json=payload)
    return r.json()

def run_tests():
    print("=== STARTING TICKET booking PLATFORM SCENARIOS ===")

    # 1. Register users (If already exist, we will just login)
    print("\n[Step 1] Registering users...")
    register_user("test_admin@tickets.com", "admin123", "Test Admin", "ADMIN")
    register_user("test_cust_a@gmail.com", "cust123", "Customer A", "CUSTOMER")
    register_user("test_cust_b@gmail.com", "cust123", "Customer B", "CUSTOMER")
    register_user("test_org@tickets.com", "org123", "Test Organizer", "ORGANIZER")

    admin = login_user("test_admin@tickets.com", "admin123")
    cust_a = login_user("test_cust_a@gmail.com", "cust123")
    cust_b = login_user("test_cust_b@gmail.com", "cust123")
    org = login_user("test_org@tickets.com", "org123")

    headers_admin = {"Authorization": f"Bearer {admin['access_token']}"}
    headers_cust_a = {"Authorization": f"Bearer {cust_a['access_token']}"}
    headers_cust_b = {"Authorization": f"Bearer {cust_b['access_token']}"}
    headers_org = {"Authorization": f"Bearer {org['access_token']}"}

    # 2. Create Venue
    print("\n[Step 2] Admin creating a small venue...")
    venue_payload = {
        "name": "Micro Hall",
        "location": "Suite 101",
        "layout_json": '{"rows": ["A"], "cols": 2, "categories": {"Premium": ["A"]}}' # Only Row A (Seats A1, A2) - Premium
    }
    r = requests.post(f"{BASE_URL}/api/venues", json=venue_payload, headers=headers_admin)
    venue = r.json()
    venue_id = venue["id"]
    print(f"Created Venue ID: {venue_id}")

    # 3. Create Event
    print("\n[Step 3] Organizer creating an event...")
    event_payload = {
        "title": "Private Concert",
        "description": "Very exclusive",
        "event_type": "CONCERT",
        "date_time": (datetime.datetime.utcnow() + datetime.timedelta(days=1)).isoformat() + "Z",
        "venue_id": venue_id,
        "pricing_json": '{"Premium": 50.0}'
    }
    r = requests.post(f"{BASE_URL}/api/events", json=event_payload, headers=headers_org)
    event = r.json()
    event_id = event["id"]
    print(f"Created Event ID: {event_id} ({event['title']})")

    # Fetch seat mapping
    r = requests.get(f"{BASE_URL}/api/events/{event_id}/seats", headers=headers_cust_a)
    seats = r.json()
    seat_names = [f"{s['row']}{s['col']}" for s in seats]
    print(f"Seats generated in event: {seat_names}")
    seat_a1 = seats[0]
    seat_a2 = seats[1]

    # 4. Scenario: Concurrency Protection (Hold same seat)
    print("\n[Step 4] Concurrency test: Customer A and B attempt to hold Seat A1 simultaneously...")
    results = []

    def hold_attempt(cust_headers, cust_name):
        r = requests.post(
            f"{BASE_URL}/api/events/{event_id}/hold",
            json={"seat_ids": [seat_a1["id"]]},
            headers=cust_headers
        )
        results.append((cust_name, r.status_code, r.json()))

    t1 = threading.Thread(target=hold_attempt, args=(headers_cust_a, "Customer A"))
    t2 = threading.Thread(target=hold_attempt, args=(headers_cust_b, "Customer B"))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    success_count = 0
    fail_count = 0
    for name, code, res in results:
        print(f"Result for {name}: Status Code {code} - {res}")
        if code == 200:
            success_count += 1
        else:
            fail_count += 1

    if success_count == 1 and fail_count == 1:
        print(">>> SUCCESS: Concurrency protection verified. Exactly one customer succeeded in holding the seat.")
    else:
        print(">>> FAILED: Concurrency violation! Multiple holds or zero holds succeeded.")

    # 5. Book seat A1 for the successful customer, and hold/book seat A2 to sell out the event
    print("\n[Step 5] Finalizing bookings to sell out the event...")
    # Determine who holds seat A1
    holder_headers = None
    other_headers = None
    if results[0][1] == 200 and results[0][0] == "Customer A":
        holder_headers = headers_cust_a
        other_headers = headers_cust_b
        holder_name = "Customer A"
        other_name = "Customer B"
    else:
        holder_headers = headers_cust_b
        other_headers = headers_cust_a
        holder_name = "Customer B"
        other_name = "Customer A"

    # Confirm A1 booking
    r = requests.post(f"{BASE_URL}/api/events/{event_id}/book", json={"seat_ids": [seat_a1["id"]]}, headers=holder_headers)
    print(f"Holder ({holder_name}) booking Seat A1: {r.status_code}")
    
    # Holder holds and books A2 to completely sell out event
    requests.post(f"{BASE_URL}/api/events/{event_id}/hold", json={"seat_ids": [seat_a2["id"]]}, headers=holder_headers)
    r = requests.post(f"{BASE_URL}/api/events/{event_id}/book", json={"seat_ids": [seat_a2["id"]]}, headers=holder_headers)
    print(f"Holder ({holder_name}) booking Seat A2: {r.status_code}")

    # 6. Test Waitlist Placement
    print("\n[Step 6] Event is now sold out. Other customer joins waitlist...")
    # Other customer tries to hold Seat A1 (fails)
    r = requests.post(f"{BASE_URL}/api/events/{event_id}/hold", json={"seat_ids": [seat_a1["id"]]}, headers=other_headers)
    print(f"Other customer ({other_name}) hold A1 (expected failure): Status {r.status_code} - {r.json().get('detail')}")

    # Other customer joins waitlist
    r = requests.post(f"{BASE_URL}/api/events/{event_id}/waitlist", json={"category": "Premium"}, headers=other_headers)
    waitlist_res = r.json()
    print(f"Joined Waitlist: {waitlist_res}")

    # 7. Cancel booking and promote waitlist
    print("\n[Step 7] Holder cancels booking for Seat A1, waitlist should auto-assign to other customer...")
    # Get holder's booking list to find A1 booking ID
    r = requests.get(f"{BASE_URL}/api/bookings/me", headers=holder_headers)
    bookings = r.json()
    a1_booking = [b for b in bookings if any(s["id"] == seat_a1["id"] for s in b["seats"])][0]
    
    # Cancel the booking
    r = requests.post(f"{BASE_URL}/api/bookings/{a1_booking['id']}/cancel", headers=holder_headers)
    print(f"Cancelled booking {a1_booking['reference']}: {r.status_code}")

    # Let database update and let's check waitlist status
    time.sleep(1)
    r = requests.get(f"{BASE_URL}/api/waitlist/me", headers=other_headers)
    other_waitlists = r.json()
    target_wl = [w for w in other_waitlists if w["id"] == waitlist_res["id"]][0]
    print(f"Other customer's Waitlist status: {target_wl['status']}")
    print(f"Offered Seat Name: {target_wl.get('offered_seat_name')}")
    print(f"Offered Seat ID: {target_wl.get('offered_seat_id')}")

    # Verify that the seat is held for Customer B
    r = requests.get(f"{BASE_URL}/api/events/{event_id}/seats", headers=other_headers)
    curr_seats = r.json()
    seat_a1_now = [s for s in curr_seats if s["id"] == seat_a1["id"]][0]
    print(f"Seat A1 status now: {seat_a1_now['status']} (held by user: {seat_a1_now['held_by_user_id']})")

    # Complete Waitlist booking
    print("\n[Step 8] Other customer claiming waitlist offer and paying...")
    r = requests.post(
        f"{BASE_URL}/api/events/{event_id}/book",
        json={"seat_ids": [target_wl["offered_seat_id"]], "waitlist_id": target_wl["id"]},
        headers=other_headers
    )
    print(f"Claim booking result: Status {r.status_code}")
    
    # Check bookings
    r = requests.get(f"{BASE_URL}/api/bookings/me", headers=other_headers)
    print(f"Other customer's Bookings: {[b['reference'] for b in r.json()]}")

    print("\n=== TICKET PLATFORM AUTOMATED TEST COMPLETED ===")

if __name__ == "__main__":
    run_tests()
