# src/synapse_ai/config/settings.py

from pydantic_settings import BaseSettings
from functools import lru_cache
from pydantic import computed_field


class Settings(BaseSettings):
    APP_NAME: str = "SynapseAI"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # 数据库连接设置
    DB_HOST: str
    DB_PORT: int = 3306
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    SQLALCHEMY_ECHO: bool = False  # 默认关闭SQLAlchemy日志

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """
        为 MySQL/MariaDB 构建异步数据库 URL。
        """
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    # 安全设置
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALLOWED_ORIGINS: list[str] = ["*"]

    # AI 模型服务配置
    AI_API_BASE_URL: str = "https://ai.fly4.xyz/api/v1"
    AI_API_KEY: str = "OPEN-TEST-0606"
    AI_MODEL_NAME: str = "deepseek-v3"
    AI_MODEL_TEMPERATURE: float = 0.3  # <-- 新增：模型温度

    AI_REQUEST_TIMEOUT_SECONDS: int = 30

    # 后台任务配置
    PROCESSOR_INTERVAL_SECONDS: int = 10  # <-- 新增：问题处理器轮询间隔

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    # 打印一条消息以确认配置已加载（仅用于调试）
    print("Loading settings from .env file...")
    return Settings()