from pydantic import BaseModel, EmailStr
from datetime import date

class UsuarioEntrada(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    sexo: str
    telefone: str | None = None
    cpf: str | None = None
    foto: str | None = None

class InstrutorEntrada(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    telefone: str
    cpf: str
    administrador: bool = False

class ExercicioEntrada(BaseModel):
    nome: str
    grupo: str
    imagem: str
    video: str | None = None

class TreinoEntrada(BaseModel):
    nome: str
    objetivo: str
    descricao: str

class PlanoEntrada(BaseModel):
    nome: str
    valor: float
    descricao: str
    duracao: int

class MatriculaEntrada(BaseModel):
    id_usuario: int
    id_plano: int
    data_pagamento: date | None = None

class SeriesEntrada(BaseModel):
    numero: int = 3
    peso: float = 0

class AlterarPerfil(BaseModel):
    nome: str | None = None
    email: EmailStr | None = None
    senha: str | None = None
    telefone: str | None = None
    sexo: str | None = None
    foto: str | None = None

class AlterarTreino(BaseModel):
    nome: str | None = None
    objetivo: str | None = None
    descricao: str | None = None

class AltrarMatricula(BaseModel):
    id_plano: int | None = None
    datavencimento: str | None

class ExercicioTreinoEntrada(BaseModel):
    id_exercicio: int
    series: list[SeriesEntrada]


class TreinoCompletoEntrada(BaseModel):
    nome: str
    objetivo: str
    descricao: str | None = None
    exercicios: list[ExercicioTreinoEntrada]

class HistoricoTreinoEntrada(BaseModel):
    id_usuario: int
    id_treino: int
    data_realizacao: date | None = None
    observacoes: str | None = None

class PlanoAtualizar(BaseModel):
    nome: str | None = None
    valor: float | None = None
    descricao: str | None = None
    duracao: str | None = None

class ExercicioAtualizar(BaseModel):
    nome: str | None = None
    grupo: str | None = None
    imagem: str | None = None
    video: str | None = None

class ProblemaFisicoEntrada(BaseModel):
    descricao: str

class AvaliacaoFisicaEntrada(BaseModel):
    resumo: str | None = None
    peso: float | None = None
    gorduracorporal: float | None = None
    imc: float | None = None
    fcrepouso: int | None = None
    bracoesquerdo: float | None = 0
    bracodireito: float | None = 0
    cintura: float | None = 0
    abdomen: float | None = 0
    quadril: float | None = 0
    coxaesquerda: float | None = 0
    coxadireita: float | None = 0
    panturrilhaesquerda: float | None = 0
    panturrilhadireita: float | None = 0
    id_usuario: int
    problemas_fisicos: list[ProblemaFisicoEntrada] = []

class ComentarioEntrada(BaseModel):
    texto: str


class AttendanceCreate(BaseModel):
    id_usuario: int
    data_hora: date = None


class AttendanceResponse(BaseModel):
    id: int
    id_usuario: int
    data_hora: date