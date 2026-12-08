from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import Region
from mysite.database.schema import RegionSchema, RegionCreateSchema
from mysite.api.crud_helpers import get_or_404, create_item, update_item, delete_item

region_router = APIRouter(prefix="/region", tags=["Region"])


@region_router.post("/", response_model=RegionSchema)
async def create_region(region: RegionCreateSchema, db: Session = Depends(get_db)):
    return create_item(db, Region, region)


@region_router.get("/", response_model=List[RegionSchema])
async def list_regions(db: Session = Depends(get_db)):
    return db.query(Region).all()


@region_router.get("/{region_id}", response_model=RegionSchema)
async def detail_region(region_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Region, region_id, "Region")


@region_router.put("/{region_id}", response_model=dict)
async def update_region(region_id: int, region: RegionCreateSchema, db: Session = Depends(get_db)):
    return update_item(db, Region, region_id, region, "Region")


@region_router.delete("/{region_id}", response_model=dict)
async def delete_region(region_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Region, region_id, "Region")
