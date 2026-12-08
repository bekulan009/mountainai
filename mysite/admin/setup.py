from fastapi import FastAPI
from sqladmin import Admin
from mysite.database.db import engine
from mysite.admin.views import (
    UserAdmin,
    RegionAdmin,
    HazardZoneAdmin,
    WeatherSnapshotAdmin,
    IncidentHistoryAdmin,
    AlertAdmin,
    UserReportAdmin,
)


def setup_admin(app: FastAPI):
    admin = Admin(app, engine)
    admin.add_view(UserAdmin)
    admin.add_view(RegionAdmin)
    admin.add_view(HazardZoneAdmin)
    admin.add_view(WeatherSnapshotAdmin)
    admin.add_view(IncidentHistoryAdmin)
    admin.add_view(AlertAdmin)
    admin.add_view(UserReportAdmin)
