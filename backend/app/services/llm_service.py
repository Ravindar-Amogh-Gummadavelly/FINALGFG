import google.generativeai as genai
import asyncio
import logging
import random
from typing import Optional

from config import settings

logger = logging.getLogger(__name__)

# Separate model caches for Analyze and Chat keys
_analyze_model_cache: dict = {}
_chat_model_cache: dict = {}
_configured_analyze_key: str = ""
_configured_chat_key: str = ""


def _get_model(model_name: str, use_chat_key: bool = False) -> Optional[genai.GenerativeModel]:
    """Get or create a Gemini model instance.
    
    Args:
        model_name: The Gemini model to use
        use_chat_key: If True, uses GOOGLE_API_KEY_CHAT; otherwise uses GOOGLE_API_KEY
    """
    global _configured_analyze_key, _configured_chat_key

    api_key = settings.GOOGLE_API_KEY_CHAT if use_chat_key else settings.GOOGLE_API_KEY

    if not api_key:
        logger.warning(f"{'Chat' if use_chat_key else 'Analyze'} API key not configured — LLM features disabled")
        return None

    cache = _chat_model_cache if use_chat_key else _analyze_model_cache
    configured_key_ref = _configured_chat_key if use_chat_key else _configured_analyze_key

    # Reconfigure if API key changed
    if configured_key_ref != api_key:
        cache.clear()
        if use_chat_key:
            _configured_chat_key = api_key
        else:
            _configured_analyze_key = api_key
        # Configure with the current key (note: genai.configure is global,
        # so we re-configure before each call if keys differ)
        genai.configure(api_key=api_key)
        logger.info(f"Gemini API configured for {'Chat' if use_chat_key else 'Analyze'}")

    # Always re-configure to make sure the right key is active
    genai.configure(api_key=api_key)

    if model_name not in cache:
        cache[model_name] = genai.GenerativeModel(model_name)
        logger.info(f"Gemini model '{model_name}' initialized for {'Chat' if use_chat_key else 'Analyze'}")

    return cache[model_name]


async def generate_sql(system_prompt: str, user_query: str, use_chat_key: bool = False) -> str:
    """Generate SQL with fast exponential backoff retries."""
    model = _get_model(settings.SQL_MODEL, use_chat_key=use_chat_key)
    if model is None:
        return ""

    # Re-configure to ensure the correct key is active
    api_key = settings.GOOGLE_API_KEY_CHAT if use_chat_key else settings.GOOGLE_API_KEY
    genai.configure(api_key=api_key)

    full_prompt = f"{system_prompt}\n\n=== USER QUERY ===\n{user_query}"

    max_attempts = 5
    base_delay = 2.0  # seconds — fast retries

    for attempt in range(max_attempts):
        try:
            response = await asyncio.wait_for(
                model.generate_content_async(
                    full_prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=settings.SQL_TEMPERATURE,
                        max_output_tokens=settings.SQL_MAX_TOKENS,
                    ),
                ),
                timeout=30.0,
            )
            return response.text.strip() if response.text else "ERROR: Generation failed"

        except (asyncio.TimeoutError, Exception) as e:
            error_msg = str(e)
            is_quota = "429" in error_msg or "quota" in error_msg.lower()
            is_retryable = is_quota or isinstance(e, asyncio.TimeoutError)

            if attempt < max_attempts - 1 and is_retryable:
                delay = base_delay * (2 ** attempt)
                jitter = delay * 0.3 * random.uniform(-1, 1)
                final_delay = min(15.0, max(1.0, delay + jitter))

                logger.warning(f"Gemini SQL attempt {attempt+1}/{max_attempts} failed ({error_msg}). Retrying in {final_delay:.1f}s...")
                await asyncio.sleep(final_delay)
                continue

            logger.error(f"Gemini SQL generation final failure after {attempt+1} attempts: {error_msg}")
            if is_quota:
                return f"ERROR_QUOTA: {error_msg}"
            if isinstance(e, asyncio.TimeoutError):
                return "ERROR_TIMEOUT: The model took too long to respond."
            return f"ERROR: {error_msg}"
    return "ERROR: Max attempts reached"


async def generate_insights(prompt: str, use_chat_key: bool = False) -> str:
    """Generate insights with fast exponential backoff retries."""
    model = _get_model(settings.INSIGHT_MODEL, use_chat_key=use_chat_key)
    if model is None:
        return ""

    # Re-configure to ensure the correct key is active
    api_key = settings.GOOGLE_API_KEY_CHAT if use_chat_key else settings.GOOGLE_API_KEY
    genai.configure(api_key=api_key)

    max_attempts = 5
    base_delay = 2.0  # seconds

    for attempt in range(max_attempts):
        try:
            response = await asyncio.wait_for(
                model.generate_content_async(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=settings.INSIGHT_TEMPERATURE,
                        max_output_tokens=settings.INSIGHT_MAX_TOKENS,
                    ),
                ),
                timeout=30.0,
            )
            return response.text.strip() if response.text else ""

        except (asyncio.TimeoutError, Exception) as e:
            error_msg = str(e)
            is_quota = "429" in error_msg or "quota" in error_msg.lower()
            is_retryable = is_quota or isinstance(e, asyncio.TimeoutError)

            if attempt < max_attempts - 1 and is_retryable:
                delay = base_delay * (2 ** attempt)
                jitter = delay * 0.3 * random.uniform(-1, 1)
                final_delay = min(15.0, max(1.0, delay + jitter))

                logger.warning(f"Gemini insight attempt {attempt+1}/{max_attempts} failed ({error_msg}). Retrying in {final_delay:.1f}s...")
                await asyncio.sleep(final_delay)
                continue

            logger.error(f"Gemini insight generation final failure after {attempt+1} attempts: {error_msg}")
            if is_quota:
                return f"ERROR_QUOTA: {error_msg}"
            if isinstance(e, asyncio.TimeoutError):
                return "ERROR_TIMEOUT: The model took too long to respond."
            return ""
    return ""


def is_configured() -> bool:
    """Check if at least one Gemini API key is set."""
    return bool(settings.GOOGLE_API_KEY or settings.GOOGLE_API_KEY_CHAT)
