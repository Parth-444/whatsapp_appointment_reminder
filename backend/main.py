# FastAPI app
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from backend.schemas import AppointmentCreate, AppointmentResponse
from backend.database import get_db
from backend.models import Appointment, create_tables
from backend.scheduler import start_scheduler, stop_scheduler
from typing import List
from backend.messaging import message_notification
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_headers=["*"],
    allow_methods=["*"],
)

@app.get("/appointments", response_model=List[AppointmentResponse])
def get_all_appointments(db: Session = Depends(get_db)):

    return db.query(Appointment).all()


@app.get("/appointments/{appointment_id}", response_model=AppointmentResponse)
def get_an_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment

@app.post("/appointments", response_model=AppointmentResponse, status_code=201)
def create_appointment(appointment: AppointmentCreate, db: Session = Depends(get_db)):
    new_appointment = Appointment(**appointment.model_dump())
    try:
        db.add(new_appointment)
        db.commit()
        db.refresh(new_appointment)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to save appointment")
    
    try:
        message_notification(new_appointment)
    except Exception:
        logger.exception(
            "Appointment %s was created, but Twilio message sending failed.",
            new_appointment.id,
        )
    
    return new_appointment
