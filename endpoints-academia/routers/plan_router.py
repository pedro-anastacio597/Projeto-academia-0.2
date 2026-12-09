from fastapi import HTTPException, Depends, APIRouter
from dependecis import sessao
from models import Plano
from schemas import PlanoEntrada

plan_router = APIRouter(tags=["plan"])
