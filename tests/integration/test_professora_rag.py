
from backend.src.schemas.request import UserRequest
from backend.src.graph.planning.planning_nodes import executar_professora


def test_professora_com_rag():
    user_request = UserRequest(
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

    state = {
        "user_request": user_request,
    }

    resultado = executar_professora(state)
    assert resultado["rag_documents_retrieved"] > 0
    assert len(resultado["rag_sources"]) > 0

    print("\nTrechos recuperados:", resultado["rag_documents_retrieved"])
    print("Fontes utilizadas:")

    for fonte in resultado["rag_sources"]:
        print(fonte)

    planejamento = resultado["professora_output"]

    assert len(planejamento.atividades_diarias) == 5
    assert [atividade.dia for atividade in planejamento.atividades_diarias] == [
        1, 2, 3, 4, 5
    ]

    print("\nPlanejamento gerado com sucesso!")
    print("Objetivo geral:", planejamento.objetivo_geral)

    for atividade in planejamento.atividades_diarias:
        print(f"\nDia {atividade.dia}: {atividade.titulo}")
