# src/synapse_ai/scheduler/jobs.py
import asyncio
import json
import logging
from datetime import datetime, timedelta
from sqlalchemy import select, or_, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from ..database.connection import AsyncSessionLocal
from ..models import FlightIssue, FlightPunctuality

logger = logging.getLogger(__name__)


def robust_strptime(date_string: Optional[str]) -> Optional[datetime]:
    if not date_string: return None
    formats = ['%Y%m%d%H%M', '%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S', '%Y%m%d%H%M%S']
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    logger.warning(f"Could not parse date string '{date_string}' with any known format.")
    return None


async def fetch_flight_issues_job():
    """
    定时任务，从 dsp_flight_punctuality 表中提取不正常航班，
    并存入 flight_issues 表。
    """
    logger.info("Executing scheduled job: fetch_flight_issues_job from punctuality table...")

    async with AsyncSessionLocal() as session:
        try:
            now = datetime.now()
            five_minutes_ago = now - timedelta(minutes=5)

            conditions = or_(
                FlightPunctuality.isCancelled == 1,
                FlightPunctuality.isDelayed == 1,
                FlightPunctuality.isDepartureNormal == 0,
                FlightPunctuality.isClearanceNormal == 0,
                FlightPunctuality.arrivalStatus == 0
            )

            # 1. 第一次查询：获取所有潜在的问题航班
            stmt = select(FlightPunctuality).where(
                FlightPunctuality.updateTime.between(five_minutes_ago, now),
                conditions
            )
            result = await session.execute(stmt)
            problem_flights = result.scalars().all()

            if not problem_flights:
                logger.info("No abnormal flights found in the last 5 minutes.")
                return

            logger.info(f"Found {len(problem_flights)} potential abnormal flights. Checking for duplicates...")

            # --- **性能优化点** ---
            # 2. 提取所有潜在问题的唯一标识符 (flightKey, updateTime)
            potential_issue_identifiers = {
                (flight.flightKey, flight.updateTime.isoformat()) for flight in problem_flights
            }

            # 3. 第二次查询：一次性查出这些标识符中有哪些已经存在于 flight_issues 表中
            # 使用 tuple_().in_() 进行高效的批量查询
            existing_check_stmt = select(
                FlightIssue.raw_data['flightKey'].as_string(),
                FlightIssue.raw_data['sourceUpdateTime'].as_string()
            ).where(
                tuple_(
                    FlightIssue.raw_data['flightKey'].as_string(),
                    FlightIssue.raw_data['sourceUpdateTime'].as_string()
                ).in_(potential_issue_identifiers)
            )

            existing_result = await session.execute(existing_check_stmt)
            existing_identifiers = set(existing_result.all())

            # 4. 在内存中计算出真正需要新增的航班
            new_flights_to_process = [
                flight for flight in problem_flights
                if (flight.flightKey, flight.updateTime.isoformat()) not in existing_identifiers
            ]

            if not new_flights_to_process:
                logger.info("All found issues were already processed. Nothing to add.")
                return

            logger.info(f"Found {len(new_flights_to_process)} genuinely new issues to add.")

            # 5. 仅为新航班生成插入对象
            new_issues_to_add = []
            for flight in new_flights_to_process:
                reasons = []
                if flight.isCancelled == 1: reasons.append("航班已取消")
                if flight.isDelayed == 1: reasons.append("航班延误")
                if flight.isDepartureNormal == 0: reasons.append("起飞不正常")
                if flight.isClearanceNormal == 0: reasons.append("放行不正常")
                if flight.arrivalStatus == 0: reasons.append("到港不正常")
                reason_str = "；".join(reasons) if reasons else "检测到航班状态异常"

                new_issue = FlightIssue(
                    callsign=flight.callSign,
                    sobt=robust_strptime(flight.sobt),
                    sibt=robust_strptime(flight.sibt),
                    depap=flight.depAp,
                    arrap=flight.arrAp,
                    reason=reason_str,
                    raw_data={
                        "flightKey": flight.flightKey,
                        "source_id": flight.id,
                        "sourceUpdateTime": flight.updateTime.isoformat() if flight.updateTime else None,
                        "details": {
                            "isCancelled": flight.isCancelled,
                            "isDelayed": flight.isDelayed,
                            "isDepartureNormal": flight.isDepartureNormal,
                            "isClearanceNormal": flight.isClearanceNormal,
                            "arrivalStatus": flight.arrivalStatus
                        }
                    }
                )
                new_issues_to_add.append(new_issue)

            if new_issues_to_add:
                session.add_all(new_issues_to_add)
                await session.commit()
                logger.info(f"Successfully added {len(new_issues_to_add)} new flight issues to the database.")

        except Exception as e:
            logger.error(f"An error occurred in fetch_flight_issues_job: {e}", exc_info=True)
            await session.rollback()

    logger.info("Scheduled job fetch_flight_issues_job finished.")