"""
Módulo RAG do POMORA.

Responsável por:
- Carregar documentos.
- Dividir documentos em chunks.
- Gerar embeddings.
- Armazenar vetores no FAISS.
- Recuperar informações relevantes.
"""

from .pipeline import (
    ingest_documents,
    retrieve_documents,
    retrieve_context,
)

__all__ = [
    "ingest_documents",
    "retrieve_documents",
    "retrieve_context",
]