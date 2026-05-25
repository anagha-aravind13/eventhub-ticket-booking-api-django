# EventHub — Secure Event Booking & Ticketing API

## Overview
EventHub is a Django REST Framework backend for managing events, bookings, and secure JWT-protected access. The platform supports admins creating events, users booking tickets, and booking status tracking with transaction-safe seat allocation.

## Key Features
- JWT authentication for all protected endpoints
- Admin-only event management
- Booking creation with row-level locking (`select_for_update()`)
- Seat availability tracking and overbooking prevention
- Event filtering by `title`, `venue`, and `date`
- Pagination for event listings
- User-specific event list (`/api/events/my-events/`)
- Booking status values: `CONFIRMED`, `CANCELLED`
- Swagger and Redoc API documentation
- Streamlit UI for manual testing and screenshots
- Architecture diagram included as `architecture.png`

## Setup
1. Open a terminal in the project root.
2. Activate your Python virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy the example environment file:
   ```bash
   copy .env.example .env
   ```
5. Update `.env` with your local settings.
6. Run migrations:
   ```bash
   python manage.py migrate
   ```
7. Start the Django server:
   ```bash
   python manage.py runserver
   ```
8. Start the Streamlit tester in a second terminal:
   ```bash
   streamlit run streamlit_app.py
   ```

## Environment Configuration
Use `.env` for local credentials. Do not commit `.env` to GitHub.

Example fields in `.env`:
- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

## API Endpoints
### Authentication
- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/refresh/`

### Event Management
- `GET /api/events/`
- `POST /api/events/` (admin only)
- `GET /api/events/{id}/`
- `PUT /api/events/{id}/` (admin only)
- `DELETE /api/events/{id}/` (admin only)
- `GET /api/events/my-events/`

### Booking
- `POST /api/bookings/`
- `GET /api/my-bookings/`
- `PATCH /api/bookings/{id}/`
- `DELETE /api/bookings/{id}/`

### API Documentation
- `GET /swagger/`
- `GET /redoc/`

## Database Schema
EventHub uses Django models and PostgreSQL tables to store data.

### Tables
- `auth_user` (built-in Django user table)
- `events_event`
- `bookings_booking`

### `events_event` fields
- `id`
- `title`
- `description`
- `venue`
- `total_seats`
- `available_seats`
- `event_date`
- `created_by` (foreign key to user)
- `created_at`
- `updated_at`

### `bookings_booking` fields
- `id`
- `user` (foreign key to user)
- `event` (foreign key to event)
- `tickets_booked`
- `booking_status` (`CONFIRMED` or `CANCELLED`)
- `booking_date`

## Request Notes
- Set header: `Authorization: Bearer <access_token>`
- Use `Content-Type: application/json`

## Booking Flow
1. User registers and logs in.
2. User sends booking request with `event_id` and `tickets_booked`.
3. Backend uses `transaction.atomic()` and `select_for_update()`.
4. If enough seats are available, the booking is confirmed.
5. If the user cancels, the booking becomes `CANCELLED` and seats are restored.

## Event Filtering
Use query parameters on `/api/events/`:
- `?venue=bangalore`
- `?title=concert`
- `?date=2026-07-15`
- `?page=1`

## Streamlit Tester
Run:
```bash
streamlit run streamlit_app.py
```
Use the UI to:
- log in
- register
- list events
- create events (admin)
- create bookings
- view my bookings
- cancel bookings

## Screenshots
Capture the Streamlit UI and include screenshots in your project README or portfolio.
Store captures in the `screenshots/` folder and link them from the repository.
Recommended views:
- Login and token status
- Event list and filtering
- Create event form
- Booking history
- Booking cancellation

## Concurrency and Transactions
Booking operations use PostgreSQL row locking to prevent simultaneous overbooking. This ensures accurate seat counts even when multiple users submit bookings at the same time.
