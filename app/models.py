from sqlalchemy import Column, Integer, String
from app.database import Base


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    doctorId = Column(String, unique=True, nullable=False, index=True)
    specialization = Column(String, nullable=False)
    maxDailyPatients = Column(Integer, nullable=False)
    currentAppointments = Column(Integer, default=0)
