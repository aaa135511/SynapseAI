# src/synapse_ai/core/services/issue_processor_service.py
import asyncio
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ...models.flight_issue import FlightIssue
from .llm_service import get_summary_from_llm
from ...api.routes.websocket import connection_manager
from ...config.settings import get_settings
from ...database.connection import AsyncSessionLocal

logger = logging.getLogger(__name__)
settings = get_settings()


# --- 任务一：AI 总结器 (日志无修改) ---
async def summarize_new_issues_periodically():
    """
    后台任务：只负责查找 status='new' 的问题，调用 AI，并更新状态为 'summarized'。
    """
    logger.info("AI Summarizer background task started.")
    while True:
        try:
            async with AsyncSessionLocal() as db:
                stmt = select(FlightIssue).where(FlightIssue.status == 'new').limit(10)
                result = await db.execute(stmt)
                new_issues = result.scalars().all()

                if new_issues:
                    logger.info(f"[SUMMARIZER] Found {len(new_issues)} new issues to summarize.")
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
                            logger.info(f"[SUMMARIZER] Successfully summarized issue {issue.id}.")
                        except Exception as e:
                            logger.error(f"[SUMMARIZER] Failed to process new issue {issue.id}. Error: {e}",
                                         exc_info=True)
                            issue.status = 'failed'
                            db.add(issue)
                            await db.commit()
                            continue
        except Exception as e:
            logger.error(f"[SUMMARIZER] An unexpected error occurred in the loop: {e}", exc_info=True)

        await asyncio.sleep(settings.PROCESSOR_INTERVAL_SECONDS)


# --- 任务二：重推送器 (日志优化) ---
async def rebroadcast_issues_periodically():
    """
    后台任务：作为兜底机制，定期查找已总结但未被前端确认展示的问题，并进行广播。
    """
    logger.info("Re-broadcaster background task started.")
    while True:
        try:
            async with AsyncSessionLocal() as db:
                stmt = select(FlightIssue).where(
                    FlightIssue.status == 'summarized',
                    FlightIssue.is_displayed.is_(False)
                )
                result = await db.execute(stmt)
                issues_to_repush = result.scalars().all()

                if issues_to_repush:
                    # --- 关键日志优化点 ---
                    # 提取所有待重推问题的 ID，使其在日志中一目了然
                    issue_ids = [issue.id for issue in issues_to_repush]
                    logger.info(
                        f"[REBROADCASTER] Found {len(issue_ids)} unconfirmed issues to re-broadcast. IDs: {issue_ids}")

                    for issue in issues_to_repush:
                        push_data = {
                            "id": issue.id,
                            "callsign": issue.callsign,
                            "summary": issue.summary,
                            "reason": issue.reason,
                            "sobt": issue.sobt.isoformat() if issue.sobt else None,
                        }
                        await connection_manager.broadcast(push_data)

                    # --- 关键日志优化点：移除冗余的 "Finished" 日志 ---
                    # logger.info(f"[REBROADCASTER] Finished re-broadcasting {len(issues_to_repush)} issues.")

        except Exception as e:
            logger.error(f"[REBROADCASTER] An unexpected error occurred in the loop: {e}", exc_info=True)

        await asyncio.sleep(5)