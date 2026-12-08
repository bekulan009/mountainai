from fastapi import HTTPException
from sqlalchemy.orm import Session


def get_or_404(db: Session, model, item_id: int, label: str = "Record"):
    """Fetch a row by primary key or raise 404."""
    obj = db.query(model).filter(model.id == item_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail=f"{label} not found")
    return obj


def create_item(db: Session, model, payload):
    obj = model(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_item(db: Session, model, item_id: int, payload, label: str = "Record"):
    obj = get_or_404(db, model, item_id, label)
    for key, value in payload.model_dump().items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return {"message": "Updated"}


def delete_item(db: Session, model, item_id: int, label: str = "Record"):
    obj = get_or_404(db, model, item_id, label)
    db.delete(obj)
    db.commit()
    return {"message": "Deleted"}
