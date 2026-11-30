from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import FAISS

from .config import FAISS_INDEX_DIR
from .embeddings import get_embeddings


def create_faiss_index(
    chunks: list[Document],
    embeddings: Embeddings | None = None,
    index_dir: Path | None = None,
) -> FAISS:
    """
    Cria um índice FAISS a partir dos chunks
    e persiste o resultado localmente.
    """

    if not chunks:
        raise ValueError(
            "Não existem chunks para indexar."
        )

    embedding_model = embeddings or get_embeddings()

    destination = index_dir or FAISS_INDEX_DIR

    destination.mkdir(
        parents=True,
        exist_ok=True,
    )

    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model,
    )

    vectorstore.save_local(
        str(destination)
    )

    return vectorstore


def load_faiss_index(
    embeddings: Embeddings | None = None,
    index_dir: Path | None = None,
) -> FAISS:
    """
    Carrega um índice FAISS previamente persistido.

    O índice deve ter sido criado pela aplicação
    e estar em um diretório confiável.
    """

    embedding_model = embeddings or get_embeddings()

    source = index_dir or FAISS_INDEX_DIR

    arquivo_indice = source / "index.faiss"
    arquivo_metadata = source / "index.pkl"

    if not arquivo_indice.exists() or not arquivo_metadata.exists():
        raise FileNotFoundError(
            f"Índice FAISS não encontrado em: {source}. "
            "Execute a ingestão dos documentos primeiro."
        )

    return FAISS.load_local(
        folder_path=str(source),
        embeddings=embedding_model,
        allow_dangerous_deserialization=True,
    )