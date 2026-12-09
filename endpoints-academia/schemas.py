from pydantic import BaseModel, EmailStr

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
    status: str

class SeriesEntrada(BaseModel):
    numero: int = 3
    peso: float = 0
    id_treino_exercicio: int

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