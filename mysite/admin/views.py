from sqladmin import ModelView
from mysite.database.models import (
    User, Region, HazardZone, WeatherSnapshot, IncidentHistory, Alert, UserReport
)


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username, User.email, User.role, User.created_date]


class RegionAdmin(ModelView, model=Region):
    column_list = [Region.id, Region.name, Region.oblast, Region.elevation_m]


class HazardZoneAdmin(ModelView, model=HazardZone):
    column_list = [
        HazardZone.id, HazardZone.name, HazardZone.hazard_type,
        HazardZone.base_risk, HazardZone.slope_deg, HazardZone.elevation_m
    ]


class WeatherSnapshotAdmin(ModelView, model=WeatherSnapshot):
    column_list = [
        WeatherSnapshot.id, WeatherSnapshot.zone_id, WeatherSnapshot.temperature_c,
        WeatherSnapshot.precipitation_mm, WeatherSnapshot.snow_depth_cm, WeatherSnapshot.recorded_at
    ]


class IncidentHistoryAdmin(ModelView, model=IncidentHistory):
    column_list = [
        IncidentHistory.id, IncidentHistory.zone_id, IncidentHistory.hazard_type,
        IncidentHistory.severity, IncidentHistory.occurred_at
    ]


class AlertAdmin(ModelView, model=Alert):
    column_list = [
        Alert.id, Alert.zone_id, Alert.risk_level, Alert.risk_score,
        Alert.title, Alert.is_active, Alert.created_at
    ]


class UserReportAdmin(ModelView, model=UserReport):
    column_list = [
        UserReport.id, UserReport.user_id, UserReport.hazard_type,
        UserReport.status, UserReport.created_at
    ]
