# src/synapse_ai/core/services/issue_processor_service.py
import asyncio
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ...models.flight_issue import FlightIssue
from .llm_service import get_summary_from_llm
from ...api.routes.websocket import connection_manager
from ...config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def process_new_issues(db: AsyncSession):
    """
    处理新的航班问题：获取、总结、更新和推送。
    """
    # logger.debug("Checking for new flight issues to process...") # <-- 将此行改为 DEBUG 级别

    result = await db.execute(
        select(FlightIssue).where(FlightIssue.status == 'new')
    )
    new_issues = result.scalars().all()

    if not new_issues:
        # logger.debug("No new issues found.") # <-- 将此行改为 DEBUG 级别，或者直接移除，因为没有新问题是常态
        return

    logger.info(f"Found {len(new_issues)} new issues to process.")  # <-- 这个日志是关键信息，保留为 INFO
    for issue in new_issues:
        try:
            issue.status = 'summarizing'
            db.add(issue)
            await db.commit()

            summary = await get_summary_from_llm(issue.reason, issue.callsign)

            issue.summary = summary
            issue.status = 'summarized'
            db.add(issue)
            await db.commit()
            await db.refresh(issue)

            logger.info(f"Successfully processed issue {issue.id} for flight {issue.callsign}.")

            push_data = {
                "id": issue.id,
                "callsign": issue.callsign,
                "summary": issue.summary,
                "reason": issue.reason,
                "sobt": issue.sobt.isoformat() if issue.sobt else None,
            }
            await connection_manager.broadcast(push_data)

        except Exception as e:
            logger.error(f"Failed to process issue {issue.id}. Error: {e}", exc_info=True)
            issue.status = 'failed'
            db.add(issue)
            await db.commit()


async def run_issue_processor_periodically():
    """
    一个独立的、周期性运行的处理任务。
    """
    from ...database.connection import AsyncSessionLocal
    logger.info("Issue processor background task started.")
    while True:
        try:
            async with AsyncSessionLocal() as session:
                await process_new_issues(session)
        except Exception as e:
            logger.error(f"An unexpected error occurred in the issue processor loop: {e}", exc_info=True)

        await asyncio.sleep(settings.PROCESSOR_INTERVAL_SECONDS)