from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date
from dependecis import sessao
from models import Presenca, Instrutor, Usuario
from schemas import AttendanceCreate, AttendanceResponse
from dependecis import VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor, VerificarTokenUsuario
from verifications import VerificarUsuario

attendance_router = APIRouter(
    tags=["Attendance"]
)

@attendance_router.get("/attendance", status_code=200)
async def ListarPresencas(instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    presencas = session.query(Presenca).al()

    return presencas

@attendance_router.get("/attendance/{id_usuario}", status_code=200)
async def BuscarPresencas(id_usuario: int, usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    usuario = (id_usuario, session)

    if not usuario:
        raise HTTPException(status_code=400, detail="Usuario não encontrado!")

    presencas = session.query(Presenca).filter(Presenca.id_usuario == usuario.id).all()

    return presencas

@attendance_router.post("/attendance", response_model=AttendanceResponse)
def create_attendance(
    attendance: AttendanceCreate,
    db: Session = Depends(sessao),
    usariio: Usuario = Depends(VerificarTokenUsuario)
):
    # Verifica se já existe presença do aluno hoje
    attendance_date = attendance.attendance_date or datetime.now()

    existing_attendance = db.query(Presenca).filter(
        Presenca.user_id == attendance.user_id,
        Presenca.attendance_date >= attendance_date.replace(
            hour=0, minute=0, second=0, microsecond=0
        ),
        Presenca.attendance_date < attendance_date.replace(
            hour=0, minute=0, second=0, microsecond=0
        ).replace(day=attendance_date.day) + __import__("datetime").timedelta(days=1)
    ).first()

    if existing_attendance:
        raise HTTPException(
            status_code=400,
            detail="Attendance already registered for this day."
        )

    new_attendance = Presenca(
        user_id=attendance.user_id,
        attendance_date=attendance_date
    )

    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)

    return new_attendance