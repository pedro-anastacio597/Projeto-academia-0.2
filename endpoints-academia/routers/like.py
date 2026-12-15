from fastapi import HTTPException, Depends, APIRouter
from models import Curtida, Usuario, Instrutor
from schemas import CurtidaEntrada
from dependecis import VerificarInstrutor, VerificarTokenUsuarioOuInstrutor, sessao
from verifications import VerificarCurtida, VerificarComentario

like_router = APIRouter(tags=["like"])

@like_router.get("/like", status_code=200)
async def ListarCurtidas(session = Depends(sessao), usuario = Depends(VerificarTokenUsuarioOuInstrutor)):
    curtidas = session.query(Curtida).all()

    return curtidas

@like_router.get("/like/{usuario}", status_code=200)
async def Buscarcurtidas(usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    if isinstance(usuario, Usuario):
        curtidas = session.query(Usuario).filter(Curtida.id_usuario == usuario.id).all()

    elif isinstance(usuario, Instrutor):
        curtidas = session.query(Instrutor).filter(Curtida.id_instrutor == usuario.id).all()

    return curtidas

@like_router.post("/like", status_code=200)
async def Curtir(dados: CurtidaEntrada, usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    comentario = VerificarComentario(dados.id_comentario, session)
     

    if isinstance(usuario, Usuario):
        curtida = VerificarCurtida(usuario.id, session)

    elif isinstance(usuario, Instrutor):
        curtida = VerificarCurtida(usuario.id, session)

    elif curtida:
        raise HTTPException(status_code=400, detail="curtida já existe")

    elif not comentario:
        raise HTTPException(status_code=400, detail="Comentario não encontrado!")

    elif isinstance(usuario, Usuario):
        newcurtida = Curtida(dados, id_usuario= usuario.id)

    elif isinstance(usuario, Instrutor):
        newcurtida = Curtida(dados, id_instrutor= usuario.id)

    session.add(newcurtida)
    session.commit()
    session.refresh(newcurtida)

    return curtida

@like_router.delete("/like/{id}/excluircurtida", status_code=200)
async def Descurtir(id: int, usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    curtida = VerificarCurtida(id, session)

    if not curtida:
        raise HTTPException("Curtida não encontrada!")

    elif isinstance(usuario, Usuario):
        if curtida.id_usuario != usuario.id:
            raise HTTPException("Curtida não encontrada!")

    elif isinstance(usuario, Instrutor):
        if curtida.id_instrutor != usuario.id:
            raise HTTPException(status_code=400, detail="Curtida não encontrada!")

    session.delete(curtida)
    session.commit()

    return {"Curtida removida com sucesso!"}