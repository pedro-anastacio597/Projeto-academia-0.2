from models import Instrutor
from dependecis import sessao
from config import bcrypt_context

def CriarAdministador():
    gerador = sessao()
    session = next(gerador)

    try:
        administrador = session.query(Instrutor).filter(Instrutor.administrador == True).first()

        if administrador:
            return

        senha = bcrypt_context.hash("123")

        instrutor = Instrutor(nome= "Pedro Anastácio", email="pedro@example.com", senha= senha, cpf="13539419394", telefone="23184931019", administrador=True)
        session.add(instrutor)
        session.commit()

    except Exception:
        session.rollback()

    finally:
        gerador.close()
