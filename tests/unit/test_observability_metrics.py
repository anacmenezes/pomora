
from backend.src.observability.metrics import (
    MetricsRegistry,
    medir_execucao,
    registrar_tokens,
    obter_metricas,
)


def test_registra_execucao_com_sucesso():
    registry = MetricsRegistry()

    registry.registrar_execucao(
        nome="professora",
        duracao_ms=150.0,
        sucesso=True,
    )

    metricas = registry.obter_metricas()["professora"]

    assert metricas["total_executions"] == 1
    assert metricas["successful_executions"] == 1
    assert metricas["failed_executions"] == 0
    assert metricas["total_duration_ms"] == 150.0


def test_registra_execucao_com_falha():
    registry = MetricsRegistry()

    registry.registrar_execucao(
        nome="professora",
        duracao_ms=200.0,
        sucesso=False,
    )

    metricas = registry.obter_metricas()["professora"]

    assert metricas["failed_executions"] == 1
    assert metricas["successful_executions"] == 0


def test_calcula_duracao_media():
    registry = MetricsRegistry()

    registry.registrar_execucao("marcia", 100.0, True)
    registry.registrar_execucao("marcia", 300.0, True)

    metricas = registry.obter_metricas()["marcia"]

    assert metricas["average_duration_ms"] == 200.0
    assert metricas["max_duration_ms"] == 300.0


def test_registra_consumo_de_tokens():
    registry = MetricsRegistry()

    registry.registrar_tokens(
        nome="professora",
        input_tokens=500,
        output_tokens=200,
    )

    metricas = registry.obter_metricas()["professora"]

    assert metricas["input_tokens"] == 500
    assert metricas["output_tokens"] == 200


def test_medir_execucao_registra_sucesso():
    registry = MetricsRegistry()

    with medir_execucao("teste"):
        pass

    # O context manager utiliza o registry global.
    assert obter_metricas()["teste"]["successful_executions"] >= 1


def test_reseta_metricas():
    registry = MetricsRegistry()

    registry.registrar_execucao("marcia", 100.0, True)
    registry.resetar()

    assert registry.obter_metricas() == {}
