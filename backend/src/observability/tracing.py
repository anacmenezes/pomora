
import os

from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()


def tracing_habilitado() -> bool:
    """Verifica se o rastreamento LangSmith está habilitado."""

    tracing = os.getenv("LANGSMITH_TRACING", "").lower()
    api_key = os.getenv("LANGSMITH_API_KEY")

    return tracing in {"true", "1", "yes"} and bool(api_key)


def obter_projeto_tracing() -> str:
    """Retorna o nome do projeto LangSmith."""

    return os.getenv("LANGSMITH_PROJECT", "pomora")


def obter_status_tracing() -> dict[str, str | bool]:
    """Retorna o estado da configuração sem expor a chave."""

    return {
        "enabled": tracing_habilitado(),
        "project": obter_projeto_tracing(),
        "api_key_configured": bool(
            os.getenv("LANGSMITH_API_KEY")
        ),
    }
