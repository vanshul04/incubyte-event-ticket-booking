import concurrent.futures
import datetime
from tests.conftest import get_auth_headers


def _future_iso(days: int = 10) -> str:
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=days)).isoformat()


def _past_iso(days: int = 2) -> str:
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).isoformat()


def _create_sample_event(client, admin_headers, code="EVT-001", price=100.0, seats=10, dt=None):
    payload = {
        "event_code": code,
        "title": "Eventra Tech Conf",
        "description": "Annual engineering conference",
        "category": "Technology",
        "event_type": "CONFERENCE",
        "venue_name": "Main Hall",
        "venue_location": "Bengaluru",
        "date_time": dt or _future_iso(10),
        "ticket_price": price,
        "total_seats": seats,
    }
    return client.post("/api/events", json=payload, headers=admin_headers)


# --- Auth & RBAC Tests ---

def test_register_and_login_success(client):
    res = client.post(
        "/api/auth/register",
        json={"email": "newuser@eventra.com", "password": "secret123", "name": "New User", "role": "ADMIN"},
    )
    assert res.status_code == 201
    # Public registration must always assign CUSTOMER
    assert res.json()["role"] == "CUSTOMER"

    login_res = client.post(
        "/api/auth/login",
        json={"email": "newuser@eventra.com", "password": "secret123"},
    )
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()


def test_duplicate_registration(client):
    res = client.post(
        "/api/auth/register",
        json={"email": "user1@eventra.com", "password": "password123", "name": "Dup"},
    )
    assert res.status_code == 400


def test_invalid_credentials(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "user1@eventra.com", "password": "wrongpassword"},
    )
    assert res.status_code == 401


def test_unauthorized_access(client):
    res = client.get("/api/bookings/me")
    assert res.status_code == 401


# --- Event Management Tests ---

def test_admin_only_event_creation(client):
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    res = _create_sample_event(client, user_headers)
    assert res.status_code == 403

    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    res_admin = _create_sample_event(client, admin_headers)
    assert res_admin.status_code == 201
    assert res_admin.json()["available_seats"] == 10


def test_duplicate_event_code(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    assert _create_sample_event(client, admin_headers, code="DUP-1").status_code == 201
    assert _create_sample_event(client, admin_headers, code="DUP-1").status_code == 400


def test_event_update_and_deletion(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    ev = _create_sample_event(client, admin_headers, code="UPD-1").json()

    upd = client.put(f"/api/events/{ev['id']}", json={"title": "Updated Title", "ticket_price": 125.0}, headers=admin_headers)
    assert upd.status_code == 200
    assert upd.json()["title"] == "Updated Title"
    assert upd.json()["ticket_price"] == 125.0

    dele = client.delete(f"/api/events/{ev['id']}", headers=admin_headers)
    assert dele.status_code == 204
    assert client.get(f"/api/events/{ev['id']}").status_code == 404


def test_event_search_and_filtering(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    _create_sample_event(client, admin_headers, code="SRCH-1", price=50.0)
    client.post(
        "/api/events",
        json={
            "event_code": "SRCH-2",
            "title": "Jazz Night",
            "category": "Music",
            "event_type": "CONCERT",
            "venue_name": "Blue Note",
            "date_time": _future_iso(15),
            "ticket_price": 200.0,
            "total_seats": 50,
        },
        headers=admin_headers,
    )

    assert len(client.get("/api/events?q=Jazz").json()) == 1
    assert len(client.get("/api/events?category=Music").json()) == 1
    assert len(client.get("/api/events?min_price=100&max_price=250").json()) == 1


# --- Booking & Cancellation Tests ---

def test_book_one_and_multiple_tickets_and_total(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="BK-1", price=75.0, seats=10).json()

    b1 = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=user_headers)
    assert b1.status_code == 201
    assert b1.json()["total_amount"] == 75.0

    b2 = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 3}, headers=user_headers)
    assert b2.status_code == 201
    assert b2.json()["total_amount"] == 225.0

    ev_after = client.get(f"/api/events/{ev['id']}").json()
    assert ev_after["available_seats"] == 6


def test_invalid_quantity_and_insufficient_seats(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="BK-2", seats=2).json()

    assert client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 0}, headers=user_headers).status_code == 422
    assert client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 5}, headers=user_headers).status_code == 400


def test_booking_past_event_rejected(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="PAST-1", dt=_past_iso(2)).json()

    res = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=user_headers)
    assert res.status_code == 400


def test_cancellation_rules_and_seat_restoration(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    u1_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    u2_headers = get_auth_headers(client, "user2@eventra.com", "password123")

    ev = _create_sample_event(client, admin_headers, code="CANC-1", seats=5).json()
    booking = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 2}, headers=u1_headers).json()

    # Another user cannot cancel
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=u2_headers).status_code == 403

    # Owner cancels -> seats restored
    canc = client.post(f"/api/bookings/{booking['id']}/cancel", headers=u1_headers)
    assert canc.status_code == 200
    assert canc.json()["status"] == "CANCELLED"
    assert client.get(f"/api/events/{ev['id']}").json()["available_seats"] == 5

    # Duplicate cancellation rejected
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=u1_headers).status_code == 400


def test_cancellation_after_event_starts_rejected(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    u1_headers = get_auth_headers(client, "user1@eventra.com", "password123")

    ev = _create_sample_event(client, admin_headers, code="CANC-PAST", seats=5).json()
    booking = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=u1_headers).json()

    # Move event into the past
    client.put(f"/api/events/{ev['id']}", json={"date_time": _past_iso(1)}, headers=admin_headers)
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=u1_headers).status_code == 400


def test_concurrent_booking_prevents_overselling(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    u1_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    u2_headers = get_auth_headers(client, "user2@eventra.com", "password123")

    ev = _create_sample_event(client, admin_headers, code="CONC-1", seats=3).json()

    def attempt(headers):
        return client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 2}, headers=headers).status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(attempt, u1_headers)
        f2 = pool.submit(attempt, u2_headers)
        statuses = sorted([f1.result(), f2.result()])

    assert statuses == [201, 400]
    assert client.get(f"/api/events/{ev['id']}").json()["available_seats"] == 1


# --- Additional Required Scenarios (Auth, RBAC, Seats, Filters, Admin, Concurrency) ---

def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_get_me_and_invalid_token_rejected(client):
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    me = client.get("/api/auth/me", headers=user_headers)
    assert me.status_code == 200
    assert me.json()["email"] == "user1@eventra.com"
    assert me.json()["role"] == "CUSTOMER"

    bad = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-valid-jwt"})
    assert bad.status_code == 401


def test_organizer_permissions_and_admin_restriction(client):
    org_headers = get_auth_headers(client, "org@eventra.com", "orgpassword")
    created = _create_sample_event(client, org_headers, code="ORG-1", seats=15)
    assert created.status_code == 201
    ev_id = created.json()["id"]

    # Organizer can add seats and update event, but cannot access admin-only endpoints
    added = client.post(f"/api/events/{ev_id}/seats/add", json={"additional_seats": 5}, headers=org_headers)
    assert added.status_code == 200
    assert added.json()["total_seats"] == 20
    assert added.json()["available_seats"] == 20

    assert client.get("/api/admin/stats", headers=org_headers).status_code == 403
    assert client.get("/api/admin/bookings", headers=org_headers).status_code == 403


def test_customer_cannot_manage_events_or_admin_routes(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="RBAC-1").json()

    assert client.put(f"/api/events/{ev['id']}", json={"title": "Hack"}, headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{ev['id']}", headers=user_headers).status_code == 403
    assert client.post(f"/api/events/{ev['id']}/seats/add", json={"additional_seats": 5}, headers=user_headers).status_code == 403
    assert client.patch(f"/api/events/{ev['id']}/availability", json={"status": "CANCELLED"}, headers=user_headers).status_code == 403
    assert client.get("/api/admin/stats", headers=user_headers).status_code == 403
    assert client.get("/api/admin/bookings", headers=user_headers).status_code == 403


def test_event_not_found_returns_404(client):
    res = client.get("/api/events/999999")
    assert res.status_code == 404


def test_event_availability_toggle_blocks_booking(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="AVAIL-1", seats=10).json()

    paused = client.patch(
        f"/api/events/{ev['id']}/availability",
        json={"status": "CANCELLED"},
        headers=admin_headers,
    )
    assert paused.status_code == 200
    assert paused.json()["status"] == "CANCELLED"

    # Cancelled events are hidden from default active list and rejected for booking
    assert all(e["id"] != ev["id"] for e in client.get("/api/events").json())
    assert client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=user_headers).status_code == 400

    reactivated = client.patch(
        f"/api/events/{ev['id']}/availability",
        json={"status": "ACTIVE"},
        headers=admin_headers,
    )
    assert reactivated.status_code == 200
    assert reactivated.json()["status"] == "ACTIVE"
    assert client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=user_headers).status_code == 201


def test_event_venue_date_range_and_include_past_filters(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    _create_sample_event(client, admin_headers, code="FLT-PAST", dt=_past_iso(3))
    _create_sample_event(client, admin_headers, code="FLT-SOON", dt=_future_iso(5))
    client.post(
        "/api/events",
        json={
            "event_code": "FLT-LATER",
            "title": "Summer Gala",
            "category": "Arts",
            "event_type": "CONCERT",
            "venue_name": "Symphony Arena",
            "date_time": _future_iso(25),
            "ticket_price": 90.0,
            "total_seats": 30,
        },
        headers=admin_headers,
    )

    # Default excludes past events
    default_codes = {e["event_code"] for e in client.get("/api/events").json()}
    assert "FLT-PAST" not in default_codes
    assert {"FLT-SOON", "FLT-LATER"}.issubset(default_codes)

    # include_past=true surfaces past events
    with_past = {e["event_code"] for e in client.get("/api/events?include_past=true").json()}
    assert "FLT-PAST" in with_past

    # Venue filter
    venue_res = client.get("/api/events?venue=Symphony").json()
    assert [e["event_code"] for e in venue_res] == ["FLT-LATER"]

    # Date range filter
    start = _future_iso(10)
    end = _future_iso(30)
    range_res = client.get("/api/events", params={"start_date": start, "end_date": end}).json()
    assert [e["event_code"] for e in range_res] == ["FLT-LATER"]


def test_timezone_offset_normalized_to_utc(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    user_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    # Create an event 1 minute in the past in UTC expressed with +05:30 offset:
    # e.g., now(UTC) + 5h29m with +05:30 offset == now(UTC) - 1m (past!)
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    past_utc_in_ist = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=5)).astimezone(ist).isoformat()
    ev = _create_sample_event(client, admin_headers, code="TZ-PAST", dt=past_utc_in_ist).json()

    res = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=user_headers)
    assert res.status_code == 400


def test_my_bookings_and_booking_detail_access_control(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    u1_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    u2_headers = get_auth_headers(client, "user2@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="DET-1", price=40.0, seats=10).json()

    booking = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 2}, headers=u1_headers).json()

    my_list = client.get("/api/bookings/me", headers=u1_headers)
    assert my_list.status_code == 200
    assert len(my_list.json()) == 1
    assert my_list.json()[0]["id"] == booking["id"]

    assert client.get(f"/api/bookings/{booking['id']}", headers=u1_headers).status_code == 200
    assert client.get(f"/api/bookings/{booking['id']}", headers=admin_headers).status_code == 200
    assert client.get(f"/api/bookings/{booking['id']}", headers=u2_headers).status_code == 403
    assert client.get("/api/bookings/999999", headers=u1_headers).status_code == 404
    assert client.post("/api/bookings/999999/cancel", headers=u1_headers).status_code == 404


def test_admin_stats_and_bookings_reflect_bookings_and_cancellations(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    u1_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    u2_headers = get_auth_headers(client, "user2@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="STAT-1", price=50.0, seats=10).json()

    b1 = client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 2}, headers=u1_headers).json()
    client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 3}, headers=u2_headers)
    client.post(f"/api/bookings/{b1['id']}/cancel", headers=u1_headers)

    stats = client.get("/api/admin/stats", headers=admin_headers).json()
    assert stats["total_events"] == 1
    assert stats["active_events"] == 1
    assert stats["total_bookings"] == 2
    assert stats["confirmed_bookings"] == 1
    assert stats["cancelled_bookings"] == 1
    assert stats["total_revenue"] == 150.0

    all_bookings = client.get("/api/admin/bookings", headers=admin_headers).json()
    assert len(all_bookings) == 2


def test_high_contention_sellout_never_oversells(client):
    admin_headers = get_auth_headers(client, "admin@eventra.com", "adminpassword")
    u1_headers = get_auth_headers(client, "user1@eventra.com", "password123")
    u2_headers = get_auth_headers(client, "user2@eventra.com", "password123")
    ev = _create_sample_event(client, admin_headers, code="SELLOUT-1", seats=3).json()

    def attempt(idx):
        headers = u1_headers if idx % 2 == 0 else u2_headers
        return client.post("/api/bookings", json={"event_id": ev["id"], "quantity": 1}, headers=headers).status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(attempt, range(6)))

    assert results.count(201) == 3
    assert results.count(400) == 3
    ev_after = client.get(f"/api/events/{ev['id']}").json()
    assert ev_after["available_seats"] == 0
