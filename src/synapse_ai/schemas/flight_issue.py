# src/synapse_ai/schemas/flight_issue.py
from pydantic import BaseModel

class FlightIssueUpdateResponse(BaseModel):
    """
    更新航班问题状态后的响应模型。
    """
    id: int
    is_displayed: bool
    status: str

    class Config:
        from_attributes = True # <-- 修改这里，将 orm_mode 改为 from_attributes