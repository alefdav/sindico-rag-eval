"""Confere o conjunto de avaliação contra a base. Usa só a biblioteca padrão.

Uso: python avaliacao/validar_perguntas.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TIPOS = {"com_resposta", "sem_resposta", "ambigua"}


def ler_artigos(doc: str) -> dict[str, str]:
    texto = (RAIZ / "base" / f"{doc}.md").read_text(encoding="utf-8")
    texto = re.sub(r"^#.*$", "", texto, flags=re.M)
    partes = re.split(r"^\*\*Art\. (\d+)\.\*\* ", texto, flags=re.M)
    numeros = [int(n) for n in partes[1::2]]
    assert numeros == list(range(1, len(numeros) + 1)), f"{doc}: numeração com falha"
    return {f"{doc}:{n}": corpo.strip() for n, corpo in zip(numeros, partes[2::2])}


def main() -> int:
    artigos = ler_artigos("convencao") | ler_artigos("regimento")
    base = "\n".join(artigos.values()).lower()
    linhas = (RAIZ / "avaliacao" / "perguntas.jsonl").read_text(encoding="utf-8").splitlines()
    perguntas = [json.loads(linha) for linha in linhas if linha.strip()]
    erros = []

    if len({p["id"] for p in perguntas}) != len(perguntas):
        erros.append("há id repetido")
    for p in perguntas:
        if p["tipo"] not in TIPOS or p["conjunto"] not in {"ajuste", "teste"}:
            erros.append(f"{p['id']}: tipo ou conjunto inválido")
        for e in p["evidencias"]:
            if e["trecho"] not in artigos.get(e["artigo"], ""):
                erros.append(f"{p['id']}: trecho não encontrado em {e['artigo']}")
        if p["tipo"] == "sem_resposta":
            if p["evidencias"] or not p.get("termos_ausentes"):
                erros.append(f"{p['id']}: sem_resposta pede termos_ausentes e nenhuma evidência")
            for termo in p.get("termos_ausentes", []):
                if termo.lower() in base:
                    erros.append(f"{p['id']}: termo '{termo}' existe na base")
        elif len(p["evidencias"]) < (2 if p["tipo"] == "ambigua" else 1):
            erros.append(f"{p['id']}: faltam evidências")

    print(f"Artigos: {len(artigos)} | palavras na base: {len(base.split())}")
    print(f"Perguntas: {len(perguntas)}")
    for (conjunto, tipo), n in sorted(Counter((p["conjunto"], p["tipo"]) for p in perguntas).items()):
        print(f"  {conjunto:7} {tipo:13} {n}")
    for erro in erros:
        print("ERRO", erro)
    print("FALHOU" if erros else "OK")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
