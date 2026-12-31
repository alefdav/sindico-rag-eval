"""Leitura dos documentos e as duas estratégias de divisão em trechos."""
import re
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCUMENTOS = {"convencao": "Convenção", "regimento": "Regimento Interno"}
TITULO_ARTIGO = re.compile(r"^\*\*Art\. (\d+)\.\*\*", re.M)
TITULO_CAPITULO = re.compile(r"^## (.+)$", re.M)


@dataclass(frozen=True)
class Artigo:
    id: str  # exemplo: "regimento:12"
    capitulo: str
    texto: str
    inicio: int
    fim: int


@dataclass(frozen=True)
class Trecho:
    id: str
    texto: str  # o que é indexado e o que vai para o modelo
    artigos: tuple[str, ...]  # artigos que o trecho cobre, no todo ou em parte


def ler_documento(doc: str) -> str:
    return (RAIZ / "base" / f"{doc}.md").read_text(encoding="utf-8")


def ler_artigos(doc: str) -> list[Artigo]:
    bruto = ler_documento(doc)
    marcas = list(TITULO_ARTIGO.finditer(bruto))
    capitulos = list(TITULO_CAPITULO.finditer(bruto))
    cortes = sorted([m.start() for m in marcas] + [c.start() for c in capitulos] + [len(bruto)])
    artigos = []
    for m in marcas:
        fim = next(c for c in cortes if c > m.start())
        capitulo = [c.group(1) for c in capitulos if c.start() < m.start()][-1]
        texto = bruto[m.start():fim].replace("**", "").strip()
        artigos.append(Artigo(f"{doc}:{m.group(1)}", capitulo, texto, m.start(), fim))
    return artigos


def trechos_por_artigo() -> list[Trecho]:
    """Estratégia A: um trecho por artigo, com documento e capítulo no cabeçalho."""
    return [
        Trecho(a.id, f"{DOCUMENTOS[doc]}. {a.capitulo}\n{a.texto}", (a.id,))
        for doc in DOCUMENTOS
        for a in ler_artigos(doc)
    ]


def trechos_por_janela(tamanho: int = 800, sobreposicao: int = 200) -> list[Trecho]:
    """Estratégia B: janela fixa em caracteres, sem olhar a estrutura do texto."""
    trechos = []
    for doc, nome in DOCUMENTOS.items():
        bruto, artigos = ler_documento(doc), ler_artigos(doc)
        for i, inicio in enumerate(range(0, len(bruto) - sobreposicao, tamanho - sobreposicao)):
            fim = min(inicio + tamanho, len(bruto))
            cobertos = tuple(a.id for a in artigos if a.inicio < fim and a.fim > inicio)
            texto = bruto[inicio:fim].replace("**", "").strip()
            trechos.append(Trecho(f"{doc}#{i}", f"{nome}.\n{texto}", cobertos))
    return trechos
