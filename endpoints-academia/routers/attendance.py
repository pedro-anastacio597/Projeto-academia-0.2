from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date

from database import get_db
from models.attendance import Attendance
from schemas.attendance import AttendanceCreate, AttendanceResponse

attendance_router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)


@attendance_router.post("/", response_model=AttendanceResponse)
def create_attendance(
    attendance: AttendanceCreate,
    db: Session = Depends(get_db)
):
    # Verifica se já existe presença do aluno hoje
    attendance_date = attendance.attendance_date or datetime.now()

    existing_attendance = db.query(Attendance).filter(
        Attendance.user_id == attendance.user_id,
        Attendance.attendance_date >= attendance_date.replace(
            hour=0, minute=0, second=0, microsecond=0
        ),
        Attendance.attendance_date < attendance_date.replace(
            hour=0, minute=0, second=0, microsecond=0
        ).replace(day=attendance_date.day) + __import__("datetime").timedelta(days=1)
    ).first()

    if existing_attendance:
        raise HTTPException(
            status_code=400,
            detail="Attendance already registered for this day."
        )

    new_attendance = Attendance(
        user_id=attendance.user_id,
        attendance_date=attendance_date
    )

    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)

    return new_attendance