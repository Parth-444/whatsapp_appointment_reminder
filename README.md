# Reminder System

A small appointment booking and reminder system built with FastAPI, Streamlit, PostgreSQL, Twilio, and APScheduler.

The project lets a user:
- create an appointment from a Streamlit form
- store that appointment in PostgreSQL
- send a WhatsApp confirmation message after creation
- view all appointments in a simple dashboard
- automatically send a reminder when an appointment is within the next hour

## Tech Stack

- `FastAPI` for the backend API
- `SQLAlchemy` for ORM/database modeling
- `PostgreSQL` for persistent storage
- `Streamlit` for the frontend form and dashboard
- `Twilio` for WhatsApp notifications
- `APScheduler` for background reminder jobs

## Project Structure

```text
backend/
  main.py
  database.py
  models.py
  schemas.py
  messaging.py
  scheduler.py
frontend/
  app.py
.env
pyproject.toml
```

## Features

- Create appointments with:
  - name
  - phone number
  - appointment date
  - appointment time
- Store appointments in PostgreSQL
- Send WhatsApp confirmation messages
- Show all appointments in a dashboard
- Check every minute for appointments happening within the next hour
- Send reminder messages automatically

## How Data Flows

1. The user fills the Streamlit form in `frontend/app.py`.
2. The frontend combines the selected date and time into a single `datetime`.
3. The frontend sends a `POST` request to the FastAPI backend.
4. FastAPI validates the input using Pydantic schemas in `backend/schemas.py`.
5. SQLAlchemy stores the appointment in the `appointments` table defined in `backend/models.py`.
6. After saving, the backend sends a WhatsApp confirmation message using Twilio.
7. APScheduler runs in the background and checks every minute for appointments that are within the next hour.
8. If a matching appointment is found, a reminder WhatsApp message is sent.

## Database Design

The `appointments` table contains:

- `id`: auto-generated primary key
- `name`: appointment name
- `phone_number`: user phone number
- `appointment_date`: date and time of the appointment

The `appointment_date` field is stored as a real `datetime`, which makes scheduling and reminder logic easier and more reliable.

## Environment Variables

Create a `.env` file in the project root with:

```env
DATABASE_URL=postgresql://postgres:YOUR_URL_ENCODED_PASSWORD@your-supabase-host:5432/postgres
TWILIO_SID=your_twilio_sid
TWILIO_TOKEN=your_twilio_token
TWILIO_FROM_NUMBER=whatsapp:+14155238886
```

Notes:
- `DATABASE_URL` should be your Supabase PostgreSQL connection string.
- If your password contains characters like `@`, `:`, `/`, or `#`, URL-encode only the password portion.
- The recipient phone number is not stored in `.env`; it is taken dynamically from the appointment form.

## Installation

This project is set up to use `uv`.

Install dependencies:

```powershell
uv sync
```

If `uv` is not available in your terminal, use the project virtual environment directly after setup.

## Running the Project

Start the backend in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

Start the frontend in another terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend/app.py
```

Backend docs will be available at:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### `GET /appointments`

Returns all saved appointments.

### `GET /appointments/{appointment_id}`

Returns a single appointment by ID.

### `POST /appointments`

Creates a new appointment.

Example request body:

```json
{
  "name": "Parth Shah",
  "phone_number": "+918126468387",
  "appointment_date": "2026-07-10T16:00:00"
}
```

## Reminder Scheduling

The reminder system is implemented in `backend/scheduler.py`.

- A background scheduler starts with the FastAPI app.
- It runs every minute.
- It checks the database for appointments scheduled within the next hour.
- For matching appointments, it sends a reminder through Twilio.

Current limitation:
- reminder tracking is kept in memory for the current app run
- if the backend restarts, the same reminder could be sent again for an appointment that already received one

## Twilio Messaging Behavior

- A confirmation message is sent immediately after an appointment is created.
- A reminder message is sent when the appointment is within the next hour.
- If Twilio fails, the appointment is still saved successfully.
- Twilio failures are logged instead of crashing the request.

## Frontend Pages

The Streamlit app contains two simple views:

- `Create Appointment`
  - form for name, phone number, date, and time
- `Dashboard`
  - table showing all stored appointments

## Known Limitations

- Reminder-sent tracking is not yet stored in the database.
- The Streamlit frontend uses a fixed backend URL: `http://127.0.0.1:8000`.
- Phone number validation is basic.
- There is no update or delete endpoint yet.

## Future Improvements

- Persist reminder status in the database
- Add update and delete endpoints
- Add stronger phone number validation
- Add authentication/admin access
- Improve frontend styling and filtering
- Support deployment configuration for production
