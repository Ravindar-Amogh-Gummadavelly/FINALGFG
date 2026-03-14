import google.generativeai as genai
import asyncio
import logging
from typing import Optional

from config import settings

logger = logging.getLogger(__name__)

_model_cache: dict = {}


def _get_model(model_name: str) -> Optional[genai.GenerativeModel]:
    """Get or create a Gemini model instance."""
    if not settings.GOOGLE_API_KEY:
        logger.warning("GOOGLE_API_KEY not configured — LLM features disabled")
        return None

    if model_name not in _model_cache:
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        _model_cache[model_name] = genai.GenerativeModel(model_name)
        logger.info(f"Gemini model '{model_name}' initialized")

    return _model_cache[model_name]


async def generate_sql(system_prompt: str, user_query: str) -> str:
    """Generate SQL from natural language using Gemini (deterministic)."""
    model = _get_model(settings.SQL_MODEL)
    if model is None:
        return ""

    try:
        full_prompt = f"{system_prompt}\n\n=== USER QUERY ===\n{user_query}"
        
        # Call LLM with a 20-second timeout to prevent backend / frontend hang
        response = await asyncio.wait_for(
            model.generate_content_async(
                full_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=settings.SQL_TEMPERATURE,
                    max_output_tokens=settings.SQL_MAX_TOKENS,
                ),
            ),
            timeout=20.0
        )
        return response.text.strip() if response.text else ""
    except asyncio.TimeoutError:
        logger.error("Gemini SQL generation timed out (20s)")
        return "ERROR_TIMEOUT: The model took too long to respond. Please try again."
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Gemini SQL generation failed: {error_msg}")
        if "429" in error_msg or "quota" in error_msg.lower():
            return f"ERROR_QUOTA: {error_msg}"
        return ""


async def generate_insights(prompt: str) -> str:
    """Generate narrative insights using Gemini (creative)."""
    model = _get_model(settings.INSIGHT_MODEL)
    if model is None:
        return ""

    try:
        # Call LLM with a 20-second timeout to prevent backend / frontend hang
        response = await asyncio.wait_for(
            model.generate_content_async(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=settings.INSIGHT_TEMPERATURE,
                    max_output_tokens=settings.INSIGHT_MAX_TOKENS,
                ),
            ),
            timeout=20.0
        )
        return response.text.strip() if response.text else ""
    except asyncio.TimeoutError:
        logger.error("Gemini insight generation timed out (20s)")
        return "ERROR_TIMEOUT: The model took too long to respond."
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Gemini insight generation failed: {error_msg}")
        if "429" in error_msg or "quota" in error_msg.lower():
            return f"ERROR_QUOTA: {error_msg}"
        return ""


def is_configured() -> bool:
    """Check if Gemini API key is set."""
    return bool(settings.GOOGLE_API_KEY)
