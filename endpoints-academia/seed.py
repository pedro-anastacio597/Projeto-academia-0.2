from models import Instrutor
from dependecis import sessao

def CriarAdministador():
    gerador = sessao()
    session = next(gerador)

    try:
        administrador = session.query(Instrutor).filter(Instrutor.administrador == True).first()

        if administrador:
            return

        instrutor = Instrutor(nome= "Pedro Anastácio", email="pedro@gmail.com", senha= "123", cpf="13539419394", telefone="23184931019", administrador=True)

        session.add(instrutor)
        session.commit()

    except Exception:
        session.rollback()

    finally:
        gerador.close()
