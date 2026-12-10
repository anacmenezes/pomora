import pytest
from pydantic import BaseModel, ValidationError

from backend.src.core.exceptions import (
    AgentExecutionError,
    AgentOutputValidationError,
    ExternalServiceError,
    PomoraError,
    WorkflowExecutionError,
    mapear_excecoes,
)


def test_preserva_excecao_tipada_sem_reempacotar():
    @mapear_excecoes("planning.professora")
    def executar():
        raise ExternalServiceError(
            "Falha externa.",
            code="EXTERNAL_SERVICE_ERROR",
            component="planning.professora",
            retryable=True,
        )

    with pytest.raises(ExternalServiceError) as captured:
        executar()

    assert captured.value.code == "EXTERNAL_SERVICE_ERROR"
    assert captured.value.retryable is True


def test_converte_erro_interno_de_agente():
    @mapear_excecoes("planning.assistente")
    def executar():
        raise RuntimeError("detalhe interno")

    with pytest.raises(AgentExecutionError) as captured:
        executar()

    assert captured.value.code == "AGENT_EXECUTION_ERROR"
    assert captured.value.component == "planning.assistente"
    assert "detalhe interno" not in str(captured.value)
    assert isinstance(captured.value.__cause__, RuntimeError)


def test_converte_erro_interno_de_workflow():
    @mapear_excecoes("pomora.workflow", workflow=True)
    def executar():
        raise RuntimeError("detalhe interno")

    with pytest.raises(WorkflowExecutionError) as captured:
        executar()

    assert captured.value.code == "WORKFLOW_EXECUTION_ERROR"


def test_converte_validation_error():
    class Payload(BaseModel):
        nome: str

    @mapear_excecoes("planning.professora")
    def executar():
        Payload.model_validate({})

    with pytest.raises(AgentOutputValidationError) as captured:
        executar()

    assert captured.value.code == "OUTPUT_VALIDATION_ERROR"
    assert isinstance(captured.value.__cause__, ValidationError)


def test_excecao_original_fica_encadeada():
    @mapear_excecoes("planning.revisora")
    def executar():
        raise ValueError("erro original")

    with pytest.raises(PomoraError) as captured:
        executar()

    assert captured.value.__cause__ is not None
