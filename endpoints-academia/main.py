from fastapi import FastAPI

app = FastAPI(title="Forja0.1")

<<<<<<< HEAD
from routers.user_router import user_router
from routers.instructor_router import instructor_router
from routers.training_router import training_router
from routers.sereis_router import series_router
from routers.matriculation_router import matriculation_router
=======
from user_router import user_router
from instructor_router import instructor_router
from training_router import training_router
from matriculation_router import matriculation_router
>>>>>>> 5c87bdd5d8f16500cd9fa3893897a44149e5b900

app.include_router(user_router)
app.include_router(instructor_router)
app.include_router(matriculation_router)
app.include_router(training_router)
<<<<<<< HEAD
app.include_router(series_router)
app.include_router(matriculation_router)
=======
>>>>>>> 5c87bdd5d8f16500cd9fa3893897a44149e5b900
