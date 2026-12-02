from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from database import create_db_and_tables
from routers import computers, logs

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Smart School Lab Monitor", lifespan=lifespan)

app.include_router(computers.router)
app.include_router(logs.router)


@app.get("/", include_in_schema=False)
async def serve_dashboard():
    return FileResponse(BASE_DIR / "index.html")
