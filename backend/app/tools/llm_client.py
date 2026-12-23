from typing import Optional, Type, TypeVar
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from app.config import get_settings

T = TypeVar("T", bound=BaseModel)


class LLMConfigurationError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing or invalid so the platform never fakes AI execution."""


def get_gemini_llm(temperature: Optional[float] = None) -> ChatGoogleGenerativeAI:
    settings = get_settings()
    if not settings.gemini_configured:
        raise LLMConfigurationError(
            "GEMINI_API_KEY is not configured. Set a valid Google AI Studio key in your .env file "
            "to execute real Gemini-powered multi-agent workflows."
        )
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=settings.GEMINI_TEMPERATURE if temperature is None else temperature,
        max_retries=2,
    )


def invoke_structured_agent(
    system_prompt: str,
    user_prompt: str,
    schema: Type[T],
    temperature: Optional[float] = None,
) -> T:
    llm = get_gemini_llm(temperature=temperature)
    structured_llm = llm.with_structured_output(schema)
    result = structured_llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ])
    if not isinstance(result, schema):
        raise ValueError(f"Model returned unexpected payload instead of {schema.__name__}.")
    return result
