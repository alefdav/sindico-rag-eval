# A jornada do projeto, da ideia ao resultado

Registro de como o Síndico RAG Eval foi construído: o que foi decidido, por quê, o que deu errado e o que os números mostraram. Tudo aconteceu em 31/12/2026, com o Claude Code executando e Alef David definindo o objetivo, as regras e as aprovações.

Projeto pessoal, documentos fictícios, avaliação offline, sem uso por moradores.

## 1. O ponto de partida

**Objetivo:** mostrar o trabalho de um Forward Deployed Engineer, que é levar IA para a operação de um cliente e provar com números que funciona.

**Problema escolhido:** o morador pergunta, a resposta está em um artigo da convenção ou do regimento, e o síndico vira o buscador do prédio.

**Regras fixadas no início:**
- nenhum documento, nome ou dado real;
- nenhuma métrica inventada: o que não foi medido aparece como "não medido";
- nenhuma afirmação de uso real por moradores;
- estudo de caso escrito só com números de execução reproduzível.

## 2. Decisões antes do código

| Decisão | Motivo | O que ficou de fora |
|---|---|---|
| Repositório novo e separado | O assistente de WhatsApp que inspirou o projeto não tinha busca em documentos, e misturar os dois dificultaria a reprodução | Módulo dentro do assistente |
| Base fictícia, 40 artigos de convenção e 44 de regimento | Zero dado real. Os dois documentos repetem números de artigo, o que obriga a citar documento e número | Modelo público pronto |
| Embeddings e reranking locais (`bge-m3`, `bge-reranker-v2-m3`) | Qualquer pessoa reproduz a busca sem chave e sem custo | Serviço pago |
| Resposta em JSON, com citação conferida por código | Citação errada em regra de condomínio é pior do que recusa | Confiar só no texto do modelo |
| Incluir "documento inteiro no prompt" como configuração | A base cabe no contexto. Sem isso, não daria para saber se o RAG se justifica | Comparar só variações de RAG |

As metas também foram escritas nessa fase, em [`criterios.md`](criterios.md), e entraram no primeiro commit, antes de qualquer medição.

## 3. As perguntas

São 40, no tom do morador: "posso furar a parede no sábado de manhã?".

- 24 com resposta, 9 sem resposta e 7 ambíguas.
- 10 para ajuste e 30 para teste. Só as 30 entram na tabela final.
- As perguntas sem resposta são quase acertos de propósito. A base fala de multa por atraso, mas não de parcelamento.
- Um validador confere se cada trecho de evidência existe, palavra por palavra, no artigo indicado.

## 4. A construção

O fluxo ficou assim:

```
pergunta → busca (20 candidatos) → reranking opcional → 5 trechos → resposta com citação → conferência por código → juiz automático
```

Sem reranking, a busca já devolve direto os 5 trechos.

Duas formas de dividir o texto foram comparadas: **um trecho por artigo** e **janela fixa** de 800 caracteres com 200 de sobreposição. Uma janela de 400 foi testada só na busca do conjunto de ajuste. Acertou o mesmo que a de 800 (7 de 8 sem reranking, 8 de 8 com ele) e foi descartada.

## 5. O que deu errado ou mudou no caminho

**Não havia chave de API.** A geração e o julgamento passaram a rodar pelo Claude Code sem interface, com configurações pessoais desligadas. O custo é calculado pelos tokens a preço de tabela. O caminho pela API existe no código, mas nunca foi executado.

**O reranking ficou caro em tempo.** Em CPU, levou de 5 a 10 segundos por pergunta já no ajuste. Os parâmetros não mudaram por causa disso, e o custo aparece no resultado.

**A primeira latência estava errada.** No ajuste, as configurações rodaram em blocos. O documento inteiro, com prompt cinco vezes maior, apareceu com mediana de 2,0 s, contra 5,4 s do trecho por artigo. O resultado não fazia sentido. A ordem passou a ser embaralhada, com semente fixa, e as medianas do teste ficaram em 2,3 s e 2,2 s.

**O critério escrito era mais duro do que a primeira tabela.** A tabela separava o acerto da fonte entre perguntas com resposta e ambíguas. A meta não fazia essa distinção, então o total foi incluído. Com ele, as duas configurações sem reranking caíram para 87% e ficaram abaixo da meta de 90%.

## 6. O resultado

30 perguntas de teste, uma execução. Em negrito, o que ficou fora da meta.

| Métrica | Meta | Artigo | Artigo + reranking | Janela | Janela + reranking | Documento inteiro |
|---|---|---|---|---|---|---|
| Acerto da fonte | >= 90% | **87%** | 91% | **87%** | 96% | não se aplica |
| Fidelidade (juiz) | >= 95% | 100% | 96% | 100% | 100% | 100% |
| Recusa correta | >= 85% | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 |
| Recusa indevida | <= 10% | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| Latência p95 | <= 8 s | 4,0 s | **8,2 s** | 3,4 s | **13,5 s** | 4,1 s |
| Custo por pergunta | <= US$ 0,03 | US$ 0,010 | US$ 0,010 | US$ 0,015 | US$ 0,015 | **US$ 0,037** |
| Resposta correta (juiz) | sem meta | 17/18 | 18/18 | 17/18 | 18/18 | 18/18 |

Nenhuma configuração cumpriu todas as metas.

**O erro que mais ensinou** foi uma pergunta dupla: "tô devendo condomínio, posso votar na assembleia? e reservar o salão?". Sem reranking, a busca trouxe só a regra do voto. O modelo respondeu essa parte e avisou que não encontrou a outra, sem inventar.

**O custo total** das duas execuções, com o juiz, foi de US$ 6,57 a preço de tabela.

## 7. O que ficou de aprendizado

1. **Medir a opção mais simples primeiro.** Para uma base deste tamanho, o documento inteiro acertou tudo. O RAG por artigo custou 3,7 vezes menos por pergunta e faz mais sentido quando a base cresce.
2. **Escrever a meta antes muda a conversa.** Sem ela, seria fácil anunciar "18 de 18" e esconder os 8,2 segundos.
3. **Desconfiar do número estranho.** O erro de latência apareceu porque o resultado contrariava o bom senso.
4. **Recusar bem conta tanto quanto acertar.** As cinco configurações recusaram as 7 perguntas sem resposta.

## 8. O que ainda não foi feito

- Repetir o teste. Com uma execução, diferenças de uma ou duas perguntas podem ser acaso.
- Revisão humana dos vereditos do juiz.
- Documento inteiro com cache de prompt, que pode mudar a conclusão sobre custo. Não medido.
- Reranking em GPU. Não medido.
- Execução pelo caminho da API.
- Integração com o WhatsApp e teste com perguntas reais.

## Linha do tempo

| Commit | Etapa |
|---|---|
| `f8b4f00` | Base ficticia, 40 perguntas e criterios definidos antes de medir |
| `7012258` | Busca, resposta com citacao, juiz e avaliacao em um comando |
| `cf11aa5` | Embaralha a ordem das chamadas para nao distorcer a latencia; resultado do ajuste |
| `9a17939` | Resultados do teste, README e estudo de caso em portugues e ingles |
