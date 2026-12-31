I tested 5 ways to have AI answer condo rule questions. None met every target I set before measuring.

The test: 84 fictional articles of bylaws and house rules, plus 30 questions in a resident's voice, like "can I drill a wall on Saturday morning?". The AI has to answer, cite the article and refuse when no rule exists.

What the numbers showed:

• RAG with one chunk per article: 17 of 18 correct answers, US$ 0.010 per question
• Same setup with reranking: 18 of 18, but search went from 0.1 s to 4.6 s on CPU
• Full document in the prompt, no RAG: 18 of 18, at US$ 0.037 per question
• All 5 refused every one of the 7 questions with no answer in the documents

My conclusion: with a document set this small, I would start without RAG. It cost 3.7 times less per question and makes more sense as the set grows.

If I had not measured the simplest option, I would have argued for the most complex one.

Limits: personal project, fictional documents, one run, an automated judge and no use by residents.

To me, bringing AI into a customer's operation starts here: agree on the target, measure it, and show what did not work too.

Which metric would you require before shipping this?

#RAG #AIEngineering
