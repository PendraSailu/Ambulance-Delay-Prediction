from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime
from datetime import datetime
from .database import Base


class Hospital(Base):
    __tablename__ = "hospitals"

    hospital_id = Column(Integer, primary_key=True)
    name = Column(String)
    lat = Column(Float)
    lon = Column(Float)
    emergency_available = Column(Boolean, default=True)
    hospital_type = Column(String, default="Unknown")
    last_updated = Column(DateTime, default=datetime.utcnow)


class PredictionLog(Base):
    __tablename__ = "prediction_logs"

    request_id = Column(String, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    pickup_lat = Column(Float)
    pickup_lon = Column(Float)
    hour = Column(Integer)
    is_weekend = Column(Integer)

    distance_km = Column(Float)
    traffic_level = Column(Integer)

    predicted_delay = Column(Float)
    eta_minutes = Column(Float)

    recommended_hospital_id = Column(Integer)
    model_version = Column(String)


class HospitalRanking(Base):
    __tablename__ = "hospital_rankings"

    id = Column(Integer, primary_key=True)
    request_id = Column(String)

    hospital_id = Column(Integer)
    distance_km = Column(Float)
    predicted_delay = Column(Float)
    eta_minutes = Column(Float)
    traffic_level = Column(Integer)
    rank = Column(Integer)
