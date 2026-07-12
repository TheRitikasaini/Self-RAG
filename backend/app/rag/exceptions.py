from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError
from app.core.logger import logger

def handle_llm_error(error: Exception) -> None:
    """
    Print a user-friendly message for common Gemini API errors.
    """

    if isinstance(error, ChatGoogleGenerativeAIError):
        message = str(error)

        if "RESOURCE_EXHAUSTED" in message:
            logger.error("Gemini API quota exceeded")
            logger.info("Please wait for your quota to reset or use a different API key.")
            return

        if "429" in message:
            logger.error("Too many requests sent to Gemini.")
            return

    logger.error(f"\nUnexpected LLM error:\n{error}")