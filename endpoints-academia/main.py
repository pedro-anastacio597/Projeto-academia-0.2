from fastapi import FastAPI

app = FastAPI(title="Forja0.1")

from routers.user_router import user_router
from routers.instructor_router import instructor_router
from routers.training_router import training_router
from routers.matriculation_router import matriculation_router
from routers.plan_router import plan_router
from routers.sereis_router import series_router

app.include_router(user_router)
app.include_router(instructor_router)
app.include_router(matriculation_router)
app.include_router(training_router)
app.include_router(plan_router)
app.include_router(series_router)
