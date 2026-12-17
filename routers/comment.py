from fastapi import HTTPException, Depends, APIRouter
from models import Comentario, Instrutor
from schemas import ComentarioEntrada
from dependecis import VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor, sessao
from verifications import VerificarComentario
from datetime import datetime

comment_router = APIRouter(tags=["comment"])

@comment_router.get("/comment", status_code=200)
async def ListarComentarios(session = Depends(sessao), usuario = Depends(VerificarTokenUsuarioOuInstrutor)):
    comentarios = session.query(Comentario).all()

    return comentarios

@comment_router.post("/comment", status_code=200)
async def CriarComentario(dados: ComentarioEntrada, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    data = datetime.now()
    dataformatada = data.replace(second=0, microsecond=0)

    comentario = Comentario(texto= dados.texto, id_instrutor= instrutor.id, data_criacao=dataformatada)

    session.add(comentario)
    session.commit()
    session.refresh(comentario)

    return comentario

@comment_router.patch("/comment/{id}", status_code=200)
async def AlterarComentario(id: int, texto: str, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):

    comentario = VerificarComentario(id, session)

    if not comentario:
        raise HTTPException(status_code=400, detail="Comentario não encontrado!")

    elif comentario.id_instrutor != instrutor.id:
        raise HTTPException(status_code=400,detail="Acesso negado!")

    elif not texto:
        raise HTTPException(status_code=400, detail="Envie um comentário!")

    comentario.texto = texto
    session.commit()
    session.refresh(comentario)

    return comentario

@comment_router.delete("/comment/{id}/excluircomentario", status_code=200)
async def Excluicomentario(id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    comentario = VerificarComentario(id, session)

    if not comentario:
        raise HTTPException(status_code=400, detail="Comentario não encontrado!")

    elif comentario.id_instrutor !=instrutor.id and not instrutor.administrador:
        raise HTTPException(status_code=400, detail="Acesso negado!")

    session.delete(comentario)
    session.commit()

    return{"Comentário deletado com sucesso!"}