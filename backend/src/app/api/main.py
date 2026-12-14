
from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Generic CRUD API",
    description="API genérica reutilizável com FastAPI e PostgreSQL.",
    version="1.0.0"
)

app.include_router(router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "online",
        "message": "API funcionando corretamente."
    }
