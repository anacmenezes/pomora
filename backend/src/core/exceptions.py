from __future__ import annotations

from functools import wraps
from typing import Any, Callable, TypeVar, cast

from openai import APIError
from pydantic import ValidationError


F = TypeVar("F", bound=Callable[..., Any])


class PomoraError(Exception):
    """Base para erros conhecidos da aplicação."""

    def __init__(
        self,
        message: str,
        *,
        code: str,
        component: str,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.component = component
        self.retryable = retryable


class InputValidationError(PomoraError):
    """Dados de entrada ou estado inválido."""


class AgentOutputValidationError(PomoraError):
    """Saída estruturada de um agente não respeitou o contrato."""


class ExternalServiceError(PomoraError):
    """Falha em serviço externo, como a API da OpenAI."""


class AgentExecutionError(PomoraError):
    """Falha inesperada durante a execução de um agente ou nó."""


class WorkflowExecutionError(PomoraError):
    """Falha inesperada na orquestração de um workflow."""


def _is_retryable_api_error(error: APIError) -> bool:
    """Indica falhas potencialmente transitórias da API do provedor."""
    status_code = getattr(error, "status_code", None)
    return status_code is None or status_code == 429 or status_code >= 500


def mapear_excecoes(
    component: str,
    *,
    workflow: bool = False,
) -> Callable[[F], F]:
    """
    Traduz exceções técnicas em erros tipados do POMORA.

    A exceção original permanece encadeada (`raise ... from exc`),
    permitindo diagnóstico interno sem expor detalhes ao usuário.
    """

    def decorator(function: F) -> F:
        @wraps(function)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return function(*args, **kwargs)
            except PomoraError:
                raise
            except ValidationError as exc:
                raise AgentOutputValidationError(
                    "Os dados produzidos não passaram pela validação.",
                    code="OUTPUT_VALIDATION_ERROR",
                    component=component,
                ) from exc
            except APIError as exc:
                raise ExternalServiceError(
                    "Não foi possível concluir uma operação em serviço externo.",
                    code="EXTERNAL_SERVICE_ERROR",
                    component=component,
                    retryable=_is_retryable_api_error(exc),
                ) from exc
            except (TimeoutError, ConnectionError) as exc:
                raise ExternalServiceError(
                    "O serviço externo não respondeu dentro do esperado.",
                    code="EXTERNAL_SERVICE_UNAVAILABLE",
                    component=component,
                    retryable=True,
                ) from exc
            except Exception as exc:
                error_type = WorkflowExecutionError if workflow else AgentExecutionError
                raise error_type(
                    "Ocorreu uma falha interna durante o processamento.",
                    code=(
                        "WORKFLOW_EXECUTION_ERROR"
                        if workflow
                        else "AGENT_EXECUTION_ERROR"
                    ),
                    component=component,
                ) from exc

        return cast(F, wrapper)

    return decorator
