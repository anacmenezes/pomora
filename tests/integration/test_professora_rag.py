from types import SimpleNamespace

from backend.src.graph.planning import planning_nodes
from backend.src.schemas.request import UserRequest


def _user_request() -> UserRequest:
    return UserRequest(
        escolaridade="educacao_infantil",
        ano_serie="crianças de 5 anos",
        modalidade="coletiva",
        quantidade_criancas=10,
        necessidades_adaptacoes="Não informado",
        tema_semana="fundo do mar",
        objetivo_aprendizagem="Desenvolver a coordenação motora fina e ampla.",
        preferencias_materiais=[],
        restricoes_materiais=[],
        idioma="pt-BR",
        curriculo_regiao="Brasil",
    )


def test_professora_recebe_contexto_rag_e_retorna_fontes(monkeypatch):
    user_request = _user_request()
    contexto = "[Documento 1] Coordenação motora fina e ampla."
    fontes = [{"source": "coordenacao_motora.pdf.pdf", "page": 1}]
    chamada_retriever = {}
    chamada_professora = {}
    professora_output = SimpleNamespace(atividades_diarias=[1, 2, 3, 4, 5])

    def fake_retrieve(query):
        chamada_retriever["query"] = query
        return {
            "context": contexto,
            "sources": fontes,
            "documents_retrieved": 4,
        }

    def fake_generate(entrada, contexto_rag=""):
        chamada_professora["entrada"] = entrada
        chamada_professora["contexto_rag"] = contexto_rag
        return professora_output

    monkeypatch.setattr(planning_nodes, "retrieve_with_sources", fake_retrieve)
    monkeypatch.setattr(
        planning_nodes, "gerar_planejamento_pedagogico", fake_generate
    )

    resultado = planning_nodes.executar_professora(
        {"user_request": user_request}
    )

    assert "fundo do mar" in chamada_retriever["query"]
    assert user_request.objetivo_aprendizagem in chamada_retriever["query"]
    assert chamada_professora["entrada"].user_request == user_request
    assert chamada_professora["contexto_rag"] == contexto
    assert resultado["professora_output"] is professora_output
    assert resultado["rag_documents_retrieved"] == 4
    assert resultado["rag_sources"] == fontes


def test_professora_recebe_contexto_vazio_quando_nada_e_recuperado(monkeypatch):
    user_request = _user_request()
    chamada_professora = {}

    monkeypatch.setattr(
        planning_nodes,
        "retrieve_with_sources",
        lambda query: {
            "context": "Nenhuma informação relevante foi encontrada.",
            "sources": [],
            "documents_retrieved": 0,
        },
    )

    def fake_generate(entrada, contexto_rag=""):
        chamada_professora["contexto_rag"] = contexto_rag
        return SimpleNamespace(atividades_diarias=[1, 2, 3, 4, 5])

    monkeypatch.setattr(
        planning_nodes, "gerar_planejamento_pedagogico", fake_generate
    )

    resultado = planning_nodes.executar_professora(
        {"user_request": user_request}
    )

    assert chamada_professora["contexto_rag"] == (
        "Nenhuma informação relevante foi encontrada."
    )
    assert resultado["rag_documents_retrieved"] == 0
    assert resultado["rag_sources"] == []
