
from contextvars import ContextVar
from contextlib import contextmanager
from uuid import uuid4
from typing import Iterator


thread_id_var: ContextVar[str | None] = ContextVar(
    "thread_id",
    default=None,
)

correlation_id_var: ContextVar[str | None] = ContextVar(
    "correlation_id",
    default=None,
)


@contextmanager
def contexto_execucao(thread_id: str) -> Iterator[dict[str, str]]:
    """
    Cria e mantém o contexto de observabilidade de uma execução.
    """

    correlation_id = str(uuid4())

    thread_token = thread_id_var.set(thread_id)
    correlation_token = correlation_id_var.set(correlation_id)

    try:
        yield {
            "thread_id": thread_id,
            "correlation_id": correlation_id,
        }
    finally:
        thread_id_var.reset(thread_token)
        correlation_id_var.reset(correlation_token)


def obter_contexto() -> dict[str, str | None]:
    """
    Recupera os identificadores da execução atual.
    """

    return {
        "thread_id": thread_id_var.get(),
        "correlation_id": correlation_id_var.get(),
    }
