Testei 5 formas de fazer uma IA responder dúvidas de condomínio. Nenhuma cumpriu todas as metas que defini antes de medir.

O teste: 84 artigos fictícios de convenção e regimento, e 30 perguntas no tom do morador, como "posso furar a parede no sábado de manhã?". A IA precisa responder, citar o artigo e recusar quando a regra não existe.

O que os números mostraram:

• RAG com um trecho por artigo: 17 de 18 respostas certas, US$ 0,010 por pergunta
• O mesmo com reranking: 18 de 18, mas a busca passou de 0,1 s para 4,6 s em CPU
• Documento inteiro no prompt, sem RAG: 18 de 18, a US$ 0,037 por pergunta
• As 5 recusaram todas as 7 perguntas sem resposta na base

Minha conclusão: com uma base deste tamanho, eu começaria sem RAG. Ele custou 3,7 vezes menos por pergunta e faz mais sentido quando a base cresce.

Se eu não tivesse medido a opção mais simples, teria defendido a mais complexa.

Limites: projeto pessoal, documentos fictícios, uma execução, juiz automático e nenhum uso por moradores.

Para mim, levar IA para a operação de um cliente começa assim: combinar a meta, medir e mostrar também o que não funcionou.

Qual métrica você exigiria antes de colocar isso no ar?

#RAG #EngenhariaDeIA
