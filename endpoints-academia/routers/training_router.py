from fastapi import HTTPException, APIRouter, Depends
from models import Treino, Instrutor, Usuario, Treino_Exercicio, Treino_Usuario, Series, Exercicio
from schemas import TreinoEntrada, AlterarTreino, TreinoCompletoEntrada, ExercicioTreinoEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor
from verifications import VerificarExercicio, VerificarTreino, VerificarTreinoExercicio, VerificarUsuario

training_router = APIRouter(tags=["trainings"])


@training_router.get("/training", status_code=200)
async def listar_treinos(session=Depends(sessao), instrutor: Instrutor = Depends(VerificarTokenInstrutor)):
    treinos = session.query(Treino).all()

    novostreinos = []

    for t in treinos:
        exerciciotreino = session.query(Treino_Exercicio).filter(Treino_Exercicio.id_treino == t.id).all()

        novosexercicios = []

        for e in exerciciotreino:
            exercicio = VerificarExercicio(e.id_exercicio, session)

            series = session.query(Series).filter(
                Series.id_treino_exercicio == e.id
            ).all()

            novosexercicios.append({
                "treino_exercicio": e,
                "exercicio": exercicio,
                "series": series
            })

        novostreinos.append({
            "treino": t,
            "exercicios": novosexercicios
        })

    return [
        {
            "treino": {
                "id": item["treino"].id,
                "nome": item["treino"].nome,
                "objetivo": item["treino"].objetivo,
                "descricao": item["treino"].descricao,
                "padrao": item["treino"].padrao
            },
            "exercicios": [
                {
                    "treino_exercicio": {
                        "id": ex["treino_exercicio"].id,
                        "id_treino": ex["treino_exercicio"].id_treino,
                        "id_exercicio": ex["treino_exercicio"].id_exercicio
                    },
                    "exercicio": {
                        "id": ex["exercicio"].id,
                        "nome": ex["exercicio"].nome,
                        "grupo": ex["exercicio"].grupo,
                        "imagem": ex["exercicio"].imagem,
                        "video": ex["exercicio"].video
                    },
                    "series": [
                        {
                            "id": s.id,
                            "numero": s.numero,
                            "peso": s.peso
                        }
                        for s in ex["series"]
                    ]
                }
                for ex in item["exercicios"]
            ]
        }
        for item in novostreinos
    ]


@training_router.get("/training/usuer/{id_usuario}", status_code=200)
async def BuscarTreino(id_usuario, user = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    if isinstance(user, Usuario):
         if user.id != id_usuario:
              raise HTTPException(status_code=404, detail="Acesso negado!")


    treinos = (session.query(Treino).join(Treino_Usuario, Treino_Usuario.id_treino == Treino.id).filter(Treino_Usuario.id_usuario == id_usuario).all())

    novostreinos = []

    for t in treinos:
        exerciciotreino = session.query(Treino_Exercicio).filter(Treino_Exercicio.id_treino == t.id).all()

        novosexercicios = []

        for e in exerciciotreino:
            exercicio = VerificarExercicio(e.id_exercicio, session)

            series = session.query(Series).filter(Series.id_treino_exercicio == e.id).all()

            novosexercicios.append({
                "treino_exercicio": e,
                "exercicio": exercicio,
                "series": series
            })
 
        novostreinos.append({
            "treino": t,
            "exercicios": novosexercicios
        })

    return [
        {
            "treino": {
                "id": item["treino"].id,
                "nome": item["treino"].nome,
                "objetivo": item["treino"].objetivo,
                "descricao": item["treino"].descricao,
                "padrao": item["treino"].padrao
            },
            "exercicios": [
                {
                    "treino_exercicio": {
                        "id": ex["treino_exercicio"].id,
                        "id_treino": ex["treino_exercicio"].id_treino,
                        "id_exercicio": ex["treino_exercicio"].id_exercicio
                    },
                    "exercicio": {
                        "id": ex["exercicio"].id,
                        "nome": ex["exercicio"].nome,
                        "grupo": ex["exercicio"].grupo,
                        "imagem": ex["exercicio"].imagem,
                        "video": ex["exercicio"].video
                    },
                    "series": [
                        {
                            "id": s.id,
                            "numero": s.numero,
                            "peso": s.peso
                        }
                        for s in ex["series"]
                    ]
                }
                for ex in item["exercicios"]
            ]
        }
        for item in novostreinos
    ]

@training_router.post("/treino/completo", status_code=200)
async def CriarTreinoPadrão(dados: TreinoCompletoEntrada, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    try:
        treino = Treino(
            nome=dados.nome,
            objetivo=dados.objetivo,
            descricao=dados.descricao,
            padrao=True
        )

        session.add(treino)
        session.flush()

        novosexercicios = []

        for exercicios_dados in dados.exercicios:
            exercicio = VerificarExercicio(exercicios_dados.id_exercicio, session)

            if not exercicio:
                raise HTTPException(status_code=400, detail="Excercicio não encontrado!")

            newexercicio = Exercicio(nome=exercicio.nome, grupo=exercicio.grupo, imagem=exercicio.imagem, video=exercicio.video)

            session.add(newexercicio)
            session.flush()

            treino_exercicio = Treino_Exercicio(id_treino= treino.id, id_exercicio= newexercicio.id)

            session.add(treino_exercicio)
            session.flush()

            novasseries = []

            for serie_dados in exercicios_dados.series:
                 
                series = Series(numero= serie_dados.numero, id_treino_exercicio=treino_exercicio.id, peso= serie_dados.peso)

                session.add(series)
                session.flush()

                novasseries.append(series)
            novosexercicios.append({
                "exercicio": newexercicio,
                "series": novasseries
            })

        session.commit()

        return {
            "treino": {
                "id": treino.id,
                "nome": treino.nome,
                "objetivo": treino.objetivo,
                "descricao": treino.descricao,
                "padrao": treino.padrao
            },
            "exercicios": [
                {
                    "exercicio": {
                        "id": item["exercicio"].id,
                        "nome": item["exercicio"].nome,
                        "grupo": item["exercicio"].grupo,
                        "imagem": item["exercicio"].imagem,
                        "video": item["exercicio"].video
                    },
                    "series": [
                        {
                            "id": serie.id,
                            "numero": serie.numero,
                            "peso": serie.peso
                        }
                        for serie in item["series"]
                    ]
                }
                for item in novosexercicios
            ]
        }

    except Exception:
        session.rollback()
        raise

@training_router.post("/treino/personalizado/{id_usuario}", status_code=200)
async def CriarTreinoPersonalizado(id_usuario, dados: TreinoCompletoEntrada, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    try:
        treino = Treino(
            nome=dados.nome,
            objetivo=dados.objetivo,
            descricao=dados.descricao,
            padrao=False
        )

        session.add(treino)
        session.flush()

        novosexercicios = []

        for exercicios_dados in dados.exercicios:
            exercicio = VerificarExercicio(exercicios_dados.id_exercicio, session)

            if not exercicio:
                raise HTTPException(status_code=400, detail="Excercicio não encontrado!")

            treino_exercicio = Treino_Exercicio(id_treino= treino.id, id_exercicio= exercicio.id)

            session.add(treino_exercicio)
            session.flush()

            novasseries = []

            for serie_dados in exercicios_dados.series:
                
                serie = Series(numero= serie_dados.numero, id_treino_exercicio=treino_exercicio.id, peso=serie_dados.peso)

                session.add(serie)

                novasseries.append(serie)
            novosexercicios.append({
                "exercicio": exercicio,
                "series": novasseries
            })

        usuario = VerificarUsuario(id_usuario, session)

        treinoaluno = Treino_Usuario(treino.id, usuario.id)
        session.add(treinoaluno)
        session.commit()
        session.refresh(treinoaluno)


        return {
            "id_usuario": usuario.id,
            "treino": {
                "id": treino.id,
                "nome": treino.nome,
                "objetivo": treino.objetivo,
                "descricao": treino.descricao,
                "padrao": treino.padrao
            },
            "exercicios": [
                {
                    "exercicio": {
                        "id": item["exercicio"].id,
                        "nome": item["exercicio"].nome,
                        "grupo": item["exercicio"].grupo,
                        "imagem": item["exercicio"].imagem,
                        "video": item["exercicio"].video
                    },
                    "series": [
                        {
                            "id": serie.id,
                            "numero": serie.numero,
                            "peso": serie.peso
                        }
                        for serie in item["series"]
                    ]
                }
                for item in novosexercicios
            ]
        }

    except Exception:
        session.rollback()
        raise

@training_router.post("/treino/padrao/{id_treino}/atribuir/{id_usuario}", status_code=200)
async def AtribuirTreino(id_usuario, id_treino, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    user = VerificarUsuario(id_usuario, session)
    treino = VerificarTreino(id_treino, session)

    if not user:
        raise HTTPException(status_code=404, detail="Usuario não encontrado!")
    elif not treino:
        raise HTTPException(status_code=404, detail="Treino não encontrado!")

    try:

        novotreino = Treino(
            nome=treino.nome,
            objetivo=treino.objetivo,
            padrao=False,
            descricao=treino.descricao
        )

        session.add(novotreino)
        session.flush()

        exercicio_treino = session.query(Treino_Exercicio).filter(Treino_Exercicio.id_treino == treino.id).all()

        novosexercicios = []

        for e in exercicio_treino:
            exercicio = VerificarExercicio(e.id_exercicio, session)

            newexercicio = Exercicio(exercicio.nome, exercicio.grupo, exercicio.imagem, exercicio.video)

            session.add(newexercicio)
            session.flush()

            novotreinoexercicio = Treino_Exercicio(novotreino.id, newexercicio.id)

            session.add(novotreinoexercicio)
            session.flush()

            novasseries = []

            series = session.query(Series).filter(Series.id_treino_exercicio == e.id).all()

            for s in series:
                novaserie = Series(s.numero, novotreinoexercicio.id, s.peso)

                session.add(novaserie)
                session.flush()

                novasseries.append(novaserie)

            novosexercicios.append({
                "exercicio": newexercicio,
                "series": novasseries
            })


        treino_aluno = Treino_Usuario(novotreino.id, user.id)

        session.add(treino_aluno)
        session.commit()
        session.refresh(treino_aluno)

        return {
            "id_usuario": user.id,
            "treino": {
                "id": novotreino.id,
                "nome": novotreino.nome,
                "objetivo": novotreino.objetivo,
                "descricao": novotreino.descricao,
                "padrao": novotreino.padrao
            },
            "exercicios": [
                {
                    "exercicio": {
                        "id": item["exercicio"].id,
                        "nome": item["exercicio"].nome,
                        "grupo": item["exercicio"].grupo,
                        "imagem": item["exercicio"].imagem,
                        "video": item["exercicio"].video
                    },
                    "series": [
                        {
                            "id": serie.id,
                            "numero": serie.numero,
                            "peso": serie.peso
                        }
                        for serie in item["series"]
                    ]
                }
                for item in novosexercicios
            ]
        }
    except Exception:
        session.rollback()
        raise HTTPException(status_code=500, detail="Erro ao atribuir treino!")

@training_router.patch("/training/{id}/alteratreino", status_code=200)
async def AlterarTreino(id: int,dados: AlterarTreino, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino = VerificarTreino(id, session)
    alteracoes = dados.model_dump(exclude_unset=True)

    for campo, valor in alteracoes.items():
        setattr(treino, campo, valor)

    session.commit()

    session.refresh(treino)

    return treino

@training_router.post("/training/{id_treino}/exrcicio/{id_exercicio}")
async def RelacionarExercicio(id_treino: int, id_exercicio: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino = VerificarTreino(id_treino, session)
    exercicio = VerificarExercicio(id_exercicio, session)

    if not treino or not exercicio:
            raise HTTPException(status_code=404, detail="Adicione treino e exericios validos!")

    elif VerificarTreinoExercicio(id_treino, id_exercicio, session):
            raise HTTPException(status_code=409, detail="Exercico já existe neste treino!")

    newexercicio = Exercicio(nome=exercicio.nome, grupo=exercicio.grupo, imagem= exercicio.imagem, video=exercicio.video)

    session.add(newexercicio)
    session.flush()

    treinoexercicio = Treino_Exercicio(id_treino= id_treino, id_exercicio= newexercicio.id)

    session.add(treinoexercicio)
    session.flush()

    series = session.query(Series).join(Treino_Exercicio, Series.id_treino_exercicio == Treino_Exercicio.id).filter(Treino_Exercicio.id_exercicio == exercicio.id).all()

    novasseries = []

    for s in series:
        newserie = Series(numero= s.numero, id_treino_exercicio=newexercicio.id, peso= s.peso)

        session.add(newserie)
        session.flush()

        novasseries.append(newserie)

    session.commit()

    return {
        "Treino_Exercicio": treinoexercicio,
        "Exercicio": newexercicio,
        "Series": novasseries
    }

@training_router.delete("/training/{id_treino}/exrcicio/{id_exercicio}")
async def ExcluirExercicio(id_treino: int, id_exercicio: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino = VerificarTreino(id_treino, session)
    exercicio = VerificarExercicio(id_exercicio, session)

    if not treino or not exercicio:
        raise HTTPException(status_code=404, detail="Adicione treino e exericios validos!")

    treinoexercicio = VerificarTreinoExercicio(id_treino, id_exercicio, session)

    if not treinoexercicio:
            raise HTTPException(status_code=409, detail="Exercico não existe neste treino!")

    series = session.query(Series).filter(Series.id_treino_exercicio == treinoexercicio.id).all()

    for s in series:
        session.delete(s)

    session.delete(treinoexercicio)
    session.commit()

    return{"Exercicio removido do treino com sucesso!"}


@training_router.delete("/training/{id}", status_code=200)
async def ExcluirTreino(
    id: int,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session = Depends(sessao)
):
    treino = VerificarTreino(id, session)

    if not treino:
        raise HTTPException(
            status_code=404,
            detail="Treino não encontrado!"
        )

    try:
        # Buscar associações entre treino e exercícios
        exercicios_treino = session.query(Treino_Exercicio).filter(
            Treino_Exercicio.id_treino == treino.id
        ).all()

        for e in exercicios_treino:

            # Excluir séries
            series = session.query(Series).filter(
                Series.id_treino_exercicio == e.id
            ).all()

            for s in series:
                session.delete(s)

            # Excluir cópia do exercício
            exercicio = VerificarExercicio(e.id_exercicio, session)

            if exercicio:
                session.delete(exercicio)

            # Excluir associação
            session.delete(e)

        # Excluir vínculos com usuários
        treino_usuario = session.query(Treino_Usuario).filter(
            Treino_Usuario.id_treino == treino.id
        ).all()

        for tu in treino_usuario:
            session.delete(tu)

        # Excluir treino
        session.delete(treino)

        session.commit()

        return {
            "mensagem": "Treino, exercícios, séries e associações excluídos com sucesso!"
        }

    except Exception:
        session.rollback()
        raise
