# src/synapse_ai/database/init_db.py
import datetime
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from .connection import engine, Base
from ..models.flight_issue import FlightIssue

logger = logging.getLogger(__name__)

async def init_db() -> None:
    """
    在应用启动时初始化数据库。
    - 安全地创建所有定义的表（如果它们不存在）。
    """
    async with engine.begin() as conn:
        logger.info("Checking and creating tables if they do not exist...")
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Tables checked/created successfully.")

async def populate_mock_data(session: AsyncSession) -> None:
    """
    如果 flight_issues 表为空，则填充模拟数据。
    """
    result = await session.execute(select(FlightIssue).limit(1))
    if result.scalars().first() is not None:
        logger.info("Mock data already exists in 'flight_issues' table. Skipping population.")
        return

    logger.info("Populating 'flight_issues' table with mock data...")
    mock_issues = [
        FlightIssue(
            callsign="CES123",
            sobt=datetime.datetime.fromisoformat("2025-10-28T14:30:00"),
            sibt=datetime.datetime.fromisoformat("2025-10-28T16:45:00"),
            depap="ZSSS",
            arrap="ZBAA",
            reason="由于目的地机场天气原因，预计延误2小时。",
            raw_data={"source": "system_a", "priority": "high"},
            is_displayed=False,
            status="new",
        ),
        FlightIssue(
            callsign="CSN456",
            sobt=datetime.datetime.fromisoformat("2025-10-28T15:00:00"),
            sibt=datetime.datetime.fromisoformat("2025-10-28T17:10:00"),
            depap="ZGGG",
            arrap="ZSPD",
            reason="机械故障正在排查，起飞时间待定。",
            raw_data={"source": "system_b", "code": 7701},
            is_displayed=False,
            status="new",
        ),
    ]
    session.add_all(mock_issues)
    await session.commit()
    logger.info("Mock data populated successfully.")