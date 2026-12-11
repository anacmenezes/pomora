
import logging
import sys

from pythonjsonlogger.json import JsonFormatter

from backend.src.observability.context import obter_contexto


class ContextoFilter(logging.Filter):
    """Adiciona os identificadores da execução aos registros."""

    def filter(self, record: logging.LogRecord) -> bool:
        contexto = obter_contexto()

        record.thread_id = contexto["thread_id"]
        record.correlation_id = contexto["correlation_id"]

        return True

def configurar_logger(
    nome: str = "pomora",
    nivel: int = logging.INFO,
) -> logging.Logger:
    """
    Configura um logger com saída estruturada em JSON.
    """

    logger = logging.getLogger(nome)
    logger.setLevel(nivel)

    if logger.handlers:
        return logger

    handler = logging.StreamHandler(sys.stdout)

    handler.addFilter(ContextoFilter())

    formatter = JsonFormatter(
        fmt=(
            "%(asctime)s %(levelname)s %(name)s %(message)s "
            "%(thread_id)s %(correlation_id)s"
        ),
        rename_fields={
            "asctime": "timestamp",
            "levelname": "level",
            "name": "logger",
        },
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False

    return logger


logger = configurar_logger()
