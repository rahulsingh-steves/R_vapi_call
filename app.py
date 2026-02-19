from fastapi import FastAPI
from datetime import datetime

from db_config.db_connection import SessionLocal
from db_config.db_model import Appointment

app = FastAPI()



@app.post("/create")
def create(user_phone: str, user_name: str, purpose: str, start_time: str):
    db = SessionLocal()

    time_obj = datetime.fromisoformat(start_time)

    conflict = db.query(Appointment).filter(
        Appointment.start_time == time_obj,
        Appointment.status == "scheduled"
    ).first()

    if conflict:
        return {"success": False, "message": "Slot already booked."}

    appt = Appointment(
        user_phone=user_phone,
        user_name=user_name,
        purpose=purpose,
        start_time=time_obj
    )

    db.add(appt)
    db.commit()

    return {"success": True, "message": "Appointment created successfully."}


@app.post("/cancel")
def cancel(user_phone: str):
    db = SessionLocal()

    appt = db.query(Appointment).filter(
        Appointment.user_phone == user_phone,
        Appointment.status == "scheduled"
    ).order_by(Appointment.start_time.desc()).first()

    if not appt:
        return {"success": False, "message": "No active appointment found."}

    appt.status = "cancelled"
    db.commit()

    return {"success": True, "message": "Your appointment has been cancelled."}



@app.post("/reschedule")
def reschedule(user_phone: str, new_time: str):
    db = SessionLocal()

    appt = db.query(Appointment).filter(
        Appointment.user_phone == user_phone,
        Appointment.status == "scheduled"
    ).first()

    if not appt:
        return {"success": False, "message": "No appointment to reschedule."}

    time_obj = datetime.fromisoformat(new_time)

    conflict = db.query(Appointment).filter(
        Appointment.start_time == time_obj,
        Appointment.status == "scheduled"
    ).first()

    if conflict:
        return {"success": False, "message": "Requested slot is unavailable."}

    appt.start_time = time_obj
    db.commit()

    return {"success": True, "message": "Appointment rescheduled successfully."}



@app.get("/list")
def list_appointments(user_phone: str):
    db = SessionLocal()

    appts = db.query(Appointment).filter(
        Appointment.user_phone == user_phone,
        Appointment.status == "scheduled"
    ).all()

    return [{"time": a.start_time, "purpose": a.purpose} for a in appts]
