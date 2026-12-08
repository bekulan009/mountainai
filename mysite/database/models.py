from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey, Integer, String, Text
)
from sqlalchemy.orm import relationship
from mysite.database.db import Base


class UserRole(str, PyEnum):
    tourist = "tourist"
    resident = "resident"
    rescuer = "rescuer"
    admin = "admin"


class HazardType(str, PyEnum):
    mudflow = "mudflow"        # сел
    landslide = "landslide"    # жер көчкү
    avalanche = "avalanche"    # кар көчкү


class RiskLevel(str, PyEnum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class ReportStatus(str, PyEnum):
    pending = "pending"
    verified = "verified"
    rejected = "rejected"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    phone = Column(String(32), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.tourist, nullable=False)
    created_date = Column(DateTime, default=datetime.utcnow)

    tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("UserReport", back_populates="user", cascade="all, delete-orphan")

    def __str__(self):
        return self.username


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String(512), nullable=False)
    created_date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="tokens")


class Region(Base):
    __tablename__ = "regions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), unique=True, nullable=False)
    oblast = Column(String(120), nullable=False)
    center_lat = Column(Float, nullable=False)
    center_lon = Column(Float, nullable=False)
    elevation_m = Column(Integer, default=1500)

    zones = relationship("HazardZone", back_populates="region", cascade="all, delete-orphan")

    def __str__(self):
        return f"{self.name} ({self.oblast})"


class HazardZone(Base):
    __tablename__ = "hazard_zones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=False)
    name = Column(String(150), nullable=False)
    hazard_type = Column(Enum(HazardType), nullable=False)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    radius_m = Column(Integer, default=500)
    slope_deg = Column(Float, default=25.0)
    elevation_m = Column(Integer, default=2000)
    base_risk = Column(Enum(RiskLevel), default=RiskLevel.medium, nullable=False)
    description = Column(Text, nullable=True)

    region = relationship("Region", back_populates="zones")
    weather_logs = relationship("WeatherSnapshot", back_populates="zone", cascade="all, delete-orphan")
    incidents = relationship("IncidentHistory", back_populates="zone", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="zone", cascade="all, delete-orphan")
    reports = relationship("UserReport", back_populates="zone")

    def __str__(self):
        return self.name


class WeatherSnapshot(Base):
    __tablename__ = "weather_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    zone_id = Column(Integer, ForeignKey("hazard_zones.id"), nullable=False)
    temperature_c = Column(Float, nullable=False)
    precipitation_mm = Column(Float, default=0.0)
    snow_depth_cm = Column(Float, default=0.0)
    wind_speed_ms = Column(Float, default=0.0)
    recorded_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("HazardZone", back_populates="weather_logs")


class IncidentHistory(Base):
    __tablename__ = "incident_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    zone_id = Column(Integer, ForeignKey("hazard_zones.id"), nullable=False)
    hazard_type = Column(Enum(HazardType), nullable=False)
    severity = Column(Enum(RiskLevel), default=RiskLevel.medium, nullable=False)
    occurred_at = Column(DateTime, default=datetime.utcnow)
    summary = Column(Text, nullable=False)

    zone = relationship("HazardZone", back_populates="incidents")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    zone_id = Column(Integer, ForeignKey("hazard_zones.id"), nullable=False)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    risk_score = Column(Float, nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("HazardZone", back_populates="alerts")


class UserReport(Base):
    __tablename__ = "user_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    zone_id = Column(Integer, ForeignKey("hazard_zones.id"), nullable=True)
    hazard_type = Column(Enum(HazardType), nullable=False)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(ReportStatus), default=ReportStatus.pending, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reports")
    zone = relationship("HazardZone", back_populates="reports")
