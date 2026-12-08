from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr
from mysite.database.models import UserRole, HazardType, RiskLevel, ReportStatus


class UserCreateSchema(BaseModel):
    username: str
    email: EmailStr
    password: str
    phone: Optional[str] = None
    role: UserRole = UserRole.tourist


class UserLoginSchema(BaseModel):
    username: str
    password: str


class UserSchema(BaseModel):
    id: int
    username: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole
    created_date: datetime

    class Config:
        from_attributes = True


class RegionCreateSchema(BaseModel):
    name: str
    oblast: str
    center_lat: float
    center_lon: float
    elevation_m: int = 1500


class RegionSchema(RegionCreateSchema):
    id: int

    class Config:
        from_attributes = True


class HazardZoneCreateSchema(BaseModel):
    region_id: int
    name: str
    hazard_type: HazardType
    lat: float
    lon: float
    radius_m: int = 500
    slope_deg: float = 25.0
    elevation_m: int = 2000
    base_risk: RiskLevel = RiskLevel.medium
    description: Optional[str] = None


class HazardZoneSchema(HazardZoneCreateSchema):
    id: int

    class Config:
        from_attributes = True


class WeatherCreateSchema(BaseModel):
    zone_id: int
    temperature_c: float
    precipitation_mm: float = 0.0
    snow_depth_cm: float = 0.0
    wind_speed_ms: float = 0.0


class WeatherSchema(WeatherCreateSchema):
    id: int
    recorded_at: datetime

    class Config:
        from_attributes = True


class IncidentCreateSchema(BaseModel):
    zone_id: int
    hazard_type: HazardType
    severity: RiskLevel = RiskLevel.medium
    summary: str


class IncidentSchema(IncidentCreateSchema):
    id: int
    occurred_at: datetime

    class Config:
        from_attributes = True


class AlertCreateSchema(BaseModel):
    zone_id: int
    risk_level: RiskLevel
    risk_score: float
    title: str
    message: str
    recommendation: Optional[str] = None
    is_active: bool = True


class AlertSchema(AlertCreateSchema):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserReportCreateSchema(BaseModel):
    user_id: Optional[int] = None
    zone_id: Optional[int] = None
    hazard_type: HazardType
    lat: float
    lon: float
    description: str


class UserReportSchema(UserReportCreateSchema):
    id: int
    status: ReportStatus
    created_at: datetime

    class Config:
        from_attributes = True
