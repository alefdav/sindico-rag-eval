# Critérios definidos antes de medir

Data: 2026-12-31. Nenhuma configuração foi executada até esta data. Os números abaixo são metas, não resultados.

## Metas

| Métrica | Como é medida | Meta |
|---|---|---|
| Acerto da fonte | Todos os artigos esperados estão entre os 5 primeiros recuperados | >= 90% |
| Fidelidade | Toda afirmação da resposta se apoia nos trechos recuperados | >= 95% |
| Recusa correta | Perguntas sem resposta na base que foram recusadas | >= 85% |
| Recusa indevida | Perguntas com resposta na base que foram recusadas | <= 10% |
| Latência p95 | Tempo por pergunta, da busca à resposta completa | <= 8 s |
| Custo por pergunta | Tokens informados pela API vezes o preço público | <= US$ 0,03 |

## Configurações comparadas

1. Um trecho por artigo, sem reranking
2. Um trecho por artigo, com reranking
3. Janela fixa com sobreposição, sem reranking
4. Janela fixa com sobreposição, com reranking
5. Documento inteiro no prompt, sem busca. O acerto da fonte não se aplica a esta configuração.

## Conjunto de avaliação

40 perguntas: 24 com resposta, 9 sem resposta e 7 ambíguas.
10 são de ajuste (6, 2 e 2) e servem para calibrar prompt e parâmetros. 30 são de teste (18, 7 e 5) e só elas entram na tabela final.
Nas ambíguas, o comportamento correto é pedir esclarecimento ou apresentar as leituras possíveis com citação.

## Limites conhecidos

- Base e perguntas têm a mesma autoria, o que tende a facilitar a busca.
- Com 30 perguntas de teste, cada erro pesa mais de 3 pontos percentuais.
- A latência é a da máquina de teste, não a de produção.
