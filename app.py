import os

from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from routes.health import router as health_router
from routes.dashboard import router as dashboard_router
from routes.ingestion import router as ingestion_router
from routes.chat import router as chat_router

load_dotenv()

app = FastAPI(
    title="AI-Powered Investor Intelligence Platform"
)

# Register Routes

app.include_router(
    health_router
)

app.include_router(
    dashboard_router
)

app.include_router(
    ingestion_router,
    prefix="/api",
    tags=["Ingestion"]
)

app.include_router(
    chat_router,
    prefix="/api",
    tags=["Chat"]
)

# Static Files

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# Templates

templates = Jinja2Templates(
    directory="templates"
)

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )