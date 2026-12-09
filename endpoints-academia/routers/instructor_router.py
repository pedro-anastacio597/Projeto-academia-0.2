from fastapi import HTTPException, Depends,APIRouter
from models import Instrutor
from schemas import InstrutorEntrada, AlterarPerfil
from config import bcrypt_context
from fastapi.security import OAuth2PasswordRequestForm
from dependecis import sessao, VerificarTokenInstrutor, CriarAccessToken, CriarRefreshToken
from verifications import VerificarInstrutor

instructor_router = APIRouter(tags= ["instructor"])

@instructor_router.get("/instructor", status_code=200)
async def ListarInstrutores(instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    if not instrutor.administrador:
        raise HTTPException(status_code=400, detail="Acesso negado")

    instrutores = session.query(Instrutor).all()

    return instrutores

@instructor_router.get("/instrutor", status_code=200)
async def BuscarInstrutor(instrutor: Instrutor = Depends(VerificarTokenInstrutor) ,session = Depends(sessao), nome:str = None, email: str = None, telefone: str = None, sexo: str = None, cpf: str = None):

    if not instrutor.administrador:
        raise HTTPException(status_code=400, detail="Acesso negado")
    
    filtros = []

    if nome:
        filtros.append(Instrutor.nome.ilike(f"%{nome}%"))

    if email:
        filtros.append(Instrutor.email == email)

    if telefone:
        filtros.append(Instrutor.telefone == telefone)

    if sexo:
        filtros.append(Instrutor.sexo == sexo)

    if cpf:
        filtros.append(Instrutor.cpf == cpf)

    if not filtros:
        raise HTTPException(
            status_code=400,
            detail="Informe pelo menos um atributo para realizar a busca!"
        )

    resultado = session.query(Instrutor).filter(*filtros).all()
    
    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="Nenhum instrutor encontrado!"
        )

    return resultado
    
@instructor_router.post("/instrutor", status_code=200)
async def CriarInstrutor(dados: InstrutorEntrada, instruc: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    if not instruc.administrador:
        raise HTTPException(status_code=400, detail="Acesso negado")

    instrutor = session.query(Instrutor).filter(Instrutor.email == dados.email).first()

    if instrutor:
        raise HTTPException(status_code=404, detail= "Email já cadastrado!")

    dados.senha = bcrypt_context.hash(dados.senha)

    newinstructor = Instrutor(**dados.model_dump())

    session.add(newinstructor)
    session.commit()
    session.refresh(newinstructor)

    return newinstructor

@instructor_router.post("/instrutor/login", status_code=200)
async def Login(formlogin: OAuth2PasswordRequestForm = Depends(), session= Depends(sessao)):
    instrutor = session.query(Instrutor).filter(Instrutor.email == formlogin.username).first()

    if not instrutor:
        raise HTTPException(status_code=404, detail=("Email ou senha invalidos!"))
    elif not bcrypt_context.verify(formlogin.password, instrutor.senha):
        raise HTTPException(status_code=404, detail="Email ou senha invalido!")

    accesstoken = CriarAccessToken(instrutor.id, "instrutor")
    refreshtoken = CriarRefreshToken(instrutor.id, "instrutor")

    return {
        "access_token": accesstoken,
        "refresh_token":refreshtoken,
        "token_type": "Bearer"
    }

@instructor_router.patch("/instrutor/{instrutor.id}/editarperfil", status_code=200)
async def EditarPerfil(dados: AlterarPerfil, senhaautual: str | None = None, intrustor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):

    alteracoes = dados.model_dump(exclude_unset=True)

    if "senha" in alteracoes:
        if not bcrypt_context.verify(senhaautual, intrustor.senha):
            alteracoes["senha"] = bcrypt_context.hash(alteracoes["senha"])

    
    for campo, valor in alteracoes.items():
        setattr(intrustor, campo, valor)

    session.commit()
    session.refresh(intrustor)

    return intrustor

@instructor_router.delete("/instrutor/{instrutor.id}/deletar perfil", status_code=200)
async def ExcluirInstrtutor(id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    i = VerificarInstrutor(id, session)
    if not i:
        raise HTTPException(status_code=400, detail="Instrutor não encontrado!")
    
    elif instrutor.administrador == False:
        raise HTTPException(status_code=404, detail= "Acesso negado!")

    try:
        session.delete(i)
        session.commit()

    except Exception:
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erro ao excluir usuário!"
        )

    return{"Instrutor excluído com sucesso!"}

@instructor_router.get("/refresh", status_code=200)
async def RenovarRefreshToken(user: Instrutor = Depends(VerificarTokenInstrutor)):
    refreshtoken = CriarRefreshToken(user.id, "instrutor")

    return {
        "refresh token": refreshtoken,
        "token type": "Bearer"
    }