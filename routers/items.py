from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.item import TimeEntry
from schemas.item import TimeEntryCreate, TimeEntryUpdate, TimeEntryResponse

router = APIRouter(prefix="/items", tags=["items"])


@router.post("/", response_model=TimeEntryResponse, status_code=status.HTTP_201_CREATED)
def create_item(item: TimeEntryCreate, db: Session = Depends(get_db)):
    db_item = TimeEntry(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.get("/", response_model=list[TimeEntryResponse])
def list_items(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    query = db.query(TimeEntry)
    if category:
        query = query.filter(TimeEntry.category == category)
    if start_date:
        query = query.filter(TimeEntry.start_time >= start_date)
    if end_date:
        query = query.filter(TimeEntry.start_time < end_date + timedelta(days=1))
    return query.order_by(TimeEntry.start_time.desc()).offset(skip).limit(limit).all()


@router.get("/{item_id}", response_model=TimeEntryResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(TimeEntry).filter(TimeEntry.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


@router.put("/{item_id}", response_model=TimeEntryResponse)
def update_item(item_id: int, item: TimeEntryUpdate, db: Session = Depends(get_db)):
    db_item = db.query(TimeEntry).filter(TimeEntry.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    for field, value in item.model_dump(exclude_unset=True).items():
        setattr(db_item, field, value)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(TimeEntry).filter(TimeEntry.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    db.delete(db_item)
    db.commit()
