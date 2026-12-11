# Eventra Database Schema

- **`users`**: `id` (PK), `email` (unique, indexed), `password_hash`, `role`, `name`, `created_at`.
- **`events`**: `id` (PK), `event_code` (unique, indexed), `title` (indexed), `description`, `category` (indexed), `event_type`, `venue_name` (indexed), `venue_location`, `date_time` (indexed), `ticket_price` (indexed), `total_seats`, `available_seats`, `organizer_id` (FK -> `users.id`), `status` (indexed), `created_at`. Check constraints ensure non-negative price and seat counts.
- **`bookings`**: `id` (PK), `reference` (unique, indexed), `user_id` (FK -> `users.id`), `event_id` (FK -> `events.id`), `quantity` (> 0), `unit_price`, `total_amount` (>= 0), `status`, `created_at`, `cancelled_at`. Composite indexes on `(user_id, status)` and `(event_id, status)`.
