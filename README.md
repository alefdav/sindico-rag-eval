# Síndico RAG Eval

Assistente que responde perguntas de moradores com base na convenção e no regimento interno, cita o artigo e recusa quando a base não tem a resposta. O foco é a avaliação: cinco configurações, 40 perguntas e metas escritas antes de medir.

Projeto pessoal de demonstração. Os documentos são fictícios, a avaliação é offline e não há uso por moradores.

## Resultado (30 perguntas de teste, uma execução)

| Métrica | Meta | Artigo | Artigo + reranking | Janela | Janela + reranking | Documento inteiro |
|---|---|---|---|---|---|---|
| Acerto da fonte, total | >= 90% | 87% (20/23) | 91% (21/23) | 87% (20/23) | 96% (22/23) | não se aplica |
| Fidelidade (juiz) | >= 95% | 100% | 96% | 100% | 100% | 100% |
| Recusa correta | >= 85% | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 |
| Recusa indevida | <= 10% | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| Latência p95 | <= 8 s | 4,0 s | 8,2 s | 3,4 s | 13,5 s | 4,1 s |
| Custo por pergunta | <= US$ 0,03 | US$ 0,010 | US$ 0,010 | US$ 0,015 | US$ 0,015 | US$ 0,037 |
| Resposta correta (juiz) | sem meta | 17/18 | 18/18 | 17/18 | 18/18 | 18/18 |

Nenhuma configuração cumpriu todas as metas. Tabela completa: [`resultados/teste/tabela.md`](resultados/teste/tabela.md). Cada resposta, com contexto e motivo do juiz: `resultados/teste/respostas.jsonl`.

## Como reproduzir

Requisitos: [uv](https://docs.astral.sh/uv/), cerca de 7 GB livres para os modelos de busca e uma credencial da Anthropic.

```bash
uv sync
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
uv run python -m rag.avaliar --via api --execucao minha-execucao
```

Quem já usa o Claude Code pode trocar por `--via cli`. **Os resultados publicados vieram de `--via cli`. O caminho `--via api` ainda não foi executado.** Uma execução completa custa cerca de US$ 5 a preço de tabela, com o juiz.

Sem credencial e sem custo:

```bash
uv run python -m rag.avaliar --so-tabela        # refaz a tabela das respostas salvas
uv run python avaliacao/validar_perguntas.py    # confere perguntas contra a base
uv run pytest                                   # testes
```

As respostas do modelo variam entre execuções, então espere números próximos, não idênticos.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `base/` | Convenção (40 artigos) e regimento (44 artigos) fictícios |
| `avaliacao/` | 40 perguntas com resposta esperada, artigo e trecho literal, mais o validador |
| `docs/criterios.md` | Metas e limites, escritos antes da primeira medição |
| `docs/jornada.md` | Decisões, erros e aprendizados do projeto, do início ao fim |
| `rag/` | Divisão em trechos, busca, resposta, juiz e avaliação |
| `resultados/` | Respostas e tabelas das execuções |
| `estudo-de-caso/` | Textos em português e inglês |

## Como cada número é medido

- **Acerto da fonte:** o trecho literal de todos os artigos esperados está nos 5 recuperados.
- **Fidelidade e resposta correta:** `claude-opus-5-6` como juiz, sem receber o nome da configuração (o tamanho do contexto pode dar pista). Não houve revisão humana dos vereditos.
- **Latência:** busca local em CPU mais o tempo de API informado pelo Claude Code, sem a abertura do programa. Quatro chamadas simultâneas, em ordem embaralhada.
- **Custo:** tokens vezes preço de tabela, sem desconto de cache e sem o juiz. Inclui a pequena sobrecarga de prompt do Claude Code.
- **Modelos:** resposta com `claude-opus-5-5`, esforço baixo. Busca com `bge-m3` e `bge-reranker-v2-m3`, com versões fixadas.

## Limites

- Base e perguntas têm a mesma autoria. A base é pequena, com cerca de 2,6 mil palavras.
- Com 30 perguntas e uma execução, diferenças de uma ou duas perguntas podem ser acaso.
- A execução de ajuste rodou em blocos por configuração, então a latência dela não serve para comparação.
