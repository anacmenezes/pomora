import os
from functools import lru_cache

from langchain_openai import OpenAIEmbeddings

from .config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embeddings() -> OpenAIEmbeddings:
    """
    Inicializa e reutiliza o modelo de embeddings.

    Requer OPENAI_API_KEY configurada no .env.
    """

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError(
            "OPENAI_API_KEY não encontrada. "
            "Verifique a configuração do arquivo .env."
        )

    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
    )