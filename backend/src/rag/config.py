import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")


def resolve_path(value: str) -> Path:
    """
    Resolve caminhos absolutos ou relativos à raiz do projeto.
    """
    path = Path(value).expanduser()

    if path.is_absolute():
        return path

    return PROJECT_ROOT / path

DOCUMENTS_DIR = resolve_path(
    os.getenv(
        "RAG_DOCUMENTS_DIR",
        "data/rag/documents",
    )
)

FAISS_INDEX_DIR = resolve_path(
    os.getenv(
        "RAG_INDEX_DIR",
        "data/rag/faiss_index",
    )
)

EMBEDDING_MODEL = os.getenv(
    "OPENAI_EMBEDDING_MODEL",
    "text-embedding-3-small",
)

CHUNK_SIZE = int(
    os.getenv("RAG_CHUNK_SIZE", "1000")
)

CHUNK_OVERLAP = int(
    os.getenv("RAG_CHUNK_OVERLAP", "150")
)

if CHUNK_SIZE <= 0:
    raise ValueError("RAG_CHUNK_SIZE deve ser positivo.")

if CHUNK_OVERLAP < 0 or CHUNK_OVERLAP >= CHUNK_SIZE:
    raise ValueError(
        "RAG_CHUNK_OVERLAP deve ser maior ou igual a zero "
        "e menor que RAG_CHUNK_SIZE."
    )

RETRIEVER_TOP_K = int(
    os.getenv("RAG_TOP_K", "4")
)

if RETRIEVER_TOP_K <= 0:
    raise ValueError("RAG_TOP_K deve ser positivo.")

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
}


def create_rag_directories() -> None:
    """
    Cria os diretórios necessários para o RAG.
    """
    DOCUMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    FAISS_INDEX_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )