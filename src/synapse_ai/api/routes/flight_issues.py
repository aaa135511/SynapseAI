# src/synapse_ai/api/routes/flight_issues.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...database.connection import get_db
from ...models.flight_issue import FlightIssue
from ...schemas.flight_issue import FlightIssueUpdateResponse

router = APIRouter()

@router.post(
    "/{issue_id}/displayed",
    response_model=FlightIssueUpdateResponse,
    summary="标记航班问题为已展示",
)
async def mark_issue_as_displayed(
    issue_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    当前端成功展示一条航班问题摘要后，调用此接口，
    将数据库中对应记录的 is_displayed 字段更新为 True。
    """
    # 查找问题
    result = await db.execute(select(FlightIssue).where(FlightIssue.id == issue_id))
    issue = result.scalars().first()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Issue with id {issue_id} not found",
        )

    # 更新状态并保存
    issue.is_displayed = True
    db.add(issue)
    await db.commit()
    await db.refresh(issue)

    return issue