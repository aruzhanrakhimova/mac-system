from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db
from app.routers import procurements, suppliers, reports

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="МАЦ — Маркетинговый Анализ Цен", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(procurements.router)
app.include_router(suppliers.router)
app.include_router(reports.router)

@app.get("/")
def root():
    return {"message": "МАЦ API работает", "docs": "/docs"}
