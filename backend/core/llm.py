from core.config import (
    ANTHROPIC_API_KEY,
    GOOGLE_API_KEY,
    GROQ_API_KEY,
    LLM_PROVIDER,
    OPENAI_API_KEY,
)
from core.logger import get_logger

logger = get_logger(__name__)
_llm_instance = None


def get_llm():
    """Return a cached LangChain chat model for the configured LLM_PROVIDER."""
    global _llm_instance
    if _llm_instance is not None:
        return _llm_instance

    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq

        _llm_instance = ChatGroq(model="llama-3.3-70b-versatile", api_key=GROQ_API_KEY)
    elif LLM_PROVIDER == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        _llm_instance = ChatGoogleGenerativeAI(model="gemini-2.5-flash", api_key=GOOGLE_API_KEY)
    elif LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI

        _llm_instance = ChatOpenAI(model="gpt-4o-mini", api_key=OPENAI_API_KEY)
    elif LLM_PROVIDER == "anthropic":
        from langchain_anthropic import ChatAnthropic

        _llm_instance = ChatAnthropic(model="claude-sonnet-4-6", api_key=ANTHROPIC_API_KEY)
    else:
        logger.warning(f"Unknown LLM_PROVIDER '{LLM_PROVIDER}', falling back to Groq")
        from langchain_groq import ChatGroq

        _llm_instance = ChatGroq(model="llama-3.3-70b-versatile", api_key=GROQ_API_KEY)

    return _llm_instance
