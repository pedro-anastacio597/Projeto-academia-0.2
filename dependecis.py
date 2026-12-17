from sqlalchemy.orm import sessionmaker
from models import db
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from models import Usuario, Instrutor
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from dateutil.relativedelta import relativedelta
from config import ALGORITHM, ACESS_TOKEN_EXPIREM, SECRET_KEY, oauth2_instrutor, oauth2_usuario, oauth2_refresh
from verifications import VerificarUsuario, VerificarInstrutor


def sessao():
    try:
        Session = sessionmaker(bind=db)
        session = Session()
        yield session
    finally:
        session.close()

def CriarAccessToken(id_usuario, tipo):
    dataexpericao = datetime.now(timezone.utc) + timedelta(minutes= ACESS_TOKEN_EXPIREM)
    dicinfo={
        "sub" : str(id_usuario),
        "tipo": tipo,
        "tipo_token": "access",
        "exp": dataexpericao
    }
    tokenaccess = jwt.encode(dicinfo, SECRET_KEY, algorithm=ALGORITHM)

    return tokenaccess

def CriarRefreshToken(id_usuario, tipo):
    dataexpericao = datetime.now(timezone.utc) + relativedelta(months= 3)
    dictinfo={
        "sub" : str(id_usuario),
        "tipo": tipo,
        "tipo_token": "refresh",
        "exp": dataexpericao
    }
    tokenrefresh = jwt.encode(dictinfo, SECRET_KEY, ALGORITHM)

    return tokenrefresh
    
def VerificarTokenUsuario(token: str = Depends(oauth2_usuario), session = Depends(sessao)):
    if not token:
            raise HTTPException(status_code=400, detail="Acesso negado!")
        
    try:
        dictinfo = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if dictinfo.get("tipo_token") != "access":
            raise HTTPException(status_code=401, detail="Utilize um Access Token!")
        
        id_usuario = int(dictinfo.get("sub"))

    except JWTError:
        raise HTTPException(status_code=401, detail="Acesso negado!")

    user= session.query(Usuario).filter(Usuario.id == id_usuario).first()
    
    if not user:
        raise HTTPException(status_code=404, detail=("Usuario não encontrado"))

    return user

def VerificarTokenInstrutor(token: str = Depends(oauth2_instrutor), session = Depends(sessao)):
    if not token:
        raise HTTPException(status_code=400, detail="Acesso negado!")
    
    try:
        dictinfo = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if dictinfo.get("tipo_token") != "access":
            raise HTTPException(status_code=401, detail="Utilize um Access Token!")
        
        id_usuario = int(dictinfo.get("sub"))
        
    except JWTError:
        raise HTTPException(status_code=401, detail="Acesso negado!")

    instructor= session.query(Instrutor).filter(Instrutor.id == id_usuario).first()

    if not instructor:
        raise HTTPException(status_code=404, detail=("Instrutor não encontrado"))


    return instructor

def VerificarTokenUsuarioOuInstrutor(token_usuario: str = Depends(oauth2_usuario), token_instrutor: str = Depends(oauth2_instrutor) ,session = Depends(sessao)):

    token = token_instrutor or token_usuario

    if not token:
        raise HTTPException(status_code=400, detail="Acesso negado!")

    try: 
        dictinfo = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        id_entidade = int(dictinfo.get("sub"))
        tipo = (dictinfo.get("tipo"))

    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Acesso negado!")

    if tipo == "usuario":
        user = VerificarUsuario(id_entidade, session)

        if user:
            return user

    elif tipo == "instrutor":
        instrutor = VerificarInstrutor(id_entidade, session)

        if instrutor:
            return instrutor

    raise HTTPException(status_code=404, detail="Usuario ou instrutor não encontrado!")

def VerificarRefreshToken(credentials: HTTPAuthorizationCredentials = Depends(oauth2_refresh),
    session=Depends(sessao)):
    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token não informado"
        )

    token = credentials.credentials

    try:
        dictinfo = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if dictinfo.get("tipo_token") != "refresh":
            raise HTTPException(
                status_code=401,
                detail="Utilize um Refresh Token!"
            )

        id_entidade = int(dictinfo.get("sub"))
        tipo = dictinfo.get("tipo")

        print("TIPO RECEBIDO:", tipo)

    except (JWTError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Refresh Token inválido ou expirado"
        )

    if tipo == "usuario":
        entidade = VerificarUsuario(id_entidade, session)

    elif tipo == "instrutor":
        entidade = VerificarInstrutor(id_entidade, session)

    else:
        raise HTTPException(
            status_code=401,
            detail="Tipo de usuário inválido"
        )

    if not entidade:
        raise HTTPException(
            status_code=404,
            detail="Usuário ou instrutor não encontrado"
        )

    return {
        "id": id_entidade,
        "tipo": tipo
    }