"""Reminder scheduling helpers."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.messaging import reminder_notification
from backend.models import Appointment


logger = logging.getLogger(__name__)

# Keeps reminders from being sent repeatedly while the app process is running.
_reminded_appointment_ids: set[int] = set()
_scheduler: BackgroundScheduler | None = None


def send_upcoming_appointment_reminders() -> None:
    """Send reminders for appointments scheduled within the next hour."""

    now = datetime.now(timezone.utc)
    reminder_window_end = now + timedelta(hours=1)
    db: Session = SessionLocal()

    try:
        upcoming_appointments = (
            db.query(Appointment)
            .filter(Appointment.appointment_date > now)
            .filter(Appointment.appointment_date <= reminder_window_end)
            .all()
        )

        for appointment in upcoming_appointments:
            if appointment.id in _reminded_appointment_ids:
                continue

            try:
                reminder_notification(appointment)
            except Exception:
                logger.exception(
                    "Failed to send reminder for appointment %s.",
                    appointment.id,
                )
                continue

            _reminded_appointment_ids.add(appointment.id)
            logger.info("Reminder sent for appointment %s.", appointment.id)
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler:
    """Start the background scheduler if it is not already running."""

    global _scheduler

    if _scheduler is not None and _scheduler.running:
        return _scheduler

    _scheduler = BackgroundScheduler(timezone="UTC")
    _scheduler.add_job(
        send_upcoming_appointment_reminders,
        trigger="interval",
        minutes=1,
        id="appointment_reminder_job",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("Appointment reminder scheduler started.")
    return _scheduler


def stop_scheduler() -> None:
    """Stop the background scheduler if it is running."""

    global _scheduler

    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Appointment reminder scheduler stopped.")
    _scheduler = None
