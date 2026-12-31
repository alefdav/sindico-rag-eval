"""Chamada ao modelo por dois caminhos, com a mesma instrução.

api: SDK oficial da Anthropic, precisa de credencial de API.
cli: Claude Code sem interface, usa o login já feito em `claude`.
"""
import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel, ValidationError

# Preço público em US$ por milhão de tokens (entrada, saída), consultado em 2026-12.
PRECOS = {"claude-opus-5-5": (4.0, 20.0), "claude-opus-5-6": (4.0, 20.0)}


@dataclass
class Resposta:
    dados: BaseModel
    ms: float
    tokens_entrada: int  # inclui os lidos e gravados em cache
    tokens_saida: int
    custo: float  # preço de tabela, como se não houvesse cache


def extrair_json(texto: str) -> str:
    inicio, fim = texto.find("{"), texto.rfind("}")
    if inicio < 0 or fim < inicio:
        raise ValueError(f"resposta sem JSON: {texto[:200]!r}")
    return texto[inicio : fim + 1]


def _cli(modelo: str, sistema: str, usuario: str) -> tuple[str, dict, float]:
    executavel = shutil.which("claude")
    if not executavel:
        raise RuntimeError("Claude Code não encontrado. Use --via api ou instale o claude.")
    # Pasta vazia e modo seguro: nenhuma configuração pessoal entra no prompt.
    with tempfile.TemporaryDirectory() as pasta:
        arquivo = Path(pasta) / "sistema.txt"
        arquivo.write_text(sistema, encoding="utf-8")
        r = subprocess.run(
            [executavel, "-p", "--safe-mode", "--strict-mcp-config", "--tools", "", "--model", modelo,
             "--effort", "low", "--system-prompt-file", str(arquivo), "--output-format", "json",
             "--no-session-persistence"],
            input=usuario, capture_output=True, text=True, encoding="utf-8", cwd=pasta, timeout=180,
            env={k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")},
        )
    if r.returncode:
        raise RuntimeError(f"claude saiu com {r.returncode}: {(r.stderr or r.stdout)[:300]}")
    saida = json.loads(r.stdout)
    if saida["is_error"] or saida["stop_reason"] != "end_turn":
        raise RuntimeError(f"resposta incompleta: {saida['stop_reason']}")
    if set(saida["modelUsage"]) != {modelo}:
        raise RuntimeError(f"outro modelo respondeu: {list(saida['modelUsage'])}")
    return saida["result"], saida["usage"], saida["duration_api_ms"]


def _api(modelo: str, sistema: str, usuario: str) -> tuple[str, dict, float]:
    import anthropic

    t0 = time.perf_counter()
    r = anthropic.Anthropic().messages.create(
        model=modelo, max_tokens=16000, system=sistema, output_config={"effort": "low"},
        messages=[{"role": "user", "content": usuario}],
    )
    ms = (time.perf_counter() - t0) * 1000
    if r.stop_reason != "end_turn":
        raise RuntimeError(f"resposta incompleta: {r.stop_reason}")
    return "".join(b.text for b in r.content if b.type == "text"), r.usage.model_dump(), ms


def chamar(via: str, modelo: str, sistema: str, usuario: str, formato: type[BaseModel]) -> Resposta:
    for tentativa in (1, 2):
        texto, uso, ms = (_cli if via == "cli" else _api)(modelo, sistema, usuario)
        try:
            dados = formato.model_validate_json(extrair_json(texto))
            break
        except (ValueError, ValidationError):
            if tentativa == 2:
                raise
    entrada = sum(uso.get(c) or 0 for c in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    preco = PRECOS[modelo]
    custo = (entrada * preco[0] + uso["output_tokens"] * preco[1]) / 1e6
    return Resposta(dados, ms, entrada, uso["output_tokens"], custo)
