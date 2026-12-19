from collections import defaultdict
from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.item import TimeEntry

router = APIRouter(prefix="/reports", tags=["reports"])


def _minutes(e: TimeEntry) -> int:
    if e.duration_minutes is not None:
        return e.duration_minutes
    if e.end_time and e.start_time:
        return max(0, round((e.end_time - e.start_time).total_seconds() / 60))
    return 0


@router.get("/summary")
def summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    q = db.query(TimeEntry)
    if start_date:
        q = q.filter(TimeEntry.start_time >= start_date)
    if end_date:
        q = q.filter(TimeEntry.start_time < end_date + timedelta(days=1))
    entries = q.all()

    by_cat = defaultdict(lambda: {"minutes": 0, "count": 0})
    by_day = defaultdict(int)
    total = 0
    for e in entries:
        m = _minutes(e)
        total += m
        cat = e.category or "sem categoria"
        by_cat[cat]["minutes"] += m
        by_cat[cat]["count"] += 1
        by_day[e.start_time.date().isoformat()] += m

    categories = sorted(
        ({"category": c, **v, "pct": round(100 * v["minutes"] / total, 1) if total else 0} for c, v in by_cat.items()),
        key=lambda x: -x["minutes"],
    )
    days = [{"day": d, "minutes": m} for d, m in sorted(by_day.items())]
    return {
        "total_entries": len(entries),
        "total_minutes": total,
        "avg_minutes": round(total / len(entries), 1) if entries else 0,
        "no_duration": sum(1 for e in entries if _minutes(e) == 0),
        "by_category": categories,
        "by_day": days,
    }
