from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..config import get_settings
from ..database import init_db
from .routes import trip, poi

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print(f"🚀 {settings.app_name} v{settings.app_version} 已启动")
    print(f"📚 接口文档: http://localhost:{settings.port}/docs")
    yield
    print("👋 服务已关闭")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(trip.router, prefix="/api")
app.include_router(poi.router, prefix="/api")


@app.get("/health", summary="健康检查")
async def health():
    return {"status": "healthy", "version": settings.app_version}