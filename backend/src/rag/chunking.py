from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


def create_text_splitter() -> RecursiveCharacterTextSplitter:
    """
    Cria o divisor de documentos.
    """

    return RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        add_start_index=True,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )


def split_documents(
    documents: list[Document],
) -> list[Document]:
    """
    Divide os documentos em chunks.

    Os metadados originais são preservados.
    """

    if not documents:
        raise ValueError(
            "Nenhum documento foi fornecido para divisão."
        )

    splitter = create_text_splitter()

    chunks = splitter.split_documents(documents)

    chunks_validos = [
        chunk
        for chunk in chunks
        if chunk.page_content.strip()
    ]

    if not chunks_validos:
        raise ValueError(
            "A divisão dos documentos não produziu chunks válidos."
        )

    return chunks_validos