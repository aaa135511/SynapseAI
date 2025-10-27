# src/synapse_ai/models/flight_issue.py
import datetime
from sqlalchemy import (
    Column, Integer, String, DateTime, Text, JSON, Boolean, func
)
# 只需要从 connection 导入 Base 即可
from ..database.connection import Base

class FlightIssue(Base):
    """
    航班异常问题表模型
    """
    __tablename__ = "flight_issues"
    # 增加 extend_existing=True 是一个好习惯，防止在不同地方重复加载模型时报错
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    callsign = Column(String(50), nullable=False, comment="航班号")
    sobt = Column(DateTime, nullable=True, comment="计划起飞时间")
    sibt = Column(DateTime, nullable=True, comment="计划降落时间")
    depap = Column(String(10), nullable=True, comment="计划起飞机场")
    arrap = Column(String(10), nullable=True, comment="计划降落机场")
    reason = Column(Text, nullable=True, comment="异常原因")
    raw_data = Column(JSON, nullable=True, comment="数据原始信息")

    # 扩展字段
    summary = Column(Text, nullable=True, comment="AI总结的摘要")
    status = Column(String(50), default="new", nullable=False,
                    comment="处理状态 (new, summarizing, summarized, failed)")

    is_displayed = Column(Boolean, default=False, nullable=False, comment="是否已在前端展示")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    def __repr__(self):
        return f"<FlightIssue(id={self.id}, callsign='{self.callsign}')>"