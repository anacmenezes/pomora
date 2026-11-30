from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_community.vectorstores import FAISS

from .config import RETRIEVER_TOP_K


def create_retriever(
    vectorstore: FAISS,
    k: int | None = None,
) -> BaseRetriever:
    """
    Cria um retriever baseado em similaridade semântica.
    """

    quantidade = k if k is not None else RETRIEVER_TOP_K

    if quantidade <= 0:
        raise ValueError(
            "A quantidade de documentos deve ser positiva."
        )

    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": quantidade,
        },
    )


def search_documents(
    retriever: BaseRetriever,
    query: str,
) -> list[Document]:
    """
    Recupera os documentos mais relevantes
    para uma pergunta.
    """

    if not query or not query.strip():
        raise ValueError(
            "A consulta de busca não pode estar vazia."
        )

    return retriever.invoke(query.strip())