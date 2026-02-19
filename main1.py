import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, TIMESTAMP, Text
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime
from dateutil import parser
from dotenv import load_dotenv

# Use your existing validator models
from validator import CreateRequest, CancelRequest, RescheduleRequest 

load_dotenv()

# --- DATABASE SETUP ---
DATABASE_URL = os.getenv("DATABASE_URL")

# Render/Heroku fix: SQLAlchemy requires 'postgresql://' not 'postgres://'
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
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

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- LOGIC FUNCTIONS (Returns strings for the Voice AI to speak) ---

def logic_create(user_phone, user_name, purpose, start_time_str):
    db = SessionLocal()
    try:
        try:
            time_obj = parser.parse(start_time_str)
        except:
            return "I'm sorry, I couldn't understand that date format. Could you please say it again?"

        conflict = db.query(Appointment).filter(
            Appointment.start_time == time_obj,
            Appointment.status == "scheduled"
        ).first()

        if conflict:
            return "That time slot is already booked. Please choose another time."

        appt = Appointment(
            user_phone=user_phone,
            user_name=user_name,
            purpose=purpose,
            start_time=time_obj
        )
        db.add(appt)
        db.commit()
        return f"Successfully booked! {user_name}, your meeting for {purpose} is set for {time_obj.strftime('%A at %I:%M %p')}."
    finally:
        db.close()

def logic_cancel(user_phone):
    db = SessionLocal()
    try:
        appt = db.query(Appointment).filter(
            Appointment.user_phone == user_phone,
            Appointment.status == "scheduled"
        ).first()

        if not appt:
            return "I couldn't find any active meetings for that phone number."

        appt.status = "cancelled"
        db.commit()
        return "I have successfully cancelled your meeting."
    finally:
        db.close()

def logic_reschedule(user_phone, new_time_str):
    db = SessionLocal()
    try:
        appt = db.query(Appointment).filter(
            Appointment.user_phone == user_phone,
            Appointment.status == "scheduled"
        ).first()

        if not appt:
            return "I couldn't find an existing meeting to reschedule."

        try:
            new_time = parser.parse(new_time_str)
        except:
            return "I didn't quite catch the new time. Could you repeat that?"

        conflict = db.query(Appointment).filter(
            Appointment.start_time == new_time,
            Appointment.status == "scheduled"
        ).first()

        if conflict:
            return "The new time slot you requested is already taken."

        appt.start_time = new_time
        db.commit()
        return f"Done! Your meeting has been moved to {new_time.strftime('%A at %I:%M %p')}."
    finally:
        db.close()

def logic_list(user_phone):
    db = SessionLocal()
    try:
        appts = db.query(Appointment).filter(
            Appointment.user_phone == user_phone,
            Appointment.status == "scheduled"
        ).all()

        if not appts:
            return "You don't have any upcoming meetings."
        
        details = ", ".join([f"{a.purpose} on {a.start_time.strftime('%A at %I:%M %p')}" for a in appts])
        return f"You have the following meetings: {details}."
    finally:
        db.close()

# --- REST ENDPOINTS (For Website UI) ---

@app.post("/create")
def create(req: CreateRequest):
    result = logic_create(req.user_phone, req.user_name, req.purpose, req.start_time)
    return {"message": result}

@app.post("/cancel")
def cancel(req: CancelRequest):
    result = logic_cancel(req.user_phone)
    return {"message": result}

@app.post("/reschedule")
def reschedule(req: RescheduleRequest):
    result = logic_reschedule(req.user_phone, req.new_time)
    return {"message": result}

@app.get("/list")
def list_appts(user_phone: str):
    result = logic_list(user_phone)
    return {"message": result}

# --- VAPI WEBHOOK HANDLER (For Voice Interaction) ---

@app.post("/vapi/webhook")
async def vapi_webhook(request: Request):
    payload = await request.json()
    
    # Process tool calls from Vapi
    if payload.get("message", {}).get("type") == "tool-calls":
        tool_call = payload["message"]["toolCalls"][0]
        function_name = tool_call["function"]["name"]
        args = tool_call["function"]["arguments"]
        
        response_text = "I'm sorry, I'm having trouble accessing my database right now."

        if function_name == "createAppointment":
            response_text = logic_create(args.get("user_phone"), args.get("user_name"), args.get("purpose"), args.get("start_time"))
        elif function_name == "cancelAppointment":
            response_text = logic_cancel(args.get("user_phone"))
        elif function_name == "rescheduleAppointment":
            response_text = logic_reschedule(args.get("user_phone"), args.get("new_time"))
        elif function_name == "listAppointments":
            response_text = logic_list(args.get("user_phone"))

        return {
            "results": [
                {
                    "toolCallId": tool_call["id"],
                    "result": response_text
                }
            ]
        }
    
    return {"status": "ok"}