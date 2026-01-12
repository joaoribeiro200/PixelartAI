from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import images, health
from app.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.version
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(images.router)
app.include_router(health.router)