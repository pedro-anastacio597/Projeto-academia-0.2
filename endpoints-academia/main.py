from fastapi import FastAPI

app = FastAPI(title="Forja0.1")

from user_router import user_router
from instructor_router import instructor_router
from training_router import training_router
from matriculation_router import matriculation_router

app.include_router(user_router)
app.include_router(instructor_router)
app.include_router(matriculation_router)
app.include_router(training_router)
