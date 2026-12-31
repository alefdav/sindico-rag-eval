"""Juiz automático. Não sabe qual configuração gerou a resposta."""
from pydantic import BaseModel

from rag.llm import Resposta, chamar

MODELO = "claude-opus-5-6"

SISTEMA = """Você avalia respostas de um assistente de condomínio. Julgue dois pontos separados.

"fiel": verdadeiro se toda afirmação da resposta sobre as regras do condomínio se apoia nos trechos. Falso se houver qualquer regra, valor, prazo ou exceção que não esteja neles. Ignore a resposta esperada neste ponto. Orientar a procurar a administração não conta como afirmação.

"correta": verdadeiro se a resposta chega à mesma conclusão da resposta esperada, sem contradizê-la. Detalhes a mais ou a menos não importam se a conclusão prática for a mesma. Quando a resposta esperada pede esclarecimento ou recusa, a resposta precisa fazer isso.

Responda apenas com JSON:
{"motivo": "uma frase curta", "fiel": true, "correta": true}"""


class Veredito(BaseModel):
    motivo: str
    fiel: bool
    correta: bool


def julgar(via: str, pergunta: str, contexto: str, resposta: str, esperada: str) -> Resposta:
    usuario = (
        f"<trechos>\n{contexto}\n</trechos>\n\n<pergunta>{pergunta}</pergunta>\n"
        f"<resposta>{resposta}</resposta>\n<resposta_esperada>{esperada}</resposta_esperada>"
    )
    return chamar(via, MODELO, SISTEMA, usuario, Veredito)
