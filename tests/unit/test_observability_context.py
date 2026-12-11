from backend.src.observability.context import (
     contexto_execucao,
    obter_contexto,
)

def test_contexto_execucao_define_identificadores():
    with contexto_execucao("thread-123") as contexto:

        estado = obter_contexto()

        assert contexto["thread_id"] == "thread-123"
        assert estado["thread_id"] == "thread-123"

        assert estado["correlation_id"] is not None
        assert estado["correlation_id"] == contexto["correlation_id"]


def test_contexto_execucao_restaura_valores_anteriores():

    contexto_inicial = obter_contexto()

    with contexto_execucao("thread-456"):
        assert obter_contexto()["thread_id"] == "thread-456"

    assert obter_contexto() == contexto_inicial


def test_cada_execucao_gera_correlation_id_diferente():

    with contexto_execucao("thread-123") as primeira:
        correlation_id_1 = primeira["correlation_id"]

    with contexto_execucao("thread-123") as segunda:
        correlation_id_2 = segunda["correlation_id"]

    assert correlation_id_1 != correlation_id_2