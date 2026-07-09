from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError


def handle_llm_error(error: Exception) -> None:
    """
    Print a user-friendly message for common Gemini API errors.
    """

    if isinstance(error, ChatGoogleGenerativeAIError):
        message = str(error)

        if "RESOURCE_EXHAUSTED" in message:
            print("\n❌ Gemini API quota exceeded.")
            print("Please wait for your quota to reset or use a different API key.")
            return

        if "429" in message:
            print("\n❌ Too many requests sent to Gemini.")
            return

    print(f"\n❌ Unexpected LLM error:\n{error}")