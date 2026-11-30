from pathlib import Path

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
)

from .config import (
    DOCUMENTS_DIR,
    SUPPORTED_EXTENSIONS,
    create_rag_directories,
)


def carregar_pdf(caminho: Path) -> list[Document]:
    """
    Carrega um documento PDF.

    Cada página é transformada em um Document.
    """
    loader = PyPDFLoader(str(caminho))

    return loader.load()


def carregar_texto(caminho: Path) -> list[Document]:
    """
    Carrega arquivos TXT ou Markdown.
    """
    loader = TextLoader(
        str(caminho),
        encoding="utf-8",
    )

    return loader.load()


def load_documents(
    directory: Path | None = None,
) -> list[Document]:
    """
    Carrega todos os documentos suportados
    encontrados no diretório informado.

    Formatos:
    - PDF
    - TXT
    - MD

    Retorna uma lista de Documents com metadados.
    """

    create_rag_directories()

    base_dir = directory or DOCUMENTS_DIR

    if not base_dir.exists():
        raise FileNotFoundError(
            f"Diretório de documentos não encontrado: {base_dir}"
        )

    arquivos = sorted(
        caminho
        for caminho in base_dir.rglob("*")
        if caminho.is_file()
        and caminho.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    documentos: list[Document] = []

    for caminho in arquivos:

        extensao = caminho.suffix.lower()

        if extensao == ".pdf":
            documentos_carregados = carregar_pdf(caminho)

        elif extensao in {".txt", ".md"}:
            documentos_carregados = carregar_texto(caminho)

        else:
            continue

        caminho_relativo = caminho.relative_to(
            base_dir
        ).as_posix()

        for documento in documentos_carregados:

            documento.metadata["source"] = caminho_relativo

            documento.metadata["file_name"] = (
                caminho.name
            )

            documento.metadata["file_type"] = extensao

            documentos.append(documento)

    return documentos