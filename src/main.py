from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.core.config import settings
from src.api.router import api_router
from src.admin.main import init_admin
from src.services.auth_service import AuthService
from src.core.db import get_db, AsyncSessionLocal

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = AsyncSessionLocal()
    auth_service = AuthService(db)
    try:
        await auth_service.create_superuser_on_startup()
        await db.commit()
    except Exception as e:
        print(f"Error creating superuser: {e}")
        await db.rollback()
    finally:
        await db.close()
    
    yield
    print("Shutting down...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

init_admin(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}