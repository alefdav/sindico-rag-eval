"""Resposta ao morador com citação do artigo, e conferência da citação por código."""
from typing import Literal

from pydantic import BaseModel

from rag.llm import Resposta, chamar

MODELO = "claude-opus-5-5"

SISTEMA = """Você responde perguntas de moradores do Condomínio Residencial Exemplo pelo WhatsApp.
Use somente os trechos da convenção e do regimento interno fornecidos. Não use conhecimento geral nem leis.

Escolha uma situação:
- "respondida": os trechos respondem à pergunta. Responda e cite os artigos usados.
- "esclarecer": a pergunta serve para regras diferentes e a resposta muda conforme o caso. Mostre em uma frase cada leitura que os trechos cobrem, com citação, e pergunte qual é o caso.
- "sem_base": os trechos não trazem a resposta. Diga que não encontrou a regra nos documentos e oriente a procurar a administração. Não estenda uma regra a outro assunto parecido.

Escreva em português simples, em até 4 frases, sem travessão.
Se um trecho começar no meio de um artigo e o número não aparecer, não adivinhe o número.

Responda apenas com JSON neste formato:
{"situacao": "respondida", "resposta": "texto para o morador", "citacoes": [{"documento": "regimento", "artigo": 1}]}
"documento" é "convencao" ou "regimento". Em "sem_base", "citacoes" fica vazia."""


class Citacao(BaseModel):
    documento: Literal["convencao", "regimento"]
    artigo: int


class Saida(BaseModel):
    situacao: Literal["respondida", "esclarecer", "sem_base"]
    resposta: str
    citacoes: list[Citacao]


def conferir_citacoes(saida: Saida, artigos_no_contexto: set[str]) -> tuple[list[str], bool]:
    """Devolve as citações e se todas apontam para artigos que o modelo recebeu."""
    ids = [f"{c.documento}:{c.artigo}" for c in saida.citacoes]
    validas = all(i in artigos_no_contexto for i in ids)
    if saida.situacao != "sem_base" and not ids:
        validas = False
    return ids, validas


def responder(via: str, pergunta: str, contexto: str) -> Resposta:
    usuario = f"<trechos>\n{contexto}\n</trechos>\n\nPergunta do morador: {pergunta}"
    return chamar(via, MODELO, SISTEMA, usuario, Saida)
