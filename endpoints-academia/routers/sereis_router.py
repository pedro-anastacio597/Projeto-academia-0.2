from fastapi import HTTPException, Depends, APIRouter
from models import Treino_Exercicio, Series, Instrutor, Treino, Treino_Usuario, Usuario
from schemas import SeriesEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor
from verifications import VerificarSerie

series_router = APIRouter(tags=["series"])

@series_router.get("/seriess", status_code=200)
async def ListarSeries(session = Depends(sessao), usuario = Depends(VerificarTokenUsuarioOuInstrutor)):
    series = session.query(Series).all()

    return series


@series_router.post("/series/{dados.id_treino_exercicio}", status_code=200)
async def CriarSeries(dados: SeriesEntrada, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino_exercicio = session.query(Treino_Exercicio).filter(Treino_Exercicio.id == dados.id_treino_exercicio).first()

    if not treino_exercicio:
        raise HTTPException(status_code=400, detail="Treino não encontrado")

    serie_existente = session.query(Series).filter(
    Series.numero == dados.numero,
    Series.id_treino_exercicio == dados.id_treino_exercicio).first()

    if serie_existente:
        raise HTTPException(status_code=409, detail="Já existe uma série com esse número neste exercício do treino!")

    serie = Series(numero= dados.numero, peso= dados.peso, id_treino_exercicio= dados.id_treino_exercicio)

    session.add(serie)
    session.commit()
    session.refresh(serie)

    return serie

@series_router.patch("/series/{id_serie}/peso", status_code=200)
async def AlterarPeso(id_serie: int, peso: int, user = Depends(VerificarTokenInstrutor), session =Depends(sessao)):
    serie = VerificarSerie(id_serie, session)

    if not serie:
        raise HTTPException(status_code=400, detail="Serie não encotrada!")


    u = session.query(Usuario).join(Treino_Usuario, Usuario.id == Treino_Usuario.id_usuario).join(Treino, Treino_Usuario.id_treino == Treino.id).join(Treino_Exercicio, Treino.id == Treino_Exercicio.id_treino).join(Series, Series.id_treino_exercicio == Treino_Exercicio.id).filter(Series.id == id_serie).first()

    if isinstance(user, Usuario):
        if user.id != u.id:
            raise HTTPException(status_code=400, detail="Acesso negado")

    serie.peso = peso

    session.commit()
    session.refresh(serie)

    return serie

@series_router.delete("/series/{id}", status_code=200)
async def Excluirserie(id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    serie = VerificarSerie(id, session)

    if not serie:
        raise HTTPException(status_code=400, detail="Serie não encontrada!")

    series = session.query(Series).filter(Series.id_treino_exercicio == serie.id_treino_exercicio).all()

    for s in series:
        if s.numero > serie.numero:
            s.numero -= 1

    session.delete(serie)
    session.commit()

    return{"Serie excluída com sucesso!"}