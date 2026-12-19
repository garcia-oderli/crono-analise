from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from database import Base, engine
from routers.items import router as items_router
from routers.reports import router as reports_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Crono Analise",
    description="API para gerenciamento e análise de entradas de tempo",
    version="1.0.0",
)

app.include_router(items_router)
app.include_router(reports_router)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
def root():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {"status": "ok", "app": "crono-analise"}
