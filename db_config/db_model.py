from sqlalchemy import Column, Integer, String, TIMESTAMP, Text
from datetime import datetime
from db_connection import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    user_phone = Column(String)
    user_name = Column(String)
    purpose = Column(Text)
    start_time = Column(TIMESTAMP)
    status = Column(String, default="scheduled")
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
