from fastapi import FastAPI

from db import models
from db.database import Base, engine
from routes.auth_routes import router as auth_router
from routes.course_routes import router as course_router
from routes.enrollment_routes import router as enrollment_router
from routes.student_routes import router as student_router


# Importing the models above registers the tables before create_all runs.
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth_router)
app.include_router(student_router)
app.include_router(course_router)
app.include_router(enrollment_router)


@app.get("/")
def root():
    return {"message": "Welcome to the College API"}


@app.get("/health")
def health():
    return {"message": "working!"}
