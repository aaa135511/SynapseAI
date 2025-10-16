# src/synapse_ai/models/flight_aggregation.py

from sqlalchemy import Column, String, BigInteger, DateTime, Integer
from ..database.connection import Base


class FlightAggregation(Base):
    """
    数据源表 dsp_flight_aggregation 的 SQLAlchemy 模型。
    只映射了问题监测逻辑中需要的字段。
    """
    __tablename__ = 'dsp_flight_aggregation'
    __table_args__ = {'extend_existing': True}

    id = Column(BigInteger, primary_key=True)
    flightKey = Column(String(100), nullable=False)
    callSign = Column(String(40))
    sobt = Column(String(20))
    sibt = Column(String(20))
    depAp = Column(String(8))
    arrAp = Column(String(8))

    # FPLA 相关字段
    fplaPScheduleStatus = Column(String(10))
    fplaPCNLReason = Column(String(20))

    # FODC 相关字段
    fodcATOT = Column(String(20))
    fodcActualALNAP = Column(String(8))

    # 时间戳
    updateTime = Column(DateTime)

    # 新增字段以支持更精确的业务逻辑
    isSameDayOrigin = Column(Integer)  # 是否当日始发航班
    depTaxiDuration = Column(Integer)  # 标准滑出时间（分钟）