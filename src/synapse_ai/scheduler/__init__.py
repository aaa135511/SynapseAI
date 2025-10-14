# src/synapse_ai/scheduler/__init__.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .jobs import fetch_flight_issues_job

# 创建一个全局的调度器实例
scheduler = AsyncIOScheduler()


def setup_scheduler():
    """
    配置并启动定时任务。
    """
    # 添加定时任务，这里设置为每 1 分钟执行一次作为示例
    # cron 表达式可以根据需求调整，例如 "*/5" 表示每5分钟
    scheduler.add_job(fetch_flight_issues_job, 'interval', minutes=1, id="fetch_issues_job")

    # 启动调度器
    if not scheduler.running:
        scheduler.start()
        print("Scheduler started.")