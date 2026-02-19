import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, TIMESTAMP, Text
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime
from dateutil import parser

# 1. DATABASE SETUP (Render uses DATABASE_URL)
DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:5455@localhost:5455/VP_DEMO_latest")
if DB_URL.startswith("postgres://"):
    DB_URL = DB_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DB_URL)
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

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# 2. LOGIC FUNCTIONS (Formatted for Voice AI)
def logic_create(phone, name, purpose, time_str):
    db = SessionLocal()
    try:
        dt = parser.parse(time_str)
        conflict = db.query(Appointment).filter(Appointment.start_time == dt, Appointment.status == "scheduled").first()
        if conflict:
            return "That time slot is already taken. Please pick another time."
        
        new_appt = Appointment(user_phone=phone, user_name=name, purpose=purpose, start_time=dt)
        db.add(new_appt)
        db.commit()
        return f"Great! {name}, I've scheduled your meeting about {purpose} for {dt.strftime('%A at %I:%M %p')}."
    except:
        return "I had trouble understanding that date. Could you repeat it?"
    finally:
        db.close()

def logic_cancel(phone):
    db = SessionLocal()
    appt = db.query(Appointment).filter(Appointment.user_phone == phone, Appointment.status == "scheduled").first()
    if not appt: return "I couldn't find any active meetings for that phone number."
    appt.status = "cancelled"
    db.commit()
    db.close()
    return "Your meeting has been successfully cancelled."

def logic_list(phone):
    db = SessionLocal()
    appts = db.query(Appointment).filter(Appointment.user_phone == phone, Appointment.status == "scheduled").all()
    db.close()
    if not appts: return "You have no upcoming meetings."
    details = ", ".join([f"{a.purpose} on {a.start_time.strftime('%A at %I:%M %p')}" for a in appts])
    return f"You have the following meetings: {details}."

# 3. VAPI WEBHOOK (The Bridge)
@app.post("/vapi/webhook")
async def vapi_webhook(request: Request):
    payload = await request.json()
    
    if payload.get("message", {}).get("type") == "tool-calls":
        tool_call = payload["message"]["toolCalls"][0]
        func_name = tool_call["function"]["name"]
        args = tool_call["function"]["arguments"]
        
        res = ""
        if func_name == "createAppointment":
            res = logic_create(args.get("user_phone"), args.get("user_name"), args.get("purpose"), args.get("start_time"))
        elif func_name == "cancelAppointment":
            res = logic_cancel(args.get("user_phone"))
        elif func_name == "listAppointments":
            res = logic_list(args.get("user_phone"))

        return {"results": [{"toolCallId": tool_call["id"], "result": res}]}
    
    return {"status": "ok"}