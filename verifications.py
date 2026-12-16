from fastapi import HTTPException
from models import Instrutor, Usuario, Treino, Exercicio, Treino_Exercicio, Matricula, Series, Plano, Comentario, Curtida
from datetime import date, timedelta
import calendar

def VerificarExcluir(id: int, instrutor: Instrutor | None = None, user: Usuario | None = None):
    if instrutor:
        if instrutor.administrador == False and id:
            raise HTTPException(status_code=404, detail= "Acesso negado")

    elif user:
        if user.id != id:
            raise HTTPException(status_code=404, detail= "Acesso negado")

    elif not user and not instrutor:
        raise HTTPException(status_code=404, detail= "Envie um usuario ou instrutor")

    return True

def VerificarTreino(id, session):
    treino = session.query(Treino).filter(Treino.id == id).first()

    return treino

def VerificarExercicio(id, session):
    exercicio = session.query(Exercicio).filter(Exercicio.id ==  id).first()

    return exercicio

def VerificarTreinoExercicio(id_treino, id_exercicio, session):
    treinoexercicio = session.query(Treino_Exercicio).filter(Treino_Exercicio.id_treino == id_treino, Treino_Exercicio.id_exercicio == id_exercicio).first()

    return treinoexercicio

def VerificarMatricula(id, session):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()

    return matricula

def VerificarUsuario(id, session):
    usuario = session.query(Usuario).filter(Usuario.id == id).first()

    return usuario

def VerificarInstrutor(id, session):
    instrutor = session.query(Instrutor).filter(Instrutor.id == id).first()

    return instrutor

def VerificarSerie(id, session):
    serie = session.query(Series).filter(Series.id == id).first()
    
    return serie

def VerificarPlano(id, session):
    plano = session.query(Plano).filter(Plano.id == id).first()

    return plano

def VerificarComentario(id, session):
    comentario = session.query(Comentario).filter(Comentario.id == id).first()

    return comentario

def VerificarCurtida(id, session):
    curtida = session.query(Curtida).filter(Curtida.id == id).first()

    return curtida

def AdicionarMeses(data: date, quantidade: int):

    mes = data.month - 1 + quantidade

    ano = data.year + mes // 12
    mes = mes % 12 + 1

    ultimo_dia = calendar.monthrange(ano, mes)[1]

    dia = min(data.day, ultimo_dia)

    return date(ano, mes, dia)

def CalcularDataPagamento(data_vencimento: date, data_pagamento: date):

    if data_vencimento.month == 1:
        inicio = date(data_vencimento.year - 1, 12, 25)
    else:
        inicio = date(data_vencimento.year, data_vencimento.month - 1, 25)

    limite = data_vencimento + timedelta(days=5)

    if inicio <= data_pagamento <= limite:
        return data_pagamento

    raise HTTPException(status_code=400, detail="Envie uma data de pagamento valída!")


def CalcularPagamentoMeses(vencimentoanterior: date, pagamentoanterior: date, vencimentoatual: date):
    if pagamentoanterior.month != vencimentoanterior.month:
        novo_pagamento = date(
            vencimentoatual.year,
            vencimentoatual.month - 1,
            pagamentoanterior.day
        )

    else:
        novo_pagamento = date(
            vencimentoatual.year,
            vencimentoatual.month,
            pagamentoanterior.day
        )

    return novo_pagamento

def CalcularPagamentoDias(vencimento_anterior: date, pagamento_anterior: date, novo_vencimento: date):

    diferenca =  pagamento_anterior - vencimento_anterior

    novo_pagamento = novo_vencimento + diferenca
    limite = novo_vencimento + timedelta(days=5)
    inicio = novo_vencimento - timedelta(days=5)

    if novo_pagamento < inicio:
        novo_pagamento = inicio

    elif novo_pagamento > limite:
        novo_pagamento = limite

    return novo_pagamento