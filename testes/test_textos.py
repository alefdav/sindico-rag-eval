from rag.textos import ler_artigos, ler_documento, trechos_por_artigo, trechos_por_janela


def test_le_todos_os_artigos():
    assert len(ler_artigos("convencao")) == 40
    assert len(ler_artigos("regimento")) == 44


def test_artigo_nao_invade_o_proximo_capitulo():
    artigo = ler_artigos("regimento")[2]
    assert artigo.id == "regimento:3"
    assert artigo.texto.endswith("2 horas por dia.")


def test_artigos_de_mesmo_numero_nao_se_confundem():
    ids = [t.id for t in trechos_por_artigo()]
    assert "convencao:12" in ids and "regimento:12" in ids
    assert len(ids) == len(set(ids)) == 84


def test_janelas_cobrem_o_documento_ate_o_fim():
    trechos = [t for t in trechos_por_janela() if t.id.startswith("regimento")]
    assert trechos[-1].texto.endswith(ler_documento("regimento").strip()[-40:])
    assert {a for t in trechos for a in t.artigos} == {a.id for a in ler_artigos("regimento")}
