from fastapi import FastAPI

app = FastAPI(title="Forja0.1")

from routers.user_router import user_router
from routers.attendance import attendance_router
from routers.instructor_router import instructor_router
from routers.training_router import training_router
from routers.matriculation_router import matriculation_router
from routers.plan_router import plan_router
from routers.sereis_router import series_router
from routers.assessment_router import assessment_router
from routers.exercise_router import exercise_router
from routers.historic_router import historic_router
from routers.comment import comment_router
from routers.like import like_router
from seed import CriarAdministador

app.include_router(user_router)
app.include_router(instructor_router)
app.include_router(matriculation_router)
app.include_router(plan_router)
app.include_router(training_router)
app.include_router(exercise_router)
app.include_router(series_router)
app.include_router(historic_router)
app.include_router(comment_router)
app.include_router(like_router)
app.include_router(attendance_router)

CriarAdministador()


@app.get("/health")
def health_check():
    return {"status": "ok"}