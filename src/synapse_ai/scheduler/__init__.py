# src/synapse_ai/scheduler/__init__.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .jobs import fetch_flight_issues_job
from datetime import datetime

# 创建一个全局的调度器实例
scheduler = AsyncIOScheduler()


def setup_scheduler():
    """
    配置并启动定时任务。
    """
    # --- **5分钟执行一次** ---
    # 并通过 next_run_time=datetime.now() 参数确保服务启动时立即执行一次。
    scheduler.add_job(
        fetch_flight_issues_job,
        'interval',
        minutes=5,
        id="fetch_issues_job",
        next_run_time=datetime.now()
    )

    # 启动调度器
    if not scheduler.running:
        scheduler.start()
        print("Scheduler started.")