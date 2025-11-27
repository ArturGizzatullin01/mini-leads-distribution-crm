from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import contacts_router, leads_router, operators_router, sources_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Mini CRM - Lead Distribution",
    description="CRM для распределения лидов между операторами по источникам",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(operators_router, prefix="/api/v1")
app.include_router(sources_router, prefix="/api/v1")
app.include_router(leads_router, prefix="/api/v1")
app.include_router(contacts_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}

