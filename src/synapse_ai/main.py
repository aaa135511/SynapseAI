# src/synapse_ai/main.py
import asyncio
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 导入所有模块
from .api.routes import system, websocket, flight_issues
from .scheduler import setup_scheduler
from .core.services.issue_processor_service import run_issue_processor_periodically
from .database.init_db import init_db, populate_mock_data
from .database.connection import AsyncSessionLocal

# 创建 FastAPI 应用实例
app = FastAPI(
    title="SynapseAI",
    description="AI-powered API service platform for flight issue monitoring",
    version="0.2.0"
)

# -- 中间件配置 --
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -- 生命周期事件 --
@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    logger.info("Application startup sequence initiated...")
    # 1. 自动创建数据表（如果不存在）
    await init_db()

    # 2. 自动填充模拟数据（如果表为空）
    async with AsyncSessionLocal() as session:
        await populate_mock_data(session)

    # 3. 启动定时任务调度器
    setup_scheduler()

    # 4. 启动后台任务，用于处理和推送航班问题
    asyncio.create_task(run_issue_processor_periodically())
    logger.info("Application startup complete. Background processor is running.")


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