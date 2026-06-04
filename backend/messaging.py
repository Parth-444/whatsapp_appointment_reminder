"""Twilio messaging helpers."""

from __future__ import annotations

import os
from datetime import datetime

from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()


def _get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


TWILIO_SID = _get_required_env("TWILIO_SID")
TWILIO_TOKEN = _get_required_env("TWILIO_TOKEN")
TWILIO_FROM_NUMBER = _get_required_env("TWILIO_FROM_NUMBER")

client = Client(TWILIO_SID, TWILIO_TOKEN)


def _format_appointment_date(appointment_date: datetime) -> str:
    return appointment_date.strftime("%d %B %Y")


def _format_appointment_time(appointment_date: datetime) -> str:
    return appointment_date.strftime("%I:%M %p").lstrip("0")


def _format_appointment_details(new_appointment) -> str:
    formatted_date = _format_appointment_date(new_appointment.appointment_date)
    formatted_time = _format_appointment_time(new_appointment.appointment_date)
    return (
        f"The appointment is set for {new_appointment.name}, "
        f"the phone number is {new_appointment.phone_number}, "
        f"for the date {formatted_date} at {formatted_time}."
    )


def message_notification(new_appointment) -> str:
    message = client.messages.create(
        body=_format_appointment_details(new_appointment),
        from_=TWILIO_FROM_NUMBER,
        to=f"whatsapp:{new_appointment.phone_number}",
    )
    return message.sid


def reminder_notification(new_appointment) -> str:
    message = client.messages.create(
        body=(
            f"Reminder: {new_appointment.name}, your appointment is in 1 hour. "
            f"{_format_appointment_details(new_appointment)}"
        ),
        from_=TWILIO_FROM_NUMBER,
        to=f"whatsapp:{new_appointment.phone_number}",
    )
    return message.sid
