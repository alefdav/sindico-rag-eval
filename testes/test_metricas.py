import pytest

from rag.avaliar import p95, razao
from rag.llm import extrair_json
from rag.responder import Citacao, Saida, conferir_citacoes


def saida(situacao, *citacoes):
    return Saida(situacao=situacao, resposta="x", citacoes=[Citacao(documento=d, artigo=a) for d, a in citacoes])


def test_citacao_do_documento_errado_e_invalida():
    assert conferir_citacoes(saida("respondida", ("regimento", 12)), {"regimento:12"}) == (["regimento:12"], True)
    assert conferir_citacoes(saida("respondida", ("convencao", 12)), {"regimento:12"})[1] is False


def test_resposta_sem_citacao_e_invalida_mas_recusa_nao():
    assert conferir_citacoes(saida("respondida"), {"regimento:12"})[1] is False
    assert conferir_citacoes(saida("sem_base"), {"regimento:12"})[1] is True


def test_p95_usa_o_posto_mais_proximo():
    assert p95(list(range(1, 31))) == 29
    assert p95([7]) == 7


def test_razao():
    assert razao([True, False]) == "50% (1/2)"
    assert razao([]) == "não se aplica"


def test_extrair_json():
    assert extrair_json('```json\n{"a": 1}\n```') == '{"a": 1}'
    with pytest.raises(ValueError):
        extrair_json("nada")
