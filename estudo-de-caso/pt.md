# RAG para regras de condomínio: 5 configurações medidas, nenhuma perfeita

Projeto pessoal, com documentos fictícios e avaliação offline. Não há uso por moradores.

## Situação

O morador quer saber se pode furar a parede no sábado, e a resposta está em um artigo de um documento que quase ninguém abre. O síndico vira o buscador do prédio e, se responder de memória, pode errar uma regra que gera multa.

## Tarefa

Coube a mim criar um módulo que responde em linguagem simples, cita o artigo e recusa quando a regra não existe. O ponto de partida foi meu projeto pessoal Secretária do síndico, um assistente de WhatsApp. O módulo foi medido à parte, sem integração com o WhatsApp.

Antes de medir, registrei as metas no repositório:

| Métrica | Meta |
|---|---|
| Artigo certo entre os 5 trechos recuperados | >= 90% |
| Fidelidade ao trecho | >= 95% |
| Recusa correta | >= 85% |
| Recusa indevida | <= 10% |
| Latência p95 | <= 8 s |
| Custo por pergunta | <= US$ 0,03 |

## Ação

- **Base fictícia com armadilhas.** São 84 artigos. Convenção e regimento têm um "Art. 12" cada, então a citação exige documento e número.
- **40 perguntas no tom do morador.** 24 têm resposta, 9 não têm e 7 são ambíguas. Usei 10 para ajuste e deixei 30 para o teste.
- **Um trecho por artigo contra janela fixa.** Queria saber se respeitar a estrutura do documento ajuda. Também testei uma janela menor, de 400 caracteres, só na busca do ajuste. Descartei porque não melhorou o acerto.
- **Com e sem reranking.** O reranking relê 20 candidatos e escolhe 5. Medi o ganho e o tempo que ele custa.
- **Documento inteiro no prompt, sem busca.** A base é pequena e cabe. Sem essa comparação, eu não saberia se o RAG se justifica.
- **Citação conferida por código.** O programa verifica se o artigo citado estava entre os que o modelo recebeu.
- **Uma medição corrigida.** No ajuste, as configurações rodaram em blocos e a latência saiu distorcida: o prompt cinco vezes maior parecia o mais rápido. Passei a embaralhar a ordem antes do teste.

## Resultado

30 perguntas de teste, uma execução:

| Métrica | Artigo | Artigo + reranking | Janela | Janela + reranking | Documento inteiro |
|---|---|---|---|---|---|
| Acerto da fonte | 87% (20/23) | 91% (21/23) | 87% (20/23) | 96% (22/23) | não se aplica |
| Resposta correta | 17/18 | 18/18 | 17/18 | 18/18 | 18/18 |
| Fidelidade | 100% | 96% | 100% | 100% | 100% |
| Recusa correta | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 |
| Recusa indevida | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| Latência p95 | 4,0 s | 8,2 s | 3,4 s | 13,5 s | 4,1 s |
| Custo por pergunta | US$ 0,010 | US$ 0,010 | US$ 0,015 | US$ 0,015 | US$ 0,037 |

**Nenhuma configuração cumpriu todas as metas.** Sem reranking, faltou acerto da fonte. Com reranking em CPU, a latência passou do limite. O documento inteiro acertou as 18 perguntas com resposta, mas estourou o custo.

**O erro mais útil** veio de uma pergunta dupla: "tô devendo condomínio, posso votar na assembleia? e reservar o salão?". Sem reranking, a busca trouxe só a regra do voto. O modelo respondeu essa parte e avisou que não achou a outra, em vez de inventar.

**Minha leitura:** para uma base deste tamanho, eu começaria pelo documento inteiro, que é mais simples e acertou tudo. O RAG por artigo custou 3,7 vezes menos por pergunta e ganha força quando a base cresce.

### Limites conhecidos

- São 30 perguntas e uma execução. Diferenças de uma ou duas perguntas podem ser acaso.
- Base e perguntas têm a mesma autoria, o que tende a facilitar a busca.
- Fidelidade e correção vêm de um juiz automático, sem revisão humana.
- A latência é a da máquina de teste. Em produção: não medido.

### O que eu faria a seguir em produção

1. Medir o documento inteiro com cache de prompt, que deve reduzir o custo. Não medido.
2. Rodar o reranking em GPU ou em serviço gerenciado. Não medido.
3. Separar perguntas duplas em duas buscas.
4. Trocar parte das perguntas por dúvidas reais, com consentimento e sem dados pessoais, e revisar os vereditos do juiz à mão.
