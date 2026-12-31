# RAG for condo rules: 5 setups measured, none perfect

Personal project with fictional documents and offline evaluation. No residents use it. Documents and questions are in Brazilian Portuguese.

## Situation

A resident wants to know if they can drill a wall on Saturday, and the answer sits in one article of a document almost nobody opens. The building manager becomes the search engine and, when answering from memory, can get wrong a rule that leads to a fine.

## Task

My job was to build a module that answers in plain language, cites the article and refuses when no rule exists. The starting point was my personal project, a WhatsApp assistant for building managers. I measured the module on its own, without the WhatsApp integration.

I committed the targets to the repository before measuring anything:

| Metric | Target |
|---|---|
| Right article among the 5 retrieved chunks | >= 90% |
| Faithfulness to the retrieved text | >= 95% |
| Correct refusals | >= 85% |
| Wrong refusals | <= 10% |
| p95 latency | <= 8 s |
| Cost per question | <= US$ 0.03 |

## Action

- **A fictional document set with traps.** It has 84 articles. The bylaws and the house rules each have an "Article 12", so a citation needs both document and number.
- **40 questions in a resident's voice.** 24 have an answer, 9 do not and 7 are ambiguous. I used 10 for tuning and held out 30 for the test.
- **One chunk per article versus fixed windows.** I wanted to know if following the document structure helps. I also tried a smaller 400-character window, on tuning retrieval only, and dropped it because it did not improve results.
- **With and without reranking.** The reranker rereads 20 candidates and keeps 5. I measured both the gain and the time it costs.
- **The full document in the prompt, with no search.** The set is small enough to fit. Without this baseline I could not tell whether RAG was worth it.
- **Citations checked by code.** The program verifies that each cited article was among those the model received.
- **One measurement fixed.** During tuning, setups ran in blocks and latency came out distorted: the prompt that was five times larger looked fastest. I shuffled the order before the test.

## Result

30 test questions, one run:

| Metric | Article | Article + reranking | Window | Window + reranking | Full document |
|---|---|---|---|---|---|
| Right source retrieved | 87% (20/23) | 91% (21/23) | 87% (20/23) | 96% (22/23) | not applicable |
| Correct answer | 17/18 | 18/18 | 17/18 | 18/18 | 18/18 |
| Faithfulness | 100% | 96% | 100% | 100% | 100% |
| Correct refusals | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 |
| Wrong refusals | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| p95 latency | 4.0 s | 8.2 s | 3.4 s | 13.5 s | 4.1 s |
| Cost per question | US$ 0.010 | US$ 0.010 | US$ 0.015 | US$ 0.015 | US$ 0.037 |

**No setup met every target.** Without reranking, retrieval fell short. With reranking on CPU, latency went over the limit. The full document got all 18 answerable questions right but went over the cost target.

**The most useful failure** came from a double question: "I'm behind on my fees, can I vote at the assembly? And book the party room?" Without reranking, search returned only the voting rule. The model answered that part and said it could not find the other, instead of making one up.

**My read:** for a document set this small, I would start with the full document, which is simpler and got everything right. RAG by article cost 3.7 times less per question and makes more sense as the set grows.

### Known limits

- This is 30 questions and one run. Gaps of one or two questions may be chance.
- The same author wrote the documents and the questions, which tends to make retrieval easier.
- Faithfulness and correctness come from an automated judge, with no human review.
- Latency is from the test machine. In production: not measured.

### What I would do next in production

1. Measure the full document with prompt caching, which should lower its cost. Not measured.
2. Run the reranker on a GPU or a managed service. Not measured.
3. Split double questions into two searches.
4. Replace some questions with real ones, with consent and no personal data, and review the judge's verdicts by hand.
