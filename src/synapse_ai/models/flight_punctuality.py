# src/synapse_ai/models/flight_punctuality.py

from sqlalchemy import Column, String, BigInteger, DateTime, Integer
from ..database.connection import Base


class FlightPunctuality(Base):
    """
    航班准点率结果表 dsp_flight_punctuality 的 SQLAlchemy 模型。
    """
    __tablename__ = 'dsp_flight_punctuality'
    __table_args__ = {'extend_existing': True}

    id = Column(BigInteger, primary_key=True)
    flightKey = Column(String(100), nullable=False)
    callSign = Column(String(40))
    sobt = Column(String(20))
    sibt = Column(String(20))
    depAp = Column(String(8))
    arrAp = Column(String(8))

    # 核心状态字段
    isCancelled = Column(Integer)
    isDelayed = Column(Integer)
    isDepartureNormal = Column(Integer)
    isClearanceNormal = Column(Integer)
    arrivalStatus = Column(Integer)

    # 时间戳
    updateTime = Column(DateTime)