from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, TIMESTAMP, Text
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime
from validator import CreateRequest, CancelRequest, RescheduleRequest
from dateutil import parser









DATABASE_URL = "postgresql://postgres:5455@localhost:5455/VP_DEMO_latest"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True)
    user_phone = Column(String)
    user_name = Column(String)
    purpose = Column(Text)
    start_time = Column(TIMESTAMP)
    status = Column(String, default="scheduled")
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/create")
def create(req: CreateRequest):
    db = SessionLocal()

    time_obj = parser.parse(req.start_time)

    conflict = db.query(Appointment).filter(
        Appointment.start_time == time_obj,
        Appointment.status == "scheduled"
    ).first()

    if conflict:
        return {
            "success": False,
            "message": "That time slot is already booked. Please choose another time.",
            "data": {}
        }

    appt = Appointment(
        user_phone=req.user_phone,
        user_name=req.user_name,
        purpose=req.purpose,
        start_time=time_obj
    )

    db.add(appt)
    db.commit()

    return {
        "success": True,
        "message": f"Your meeting is booked for {time_obj.strftime('%A %I:%M %p')}.",
        "data": {"id": appt.id}
    }

@app.post("/cancel")
def cancel(req: CancelRequest):
    db = SessionLocal()

    appt = db.query(Appointment).filter(
        Appointment.user_phone == req.user_phone,
        Appointment.status == "scheduled"
    ).first()

    if not appt:
        return {
            "success": False,
            "message": "You don’t have any active meetings to cancel.",
            "data": {}
        }

    appt.status = "cancelled"
    db.commit()

    return {
        "success": True,
        "message": "Your meeting has been cancelled successfully.",
        "data": {}
    }


@app.post("/reschedule")
def reschedule(req: RescheduleRequest):
    db = SessionLocal()

    appt = db.query(Appointment).filter(
        Appointment.user_phone == req.user_phone,
        Appointment.status == "scheduled"
    ).first()

    if not appt:
        return {
            "success": False,
            "message": "You don’t have any meeting to reschedule.",
            "data": {}
        }

    new_time = parser.parse(req.new_time)

    conflict = db.query(Appointment).filter(
        Appointment.start_time == new_time,
        Appointment.status == "scheduled"
    ).first()

    if conflict:
        return {
            "success": False,
            "message": "That new time is unavailable. Please choose another slot.",
            "data": {}
        }

    appt.start_time = new_time
    db.commit()

    return {
        "success": True,
        "message": f"Your meeting is now scheduled for {new_time.strftime('%A %I:%M %p')}.",
        "data": {}
    }

@app.get("/list")
def list_appts(user_phone: str):
    db = SessionLocal()

    appts = db.query(Appointment).filter(
        Appointment.user_phone == user_phone,
        Appointment.status == "scheduled"
    ).all()

    if not appts:
        return {
            "success": False,
            "message": "You have no upcoming meetings.",
            "data": []
        }

    data = [
        {
            "time": a.start_time.strftime("%A %I:%M %p"),
            "purpose": a.purpose
        }
        for a in appts
    ]

    return {
        "success": True,
        "message": f"You have {len(data)} upcoming meetings.",
        "data": data
    }






    
