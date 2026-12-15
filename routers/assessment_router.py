from fastapi import APIRouter, Depends, HTTPException
from models import AvaliacaoFisica, Usuario, Instrutor, ProblemaFisico
from schemas import AvaliacaoFisicaEntrada, ProblemaFisicoEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor

assessment_router = APIRouter(tags=["avaliacoes-fisicas"])

@assessment_router.get("/avaliacoes-fisicas")
async def ListarAvaliacoes(id_usuario: int | None = None, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)):

    consulta = session.query(AvaliacaoFisica)

    if isinstance(user, Usuario):
        consulta = consulta.filter(AvaliacaoFisica.id_usuario == user.id)

    elif id_usuario is not None:
        consulta = consulta.filter(AvaliacaoFisica.id_usuario == id_usuario)

    return consulta.order_by(AvaliacaoFisica.id.desc()).all()

@assessment_router.get("/avaliacoes-fisicas/{id}")
async def BuscarAvaliacao(id: int, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)):
    item = session.query(AvaliacaoFisica).filter(AvaliacaoFisica.id == id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Avaliação físcia não encontrada!")
    
    if isinstance(user, Usuario) and item.id_usuario != user.id:
        raise HTTPException(status_code=403, detail="Acesso negado!")
    
    return item

@assessment_router.post("/avaliacoes-fisicas", status_code=201)
async def CriarAvaliacao(dados: AvaliacaoFisicaEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    if not session.query(Usuario).filter(Usuario.id == dados.id_usuario).first():
        raise HTTPException(status_code=404, detail="Usuario não encontrado!")
    
    item = AvaliacaoFisica(**dados.model_dump())

    session.add(item); 
    session.commit(); 
    session.refresh(item)

    return item

@assessment_router.patch("/avaliacoes-fisicas/{id}")
async def AlterarAvaliacao(id: int, dados: AvaliacaoFisicaEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item = session.query(AvaliacaoFisica).filter(AvaliacaoFisica.id == id).first()

    if not item: raise HTTPException(status_code=404, detail="Avalia├º├úo f├¡sica n├úo encontrada!")

    for campo, valor in dados.model_dump(exclude_unset=True).items(): setattr(item, campo, valor)

    session.commit(); 
    session.refresh(item); 
    return item

@assessment_router.delete("/avaliacoes-fisicas/{id}")
async def ExcluirAvaliacao(id: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item = session.query(AvaliacaoFisica).filter(AvaliacaoFisica.id == id).first()

    if not item: 
         raise HTTPException(status_code=404, detail="Avaliação física não encontrada!")
    session.delete(item); session.commit(); return {"mensagem": "Avaliação excluída com sucesso!"}

@problema_fisico_router.post(
    "/avaliacoes-fisicas/{id_avaliacao}/problemas/{id_problema}",
    status_code=201
)
async def VincularProblema(
    id_avaliacao: int,
    id_problema: int,
    instrutor=Depends(VerificarTokenInstrutor),
    session=Depends(sessao)
):
    avaliacao = session.query(AvaliacaoFisica).filter(
        AvaliacaoFisica.id == id_avaliacao
    ).first()

    problema = session.query(ProblemaFisico).filter(
        ProblemaFisico.id == id_problema
    ).first()

    if not avaliacao or not problema:
        raise HTTPException(
            status_code=404,
            detail="Avaliação ou problema físico não encontrado!"
        )

    vinculo = session.query(AvaliacaoFisica_ProblemaFisico).filter_by(
        id_avaliacaofisica=id_avaliacao,
        id_problemafisico=id_problema
    ).first()

    if vinculo:
        raise HTTPException(
            status_code=409,
            detail="Problema já vinculado a esta avaliação!"
        )

    vinculo = AvaliacaoFisica_ProblemaFisico(
        id_avaliacaofisica=id_avaliacao,
        id_problemafisico=id_problema
    )

    session.add(vinculo)
    session.commit()
    session.refresh(vinculo)

    return vinculo

    @assessment_router.get("/avaliacoes-fisicas/{id}/completa")
async def BuscarAvaliacaoCompleta(
    id: int,
    user=Depends(VerificarTokenUsuarioOuInstrutor),
    session=Depends(sessao)
):
    avaliacao = session.query(AvaliacaoFisica).filter(
        AvaliacaoFisica.id == id
    ).first()

    if not avaliacao:
        raise HTTPException(
            status_code=404,
            detail="Avaliação física não encontrada!"
        )

    if isinstance(user, Usuario) and avaliacao.id_usuario != user.id:
        raise HTTPException(status_code=403, detail="Acesso negado!")

    problemas = session.query(ProblemaFisico).join(
        AvaliacaoFisica_ProblemaFisico,
        ProblemaFisico.id == AvaliacaoFisica_ProblemaFisico.id_problemafisico
    ).filter(
        AvaliacaoFisica_ProblemaFisico.id_avaliacaofisica == id
    ).all()

    return {
        "avaliacao": avaliacao,
        "problemas_fisicos": problemas
    }