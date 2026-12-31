"""Roda a avaliação completa e grava a tabela.

Uso: uv run python -m rag.avaliar --via api|cli [--conjunto teste] [--execucao nome]
"""
import argparse
import json
import math
import random
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor

from rag.busca import FINAIS, Buscador
from rag.juiz import julgar
from rag.responder import conferir_citacoes, responder
from rag.textos import DOCUMENTOS, RAIZ, Trecho, ler_artigos, ler_documento, trechos_por_artigo, trechos_por_janela

CONFIGS = {
    "artigo": "Trecho por artigo",
    "artigo+rerank": "Trecho por artigo + reranking",
    "janela": "Janela fixa",
    "janela+rerank": "Janela fixa + reranking",
    "documento": "Documento inteiro, sem busca",
}


def carregar_perguntas(conjunto: str) -> list[dict]:
    linhas = (RAIZ / "avaliacao" / "perguntas.jsonl").read_text(encoding="utf-8").splitlines()
    return [p for p in map(json.loads, linhas) if p["conjunto"] == conjunto]


def documento_inteiro() -> list[Trecho]:
    return [
        Trecho(doc, ler_documento(doc).replace("**", ""), tuple(a.id for a in ler_artigos(doc)))
        for doc in DOCUMENTOS
    ]


def recuperar(perguntas: list[dict]) -> list[dict]:
    """Parte local, em sequência, para a latência não sofrer com concorrência."""
    buscador = Buscador()
    estrategias = {"artigo": trechos_por_artigo(), "janela": trechos_por_janela()}
    casos = []
    for config in CONFIGS:
        base, _, rerank = config.partition("+")
        for p in perguntas:
            if config == "documento":
                trechos, ms = documento_inteiro(), 0.0
            else:
                trechos, ms = buscador.buscar(p["pergunta"], estrategias[base], bool(rerank))
            achou = [any(e["trecho"] in t.texto for t in trechos) for e in p["evidencias"]]
            casos.append({
                "config": config, "id": p["id"], "tipo": p["tipo"], "pergunta": p["pergunta"],
                "esperada": p["resposta_esperada"], "artigos_esperados": [e["artigo"] for e in p["evidencias"]],
                "trechos": [t.id for t in trechos], "artigos_no_contexto": sorted({a for t in trechos for a in t.artigos}),
                "contexto": "\n\n".join(t.texto for t in trechos),
                "fonte_ok": None if config == "documento" or not achou else all(achou), "ms_busca": round(ms, 1),
            })
    return casos


def gerar_e_julgar(caso: dict, via: str) -> dict:
    r = responder(via, caso["pergunta"], caso["contexto"])
    citacoes, validas = conferir_citacoes(r.dados, set(caso["artigos_no_contexto"]))
    v = julgar(via, caso["pergunta"], caso["contexto"], r.dados.resposta, caso["esperada"])
    return caso | {
        "situacao": r.dados.situacao, "resposta": r.dados.resposta, "citacoes": citacoes, "citacoes_validas": validas,
        "ms_modelo": r.ms, "tokens_entrada": r.tokens_entrada, "tokens_saida": r.tokens_saida, "custo": r.custo,
        "fiel": v.dados.fiel, "correta": v.dados.correta, "motivo_juiz": v.dados.motivo, "custo_juiz": v.custo,
    }


def p95(valores: list[float]) -> float:
    ordenados = sorted(valores)
    return ordenados[math.ceil(0.95 * len(ordenados)) - 1]


def razao(itens: list[bool]) -> str:
    return f"{100 * sum(itens) / len(itens):.0f}% ({sum(itens)}/{len(itens)})" if itens else "não se aplica"


def resumir(casos: list[dict]) -> dict[str, str]:
    com = [c for c in casos if c["tipo"] == "com_resposta"]
    sem = [c for c in casos if c["tipo"] == "sem_resposta"]
    amb = [c for c in casos if c["tipo"] == "ambigua"]
    tempos = [c["ms_busca"] + c["ms_modelo"] for c in casos]
    return {
        "Acerto da fonte, total": razao([c["fonte_ok"] for c in com + amb if c["fonte_ok"] is not None]),
        "Acerto da fonte, com resposta": razao([c["fonte_ok"] for c in com if c["fonte_ok"] is not None]),
        "Acerto da fonte, ambíguas": razao([c["fonte_ok"] for c in amb if c["fonte_ok"] is not None]),
        "Fidelidade (juiz)": razao([c["fiel"] for c in casos if c["situacao"] != "sem_base"]),
        "Resposta correta (juiz)": razao([c["correta"] for c in com]),
        "Artigo certo citado": razao([set(c["artigos_esperados"]) <= set(c["citacoes"]) for c in com]),
        "Citação fora do contexto": razao([not c["citacoes_validas"] for c in casos]),
        "Recusa correta": razao([c["situacao"] == "sem_base" for c in sem]),
        "Recusa indevida": razao([c["situacao"] == "sem_base" for c in com]),
        "Ambígua bem tratada": razao([
            c["situacao"] == "esclarecer" or len(set(c["artigos_esperados"]) & set(c["citacoes"])) >= 2 for c in amb]),
        "Busca, mediana": f"{statistics.median(c['ms_busca'] for c in casos):.0f} ms",
        "Latência total, mediana": f"{statistics.median(tempos) / 1000:.1f} s",
        "Latência total, p95": f"{p95(tempos) / 1000:.1f} s",
        "Tokens de entrada, média": f"{statistics.mean(c['tokens_entrada'] for c in casos):.0f}",
        "Custo por pergunta": f"US$ {statistics.mean(c['custo'] for c in casos):.4f}",
    }


def tabela(casos: list[dict]) -> str:
    colunas = {nome: resumir([c for c in casos if c["config"] == config]) for config, nome in CONFIGS.items()}
    linhas = ["| Métrica | " + " | ".join(colunas) + " |", "|---" * (len(colunas) + 1) + "|"]
    for metrica in next(iter(colunas.values())):
        linhas.append(f"| {metrica} | " + " | ".join(c[metrica] for c in colunas.values()) + " |")
    return "\n".join(linhas) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--via", choices=["api", "cli"], default="api")
    ap.add_argument("--conjunto", choices=["ajuste", "teste"], default="teste")
    ap.add_argument("--execucao", help="nome da pasta em resultados/")
    ap.add_argument("--paralelo", type=int, default=4)
    ap.add_argument("--so-tabela", action="store_true", help="refaz a tabela das respostas salvas, sem chamar modelo")
    args = ap.parse_args()
    pasta = RAIZ / "resultados" / (args.execucao or args.conjunto)
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / "respostas.jsonl"

    prontos = {}
    if arquivo.exists():  # retoma de onde parou
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            c = json.loads(linha)
            prontos[c["config"], c["id"]] = c
    if args.so_tabela:
        texto = tabela(list(prontos.values()))
        (pasta / "tabela.md").write_text(texto, encoding="utf-8", newline="\n")
        print(texto)
        return 0
    casos = recuperar(carregar_perguntas(args.conjunto))
    faltam = [c for c in casos if (c["config"], c["id"]) not in prontos]
    # Ordem embaralhada com semente fixa: em blocos, a hora da chamada distorce a latência entre configurações.
    random.Random(42).shuffle(faltam)
    print(f"{len(casos)} casos, {len(faltam)} a rodar, {FINAIS} trechos por pergunta", flush=True)

    falhas = 0
    with ThreadPoolExecutor(args.paralelo) as pool, arquivo.open("a", encoding="utf-8", newline="\n") as f:
        futuros = {pool.submit(gerar_e_julgar, c, args.via): c for c in faltam}
        for futuro, c in futuros.items():
            try:
                feito = futuro.result()
            except Exception as e:
                falhas += 1
                print(f"FALHA {c['config']} {c['id']}: {e}", flush=True)
                continue
            prontos[c["config"], c["id"]] = feito
            f.write(json.dumps(feito, ensure_ascii=False) + "\n")
            f.flush()
    if falhas:
        print(f"{falhas} falhas. Rode de novo para completar. Tabela não gerada.")
        return 1
    texto = tabela([prontos[c["config"], c["id"]] for c in casos])
    (pasta / "tabela.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
