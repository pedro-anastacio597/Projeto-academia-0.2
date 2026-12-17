from sqlalchemy import create_engine, Column, String, Integer, ForeignKey, Date, Float, Boolean
from sqlalchemy.orm import declarative_base, relationship
from datetime import date, datetime

db = create_engine("sqlite:///banco.db")

Base = declarative_base()


class Usuario(Base):
    __tablename__ = "usuario"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    email = Column("email", String, nullable=False, unique=True)
    senha= Column("senha", String, nullable=False)
    telefone= Column("telefone", String, nullable=True)
    cpf = Column("cpf", String, nullable=True)
    sexo= Column("sexo", String, nullable=True)
    foto= Column("foto", String, nullable=True)


    matricula = relationship(
        "Matricula",
        back_populates= "usuario",
        cascade= "all"
    )

    treino_usuario = relationship(
        "Treino_Usuario",
        back_populates= "usuario",
        cascade= "all"
    )

    historicotreino = relationship(
    "HistoricoTreino",
    back_populates="usuario",
    cascade="all"
    )

    avaliacaofisica = relationship(
        "AvaliacaoFisica",
        back_populates= "usuario",
        cascade= "all"
    )

    curtida = relationship(
        "Curtida",
        back_populates= "usuario",
        cascade= "all"
    )

    presenca = relationship(
        "Presenca",
        back_populates= "usuario",
        cascade ="all"
    )


    def __init__(self, nome, email, senha, sexo, cpf =None, telefone = None, foto = None):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.telefone = telefone
        self.cpf =cpf
        self.sexo = sexo
        self.foto = foto


class Instrutor(Base):
    __tablename__ = "instrutor"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    email = Column("email", String, nullable=False, unique=True)
    senha= Column("senha", String, nullable=False)
    telefone= Column("telefone", String, nullable=False)
    cpf= Column("cpf", String, nullable=False)
    administrador = Column("administrador", Boolean, nullable= True)

    comentario = relationship(
        "Comentario",
        back_populates= "instrutor",
        cascade= "all"
    )

    def __init__(self, nome, email, senha, cpf =None, telefone = None, administrador = False):
            self.nome = nome
            self.email = email
            self.senha = senha
            self.telefone = telefone
            self.cpf =cpf
            self.administrador = administrador

class Treino(Base):
    __tablename__ = "treino"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    padrao = Column("padrao", Boolean, nullable=False)
    objetivo = Column("objetivo", String, nullable=False)
    descricao = Column("descricao", String, nullable=True)

    historicotreino = relationship(
    "HistoricoTreino",
    back_populates="treino"
    )

    treino_exercicio = relationship(
        "Treino_Exercicio",
        back_populates= "treino",
        cascade= "all,  delete-orphan"
    )

    treino_usuario = relationship(
        "Treino_Usuario",
        back_populates= "treino",
        cascade= "all"
    )

    def __init__(self, nome, objetivo, padrao = False, descricao = None):
         self.nome = nome
         self.padrao = padrao
         self.objetivo = objetivo
         self.descricao = descricao

class HistoricoTreino(Base):
    __tablename__ = "historico_treino"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id"), nullable=False)
    id_treino = Column(Integer, ForeignKey("treino.id"), nullable=False)
    data_realizacao = Column(Date, nullable=False, default=date.today)
    observacoes = Column(String, nullable=True)

    usuario = relationship(
    "Usuario",
    back_populates="historicotreino"
    )

    treino = relationship(
        "Treino",
        back_populates="historicotreino"
    )

    def __init__(self, id_usuario, data_realizacao, observacoes, id_treino = False):
        self.id_treino = id_treino
        self.id_usuario = id_usuario
        self.data_realizacao = data_realizacao
        self.observacoes = observacoes

class Exercicio(Base):
    __tablename__ = "exercicio"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    grupo = Column("grupo", String, nullable=False)
    imagem = Column("imagem", String, nullable=False)
    video = Column("video", String, nullable=True)

    treino_exercicio = relationship(
        "Treino_Exercicio",
        back_populates= "exercicio",
        cascade= "all"
    )

    def __init__(self, nome, grupo, imagem, video = None):
        self.nome = nome
        self.grupo = grupo
        self.imagem =  imagem
        self.video = video

class Series(Base):
    __tablename__ = "series"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    numero = Column("numero", Integer, nullable=False)
    peso = Column("peso", Float, nullable= False,default= 0)
    id_treino_exercicio = Column("id_treino_exercicio", Integer, ForeignKey("treino_exercicio.id"), nullable=False)

    treino_exercicio = relationship(
        "Treino_Exercicio",
        back_populates= "series"
    )

    def __init__(self, numero, id_treino_exercicio, peso = None):
        self.numero = numero
        self.id_treino_exercicio= id_treino_exercicio
        self.peso = peso

class Plano(Base):
    __tablename__ = "plano"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    valor = Column("valor", Float, nullable=False)
    descricao = Column("descricao", String, nullable=False)
    duracao = Column("duracao", Integer, nullable=False)

    matricula = relationship(
        "Matricula",
        back_populates= "plano"
    )

    def __init__(self, nome, valor, descricao, duracao):
        self.nome = nome
        self.valor = valor
        self.descricao = descricao
        self.duracao = duracao


class Matricula(Base):
    __tablename__ = "matricula"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable=False)
    id_plano = Column("id_plano", Integer, ForeignKey("plano.id"), nullable=False)
    status = Column("status", String, nullable=False)
    data_inicio = Column("data_inicio", Date, nullable=False)
    data_vencimento = Column("data_vencimento", Date, nullable=False)
    data_pagamento_estipulado = Column("data_pagamento_estipulado", Date, nullable=False)
    data_pagamento = Column("data_pagamento", Date, nullable=True, default= None)

    usuario = relationship(
        "Usuario",
        back_populates= "matricula"
    )

    plano = relationship(
        "Plano",
        back_populates="matricula"
    )

    def __init__(self, id_usuario, id_plano, data_inicio, data_vencimento, data_pagamento, data_pagamento_estipulado, status = "ativo", ):
        self.id_usuario = id_usuario
        self.id_plano = id_plano
        self.data_inicio = data_inicio
        self.data_vencimento = data_vencimento
        self.status = status
        self.data_pagamento = data_pagamento
        self.data_pagamento_estipulado = data_pagamento_estipulado

class AvaliacaoFisica(Base):
    __tablename__ = "avaliacaofisica"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    resumo = Column("resumo", String, nullable=False)
    peso = Column("peso", Float, nullable=False)
    gorduracorporal = Column("gorduracorporal", Float, nullable=True)
    imc = Column("imc", Float, nullable= False)
    fcrepouso = Column("fceposuo", Integer, nullable=True)
    bracoesquerdo = Column("bracoesquerdo", Float, nullable=False, default= 0)
    bracodireito = Column("bracodireito", Float, default=0)
    cintura = Column("cintura", Float, nullable=False, default=0)
    abdomen = Column("abdomen", Float, nullable=False, default=0)
    quadril = Column("quadril", Float, nullable=False, default=0)
    coxaesquerda = Column("coxaesquerda", Float, nullable=False, default=0)
    coxadireita = Column("coxadireita", Float, nullable=False, default=0)
    panturrilhaesquerda = Column("panturrilhaesquerda", Float, nullable=False, default=0)
    panturrilhadireita = Column("panturrilhadireita", Float, nullable=False, default=0)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable= False)

    usuario = relationship(
        "Usuario",
        back_populates="avaliacaofisica"
    )

    avaliacaofisica_problemafisico = relationship(
        "AvaliacaoFisica_ProblemaFisico",
        back_populates= "avaliacaofisica",
        cascade= "all"
    )

    def __init__(self, resumo, peso, gorduracorporal, imc, fcrepouso, bracoesquerdo, bracodireito, cintura, abdomen, quadril, coxaesquerda, coxadireita, panturrilhaesquerda, panturrilhadireita, id_usuario):
        self.resumo = resumo
        self.peso = peso
        self.gorduracorporal = gorduracorporal
        self.imc = imc
        self.fcrepouso = fcrepouso
        self.bracoesquerdo = bracoesquerdo
        self.bracodireito = bracodireito
        self.cintura = cintura
        self.abdomen = abdomen
        self.quadril = quadril
        self.coxaesquerda = coxaesquerda
        self.coxadireita = coxadireita
        self.panturrilhaesquerda = panturrilhaesquerda
        self.panturrilhadireita = panturrilhadireita
        self.id_usuario = id_usuario

class ProblemaFisico(Base):
    __tablename__ = "problemafiscio"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    descricao = Column("descricao", String, nullable=False)

    avaliacaofisica_problemafisico = relationship(
        "AvaliacaoFisica_ProblemaFisico",
        back_populates= "problemafisico",
    )

    def __init__(self, descricao):
        self.descricao = descricao

class Comentario(Base):
    __tablename__ = "comentario"

    id =  Column("id", Integer, primary_key=True, autoincrement=True)
    texto = Column("texto,", String, nullable=False)
    id_instrutor = Column("id_instrutor", Integer, ForeignKey("instrutor.id"), nullable=False)
    data_criacao = Column("data_criacao", Date, nullable=False)

    instrutor =relationship(
        "Instrutor",
        back_populates= "comentario"
    )

    curtida = relationship(
        "Curtida",
        back_populates= "comentario",
        cascade="all"
    )

    def __init__(self, texto, id_instrutor, data_criacao):
        self.texto = texto
        self.id_instrutor = id_instrutor
        self.data_criacao = data_criacao

class Curtida(Base):
    __tablename__ = "curtida"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable=True)
    id_instrutor = Column("id_instrutor", Integer, ForeignKey("instrutor.id"), nullable=True)
    id_comentario = Column("id_comentario", Integer, ForeignKey("comentario.id"), nullable=False)

    usuario = relationship(
        "Usuario",
        back_populates= "curtida"
    )

    comentario = relationship(
        "Comentario",
        back_populates= "curtida"
    )

    def __init__(self, id_comentario, id_usuario = None, id_instrutor = None):
        self.id_usuario = id_usuario
        self.id_instrutor = id_instrutor
        self.id_comentario = id_comentario

class Treino_Exercicio(Base):
    __tablename__ = "treino_exercicio"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_treino = Column("id_treino", Integer, ForeignKey("treino.id"), nullable=False)
    id_exercicio = Column("id_exercicio", Integer, ForeignKey("exercicio.id"), nullable=False)

    treino = relationship(
        "Treino",
        back_populates= "treino_exercicio"
    )

    exercicio = relationship(
        "Exercicio",
        back_populates= "treino_exercicio"
    )

    series = relationship(
        "Series",
        back_populates= "treino_exercicio",
        cascade= "all, delete-orphan"
    )

    def __init__(self, id_treino, id_exercicio):
        self.id_treino = id_treino
        self.id_exercicio = id_exercicio

class Treino_Usuario(Base):
    __tablename__ = "treino_usuario"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_treino = Column("id_treino", Integer, ForeignKey("treino.id"), nullable=False)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable=False)

    treino = relationship(
        "Treino",
        back_populates= "treino_usuario"
    )

    usuario = relationship(
        "Usuario",
        back_populates= "treino_usuario"
    )

    def __init__(self, id_treino, id_usuario):
        self.id_treino = id_treino
        self.id_usuario = id_usuario 

class AvaliacaoFisica_ProblemaFisico(Base):
    __tablename__ = "avaliacaofisica_problemafisico"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_avaliacaofisica = Column("id_avaliacaofisica", Integer, ForeignKey("avaliacaofisica.id"), nullable=False)
    id_problemafisico = Column("problemafisico", Integer, ForeignKey("problemafiscio.id"), nullable=False)

    avaliacaofisica = relationship(
        "AvaliacaoFisica",
        back_populates="avaliacaofisica_problemafisico"
    )

    problemafisico = relationship(
        "ProblemaFisico",
        back_populates="avaliacaofisica_problemafisico"
    )    

Base.metadata.create_all(bind=db)

class Presenca(Base):
    __tablename__ = "presenca"

    id = Column(Integer, primary_key=True, index=True)

    id_usuario = Column(
        Integer,
        ForeignKey("usuario.id"),
        nullable=False
    )

    data_hora = Column(
        "data_hora",
        Date,
        default=date.today,
        nullable=False
    )

    usuario = relationship(
        "Usuario",
        back_populates ="presenca"
    )

    def __init__(self, id_usuario, data_hora):
        self.id_usuario = id_usuario
        self.data_hora = data_hora