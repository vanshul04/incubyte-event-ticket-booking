# Implementation Notes

1. **Concurrency Control:** `services.create_booking` issues `BEGIN IMMEDIATE` on SQLite and performs a conditional `UPDATE events SET available_seats = available_seats - :qty WHERE id = :id AND available_seats >= :qty` so concurrent requests cannot oversell.
2. **Security:** Passwords use `os.urandom(16)` per-user salt with PBKDF2-SHA256 (100,000 iterations) and constant-time comparison (`hmac.compare_digest`).
3. **Frontend:** Built with React 18 + Tailwind CSS, replacing the original vanilla HTML/JS prototype.
