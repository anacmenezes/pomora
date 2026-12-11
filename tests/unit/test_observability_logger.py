import json
import logging

from backend.src.observability.logger import configurar_logger
from backend.src.observability.context import contexto_execucao


def test_logger_registra_contexto_em_json(capsys):

    logger = configurar_logger(
        nome="teste_observabilidade",
        nivel=logging.INFO,
    )

    with contexto_execucao("thread-123") as contexto:
        logger.info("Teste de observabilidade")

    captured = capsys.readouterr()
    registro = json.loads(captured.out)

    assert registro["message"] == "Teste de observabilidade"
    assert registro["thread_id"] == "thread-123"
    assert registro["correlation_id"] == contexto["correlation_id"]
    assert registro["level"] == "INFO"