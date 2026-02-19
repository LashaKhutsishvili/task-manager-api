from fastapi import FastAPI
from database import engine
import models
from routers import tasks, auth

# ეს ხაზი ქმნის ცხრილებს database-ში
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Manager API",
    description="API დავალებების მართვისთვის",
    version="1.0.0"
)

app.include_router(tasks.router)
app.include_router(auth.router)


@app.get("/")
def read_root():
    return {
        "message": "მოგესალმებით Task Manager API-ში!",
        "status": "მუშაობს"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}