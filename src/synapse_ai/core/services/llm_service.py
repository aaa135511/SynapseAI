# src/synapse_ai/core/services/llm_service.py
import logging
from openai import AsyncOpenAI
from ...config.settings import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

client = AsyncOpenAI(
    api_key=settings.AI_API_KEY,
    base_url=settings.AI_API_BASE_URL,
)

async def get_summary_from_llm(issue_reason: str, callsign: str) -> str:
    """
    使用 AI 大模型为航班问题生成摘要。
    """
    prompt = f"""
    你是一个航空业专家，请根据以下航班异常信息，为运营人员生成一段简洁、专业的中文摘要。
    摘要应清晰地指出问题核心，并保持客观。

    航班号: {callsign}
    异常信息: "{issue_reason}"

    摘要:
    """

    try:
        chat_completion = await client.chat.completions.create(
            messages=[
                {"role": "user", "content": prompt}
            ],
            model=settings.AI_MODEL_NAME,
            stream=False,
            temperature=settings.AI_MODEL_TEMPERATURE, # <-- 使用配置项
        )
        summary = chat_completion.choices[0].message.content.strip()
        return summary
    except Exception as e:
        logger.error(f"Error calling LLM API for flight {callsign}: {e}")
        return f"为航班 {callsign} 生成摘要时出错。"