from fastapi import Depends, HTTPException, APIRouter
from models import Matricula, Usuario, Instrutor, Plano
from schemas import MatriculaEntrada, AltrarMatricula
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor, VerificarTokenUsuario
from datetime import datetime, timezone, timedelta, date
from verifications import VerificarMatricula, CalcularDataPagamento, VerificarPlano, AdicionarMeses, CalcularPagamentoDias, CalcularPagamentoMeses

matriculation_router = APIRouter(tags=["matriculation"])

@matriculation_router.get("/matriculations", status_code=200)
async def ListarMatriculas(instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    matriculas = session.query(Matricula).all()

    return matriculas

@matriculation_router.get("/matriculation/{id}", status_code=200)
async def BuscarMatricular(id:int, user = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):   
    matricula = session.query(Matricula).filter(Matricula.id_usuario == id).first()

    if not matricula:
        raise HTTPException(status_code=400, detail="Matricula não eoncontrada!")

    elif isinstance(user, Usuario) and user.id != matricula.id_usuario:  
        raise HTTPException(status_code=400, detail="Acesso negado!")

    return matricula

@matriculation_router.get("/matriculation/{status}", status_code=200)
async def BuscarStatus(status: str, user = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    matricula = session.query(Matricula).filter(Matricula.status == status).all()

    return matricula

@matriculation_router.post("/matriculation", status_code=200)
async def CriarMatricula(
    dados: MatriculaEntrada,
    datapagamentoestiupaldo: date | None = None,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session = Depends(sessao)
):

    if not instrutor:
        raise HTTPException(status_code=403, detail="Acesso negado")

    m = session.query(Matricula).filter(
        Matricula.id_usuario == dados.id_usuario
    ).first()

    if m:
        raise HTTPException(
            status_code=400,
            detail="Matrícula já existe!"
        )

    plano = session.query(Plano).filter(
        Plano.id == dados.id_plano
    ).first()

    if not plano:
        raise HTTPException(
            status_code=404,
            detail="Plano não encontrado!"
        )

    dataatual = datetime.now().date()

    datavencimento = dataatual + timedelta(days=plano.duracao)

    if datapagamentoestiupaldo:
        datapagamentoestiupaldo = CalcularDataPagamento(datavencimento, datapagamentoestiupaldo)
    else:
        datapagamentoestiupaldo = datavencimento

    novamatricula = Matricula(
        id_usuario=dados.id_usuario,
        id_plano=dados.id_plano,
        data_inicio=dataatual,
        data_vencimento=datavencimento,
        data_pagamento_estipulado=datapagamentoestiupaldo,
        data_pagamento=dados.data_pagamento,
        status= "Ativo"
    )

    session.add(novamatricula)
    session.commit()
    session.refresh(novamatricula)

    return novamatricula

@matriculation_router.patch("/matriculation/{id}", status_code=200)
async def Renovar(id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    if not instrutor:
        raise HTTPException(status_code=404, detail= "Acesso negado")

    matricula = VerificarMatricula(id, session)

    if not matricula:
        raise HTTPException(status_code=404, detail="Matricula não encontrada!")

    plano = VerificarPlano(matricula.id_plano, session)

    duracao = plano.duracao

    vencimento_anterior = matricula.data_vencimento
    pagamento_anterior = matricula.data_pagamento_estipulado

    if pagamento_anterior is None:
        raise HTTPException(
            status_code=400,
            detail="A matrícula não possui data de pagamento!"
        )

    if duracao % 30 == 0:
        quantidade_meses = duracao // 30

        novo_vencimento = AdicionarMeses(
            vencimento_anterior,
            quantidade_meses
        )

        novo_pagamento = CalcularPagamentoMeses(
            vencimento_anterior,
            pagamento_anterior,
            novo_vencimento
        )

    else:
        novo_vencimento = vencimento_anterior + timedelta(days=duracao)

        novo_pagamento = CalcularPagamentoDias(
            vencimento_anterior,
            pagamento_anterior,
            novo_vencimento
        )


    matricula.data_vencimento = novo_vencimento
    matricula.data_pagamento = datetime.now().date()
    matricula.data_pagamento_estipulado = novo_pagamento

    session.commit()
    session.refresh(matricula)

    return matricula

@matriculation_router.patch("/matriculation/{id}/atualizastatus")
async def Vencimento(id: int, user = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):    
    matricula = VerificarMatricula(id, session)

    if not matricula:
        raise HTTPException(status_code=404, detail="Matricula não encontrada!")

    if matricula.data_pagamento:
        diasrestantes = (matricula.data_pagamento - matricula.data_vencimento).days
    else:
        diasrestantes = (matricula.data_vencimento - date.today()).days

    if isinstance(user, Usuario):
        if user.id != matricula.id_usuario:
            raise HTTPException(status_code=400, detail="Acesso negado!")

    if diasrestantes < 0:
        matricula.status = "Vencido"

    elif 5 >= diasrestantes >= 0:
        matricula.status = "Vencendo"

    else:
        matricula.status = "Ativo"

    return matricula

@matriculation_router.post("/matriculation/{matricula.id_usuario}/Destativar", status_code=200)
async def Desativarconta(id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    matircula = VerificarMatricula(id, session)
    if not instrutor:
        raise HTTPException(status_code=404, detail="Acesso negado")

    matircula.status = "Cancelado"

    session.commit()
    session.refresh(matircula)

    return matircula

@matriculation_router.delete("/matriculation/{id}/Excluir", status_code=200)
async def ExcluirMatricula(id: int, user: Usuario = Depends(VerificarTokenUsuario), session =Depends(sessao)):
    matricula = VerificarMatricula(id, session)

    if not matricula:
        raise HTTPException(status_code=404, detail="A matricula não existe!")

    if matricula.id_usuario != user.id:
        raise HTTPException(status_code=404, detail="Acesso negado!")

    session.delete(matricula)
    session.commit()

    return{"Matricula excluida com sucesso!"}

    