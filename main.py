from fastapi import FastAPI
from database import Base, engine
from routers.items import router as items_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Crono Analise",
    description="API para gerenciamento e análise de entradas de tempo",
    version="1.0.0",
)

app.include_router(items_router)


@app.get("/")
def root():
    return {"status": "ok", "app": "crono-analise"}
