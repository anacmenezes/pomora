
from langchain_core.documents import Document

from .config import RETRIEVER_TOP_K
from .loaders import load_documents
from .chunking import split_documents
from .embeddings import get_embeddings
from .vectorstore import (
    create_faiss_index,
    load_faiss_index,
)
from .retriever import (
    create_retriever,
    search_documents,
)


def ingest_documents() -> dict[str, int | str]:
    """
    Executa o pipeline completo de ingestão:

    1. Carrega os documentos.
    2. Divide em chunks.
    3. Gera embeddings.
    4. Cria o índice FAISS.
    5. Persiste o índice.
    """

    documents = load_documents()

    if not documents:
        raise ValueError(
            "Nenhum documento PDF, TXT ou MD foi encontrado "
            "em data/rag/documents."
        )

    chunks = split_documents(documents)

    embeddings = get_embeddings()

    create_faiss_index(
        chunks=chunks,
        embeddings=embeddings,
    )

    return {
        "documents_loaded": len(documents),
        "chunks_created": len(chunks),
        "index_status": "created",
    }


def retrieve_documents(
    query: str,
    k: int | None = None,
) -> list[Document]:
    """
    Carrega o índice FAISS e recupera
    os documentos relevantes para a consulta.
    """

    if not query or not query.strip():
        raise ValueError("A consulta de recuperação não pode ser vazia.")

    embeddings = get_embeddings()

    vectorstore = load_faiss_index(
        embeddings=embeddings,
    )

    retriever = create_retriever(
        vectorstore=vectorstore,
        k=k,
    )

    return search_documents(
        retriever=retriever,
        query=query,
    )


def format_context(
    documents: list[Document],
) -> str:
    """
    Formata os documentos recuperados
    para utilização no contexto dos agentes.
    """

    if not documents:
        return "Nenhuma informação relevante foi encontrada."

    partes = []

    for indice, documento in enumerate(documents, start=1):

        fonte = documento.metadata.get(
            "source",
            "Fonte não identificada",
        )

        pagina = documento.metadata.get("page")

        referencia = f"Fonte: {fonte}"

        if pagina is not None:
            try:
                referencia += f" | Página: {int(pagina) + 1}"
            except (TypeError, ValueError):
                referencia += f" | Página: {pagina}"

        partes.append(
            f"[Documento {indice}]\n"
            f"{referencia}\n\n"
            f"{documento.page_content}"
        )

    return "\n\n---\n\n".join(partes)


def extract_sources(
    documents: list[Document],
) -> list[dict[str, str | int | None]]:
    """
    Extrai as fontes dos documentos recuperados.

    Evita repetir a mesma fonte e página
    quando houver mais de um chunk correspondente.
    """

    sources = []
    seen = set()

    for document in documents:

        source = document.metadata.get(
            "source",
            "Fonte não identificada",
        )

        page = document.metadata.get("page")

        if page is not None:
            try:
                page = int(page) + 1
            except (TypeError, ValueError):
                page = str(page)

        key = (source, page)

        if key in seen:
            continue

        seen.add(key)

        sources.append({
            "source": str(source),
            "page": page,
        })

    return sources


def retrieve_with_sources(
    query: str,
    k: int | None = None,
) -> dict[str, list | str]:
    """
    Recupera documentos e retorna:

    - Contexto textual para a agente.
    - Relação das fontes recuperadas.
    - Quantidade de trechos recuperados.
    """

    documents = retrieve_documents(
        query=query,
        k=k if k is not None else RETRIEVER_TOP_K,
    )

    return {
        "context": format_context(documents),
        "sources": extract_sources(documents),
        "documents_retrieved": len(documents),
    }


def retrieve_context(
    query: str,
    k: int | None = None,
) -> str:
    """
    Mantém a interface anterior de recuperação textual.
    """

    result = retrieve_with_sources(
        query=query,
        k=k,
    )

    return result["context"]
