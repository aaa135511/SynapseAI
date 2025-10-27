# src/synapse_ai/main.py
import asyncio
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# --- 导入 get_settings 函数 ---
from .config.settings import get_settings

# --- 在应用创建前加载配置 ---
# 这一步至关重要，确保在配置中间件之前 settings 对象已经准备就绪
settings = get_settings()

# 配置日志记录
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 导入其他模块
from .api.routes import system, websocket, flight_issues
from .scheduler import setup_scheduler
from .core.services.issue_processor_service import (
    summarize_new_issues_periodically,
    rebroadcast_issues_periodically
)
from .database.init_db import init_db, populate_mock_data
from .database.connection import AsyncSessionLocal


app = FastAPI(
    title="SynapseAI",
    description="AI-powered API service platform for flight issue monitoring",
    version="0.2.0"
)

# --- 关键修改点：使用加载的 settings 配置 CORS ---
# 在添加中间件之前，打印出将要使用的配置，用于调试
print("--- CONFIGURING CORS MIDDLEWARE ---")
print(f"--- Origins being passed to CORSMiddleware: {settings.ALLOWED_ORIGINS}")
print(f"--- Type of origins variable: {type(settings.ALLOWED_ORIGINS)}")
print("---------------------------------")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # 直接使用从配置中加载的列表
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    logger.info("Application startup sequence initiated...")
    await init_db()
    async with AsyncSessionLocal() as session:
        await populate_mock_data(session)
    setup_scheduler()

    asyncio.create_task(summarize_new_issues_periodically())
    asyncio.create_task(rebroadcast_issues_periodically())

    logger.info("Application startup complete. All background tasks are running.")


@app.on_event("shutdown")
def shutdown_event():
    """应用关闭时执行"""
    from .scheduler import scheduler
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler shut down.")


# -- 路由注册 --
app.include_router(system.router, tags=["System"])
app.include_router(websocket.router, tags=["WebSocket"])
app.include_router(
    flight_issues.router,
    prefix="/api/v1/flight-issues",
    tags=["Flight Issues"]
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)