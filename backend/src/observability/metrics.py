
from collections import defaultdict
from contextlib import contextmanager
from threading import Lock
from time import perf_counter
from typing import Iterator


class MetricsRegistry:
    """
    Armazena métricas de execução do POMORA em memória.
    """

    def __init__(self):
        self._lock = Lock()
        self._metrics = defaultdict(
            lambda: {
                "total_executions": 0,
                "successful_executions": 0,
                "failed_executions": 0,
                "total_duration_ms": 0.0,
                "max_duration_ms": 0.0,
                "input_tokens": 0,
                "output_tokens": 0,
            }
        )

    def registrar_execucao(
        self,
        nome: str,
        duracao_ms: float,
        sucesso: bool,
    ) -> None:
        with self._lock:
            metricas = self._metrics[nome]

            metricas["total_executions"] += 1

            if sucesso:
                metricas["successful_executions"] += 1
            else:
                metricas["failed_executions"] += 1

            metricas["total_duration_ms"] += duracao_ms

            metricas["max_duration_ms"] = max(
                metricas["max_duration_ms"],
                duracao_ms,
            )

    def registrar_tokens(
        self,
        nome: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
    ) -> None:
        with self._lock:
            metricas = self._metrics[nome]

            metricas["input_tokens"] += input_tokens
            metricas["output_tokens"] += output_tokens

    def obter_metricas(self) -> dict:
        with self._lock:
            resultado = {}

            for nome, metricas in self._metrics.items():
                dados = metricas.copy()

                total = dados["total_executions"]

                dados["average_duration_ms"] = (
                    dados["total_duration_ms"] / total
                    if total
                    else 0.0
                )

                resultado[nome] = dados

            return resultado

    def resetar(self) -> None:
        with self._lock:
            self._metrics.clear()


metrics_registry = MetricsRegistry()


@contextmanager
def medir_execucao(nome: str) -> Iterator[None]:
    """
    Mede duração e resultado de uma execução.
    """

    inicio = perf_counter()
    sucesso = False

    try:
        yield
        sucesso = True

    finally:
        duracao_ms = (perf_counter() - inicio) * 1000

        metrics_registry.registrar_execucao(
            nome=nome,
            duracao_ms=duracao_ms,
            sucesso=sucesso,
        )


def registrar_tokens(
    nome: str,
    input_tokens: int = 0,
    output_tokens: int = 0,
) -> None:
    """
    Registra o consumo de tokens de uma execução.
    """

    metrics_registry.registrar_tokens(
        nome=nome,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
    )


def obter_metricas() -> dict:
    """Retorna todas as métricas registradas."""

    return metrics_registry.obter_metricas()
