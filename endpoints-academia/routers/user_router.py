from fastapi import HTTPException, APIRouter,Depends
<<<<<<< HEAD:endpoints-academia/routers/user_router.py
from dependecis import sessao, VerificarTokenUsuario, CriarAccessToken, CriarRefreshToken, VerificarTokenUsuarioOuInstrutor, VerificarTokenInstrutor
from models import Usuario, Instrutor
from schemas import UsuarioEntrada, AlterarPerfil
from config import bcrypt_context
from fastapi.security import OAuth2PasswordRequestForm
=======
from dependecis import sessao, VerificarTokenUsuario, CriarAccessToken, CriarRefreshToken, VerificarTokenInstrutor
from database import Usuario, Instrutor
from models import UsuarioEntrada, AlterarPerfil
from config import bcrypt_context
from fastapi.security import OAuth2PasswordRequestForm
from verifications import VerificarExcluir
from sqlalchemy import func
>>>>>>> 5c87bdd5d8f16500cd9fa3893897a44149e5b900:endpoints-academia/user_router.py

user_router = APIRouter(tags=["user"])

@user_router.get("/usuarios", status_code=200)
async def  ListarUsuarios(intrustor: Instrutor = Depends(VerificarTokenInstrutor) ,session = Depends(sessao)):   
    usuarios = session.query(Usuario).all()

    return usuarios

@user_router.get("/usuario/", status_code=200)
<<<<<<< HEAD:endpoints-academia/routers/user_router.py
async def BuscarUsuario(nome: str = None, email: str =None, telefone: str = None, sexo: str = None, cpf: str = None, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    filtros = []

    if nome:
        filtros.append(Usuario.nome.ilike(f"%{nome}%"))

    if email:
        filtros.append(Usuario.email == email)

    if telefone:
        filtros.append(Usuario.telefone == telefone)

    if sexo:
        filtros.append(Usuario.sexo == sexo)

    if cpf:
        filtros.append(Usuario.cpf == cpf)

    if not filtros:
        raise HTTPException(
            status_code=400,
            detail="Informe pelo menos um atributo para realizar a busca!"
        )

    resultado = session.query(Usuario).filter(*filtros).all()
    
    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="Nenhum usuario encontrado!"
        )

    return resultado
=======
async def BuscarUsuario(nome: str, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    if instrutor:
        raise HTTPException(status_code=404, detail="Acesso negado, realize o login!")

    user = session.query(Usuario).filter(func.lower(Usuario.nome).contains(nome.lower())).all()

    if not user:
        return("Nenhum usuario encontrado")
    else:
        return user
>>>>>>> 5c87bdd5d8f16500cd9fa3893897a44149e5b900:endpoints-academia/user_router.py

@user_router.post("/usuario", status_code=200)
async def Cadastro(dados: UsuarioEntrada, session= Depends(sessao)):
    email = session.query(Usuario).filter(Usuario.email == dados.email).first()

    if email:
        raise HTTPException(409, "email já existe!")

    dados.senha= bcrypt_context.hash(dados.senha)

    newuser = Usuario(**dados.model_dump())

    session.add(newuser)
    session.commit()
    session.refresh(newuser)

    return newuser

@user_router.post("/usuario/login", status_code=200)
async def Login(formlogin: OAuth2PasswordRequestForm = Depends(), session= Depends(sessao)):
    user = session.query(Usuario).filter(Usuario.email == formlogin.username).first()

    if not user:
        raise HTTPException(404, "email ou senha errado!")

    elif not bcrypt_context.verify(formlogin.password, user.senha):
        raise HTTPException(404, "email ou senha errado!")

    accesstoken = CriarAccessToken(user.id, "usuario")
    refreshtoken = CriarRefreshToken(user.id, "usuario")

    return {
        "access_token": accesstoken,
        "refresh_token":refreshtoken,
        "token_type": "Bearer"
    }

@user_router.patch("/usuario/perfil", status_code=200)
async def EditarPerfil(dados: AlterarPerfil, senhaautual: str | None = None, user: Usuario = Depends(VerificarTokenUsuario), session = Depends(sessao)):

    if not user:
        raise HTTPException(status_code=400, detail="Acesso negado")

    alteracoes = dados.model_dump(exclude_unset=True)

    if "senha" in alteracoes:
       if not bcrypt_context.verify(senhaautual, user.senha):
            raise HTTPException(400, "Senha atual incorreta!")

       alteracoes["senha"] = bcrypt_context.hash(alteracoes["senha"])

    for campo, valor in alteracoes.items():
        setattr(user, campo, valor)

    session.commit()
    session.refresh(user)

    return user

@user_router.delete("/usuario/{id}/deletarperfil", status_code=200)
async def ExcluirUsuario(id: int, user: Usuario= Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    u = session.query(Usuario).filter(Usuario.id == id).first()

    if isinstance(user, Usuario):
        if user.id != id:
            raise HTTPException(status_code=400, detail="Acesso negado")

    elif isinstance(user,Instrutor):
        if not user.administrador:
            raise HTTPException(status_code=404, detail="Acesso negado")

    try:
        session.delete(u)
        session.commit()

    except Exception:
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erro ao excluir usuário!"
        )

    session.delete(u)
    session.commit()

    return{"usuário excluído com sucesso!"}


@user_router.get("/refresh", status_code=200)
async def RenovarRefreshToken(user: Usuario = Depends(VerificarTokenUsuario)):
    refreshtoken = CriarRefreshToken(user.id)

    return {
        "refresh token": refreshtoken,
        "token type": "Bearer"
    }
