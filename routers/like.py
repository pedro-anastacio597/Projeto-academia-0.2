from fastapi import HTTPException, Depends, APIRouter
from models import Curtida, Usuario, Instrutor
from dependecis import VerificarTokenUsuarioOuInstrutor, sessao
from verifications import VerificarCurtida, VerificarComentario

like_router = APIRouter(tags=["like"])

@like_router.get("/like", status_code=200)
async def ListarCurtidas(session = Depends(sessao), usuario = Depends(VerificarTokenUsuarioOuInstrutor)):
    curtidas = session.query(Curtida).all()

    return curtidas

@like_router.get("/like/{usuario}", status_code=200)
async def Buscarcurtidas(usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    if isinstance(usuario, Usuario):
        curtidas = session.query(Curtida).filter(Curtida.id_usuario == usuario.id).all()

    elif isinstance(usuario, Instrutor):
        curtidas = session.query(Curtida).filter(Curtida.id_instrutor == usuario.id).all()

    return curtidas

@like_router.post("/like", status_code=200)
async def Curtir(id_comentario: int, usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    comentario = VerificarComentario(id_comentario, session)

    if not comentario:
        raise HTTPException(status_code=400, detail="Comentario não encontrado!")

    if isinstance(usuario, Usuario):
        curtida = session.query(Curtida).filter(Curtida.id_comentario == id_comentario, Curtida.id_usuario == usuario.id).first()

        if curtida:
            raise HTTPException(status_code=400, detail="Você já curtiu esse comentário!")

        newcurtida = Curtida(id_comentario=id_comentario, id_usuario= usuario.id)

    elif isinstance(usuario, Instrutor):
        curtida = session.query(Curtida).filter(Curtida.id_comentario == id_comentario, Curtida.id_instrutor == usuario.id).first()

        if curtida:
            raise HTTPException(status_code=400, detail="Você já curtiu esse comentário!")

        newcurtida = Curtida(id_comentario=id_comentario, id_instrutor= usuario.id)

    session.add(newcurtida)
    session.commit()
    session.refresh(newcurtida)

    return newcurtida

@like_router.delete("/like/{id}/excluircurtida", status_code=200)
async def Descurtir(id: int, usuario = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    curtida = VerificarCurtida(id, session)

    print("ID recebido:", id)
    print("Curtida encontrada:", curtida)
    print("ID do usuário autenticado:", getattr(usuario, "id", None))
    print("ID do usuário na curtida:", curtida.id_usuario if curtida else None)
    print("ID do instrutor na curtida:", curtida.id_instrutor if curtida else None)

    if not curtida:
        raise HTTPException(status_code=404, detail="Curtida não encontrada!")

    elif isinstance(usuario, Usuario):
        if curtida.id_usuario != usuario.id:
            raise HTTPException(status_code=404, detail="Curtida não encontrada!")

    elif isinstance(usuario, Instrutor):
        if curtida.id_instrutor != usuario.id:
            raise HTTPException(status_code=404, detail="Curtida não encontrada!")

    session.delete(curtida)
    session.commit()

    return {"Curtida removida com sucesso!"}