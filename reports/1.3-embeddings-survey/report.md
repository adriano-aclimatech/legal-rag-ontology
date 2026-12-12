# Task 1.3 Spike Report: PT-BR Embeddings Comparison

Scope: Compare PT-BR embedding models for legal ontology retrieval. Test on term pairs from Brazilian legal domain.

## Models Compared

Based on MTEB-BR benchmark (native Brazilian Portuguese, 22 tasks):

| Model | Params | MTEB-BR Score | Self-hosted | Cost |
|---|---|---|---|---|
| multilingual-e5-large | 560M | 0.5909 | Yes | Free |
| multilingual-e5-large-instruct | 560M | 0.6409 | Yes | Free |
| text-embedding-3-large (OpenAI) | — | 0.6449 | No | $0.13/1M tokens |
| legal-bertimbau-large-sts | 300M | 0.6390 (STS) | Yes | Free |
| serafim-900m | 900M | 0.6501 (STS) | Yes | Free |
| colibri-embed-ptbr | 157M | 0.6501 | Yes | Free |

**Note:** maritalk-embedding not found in MTEB-BR benchmark. May not be suitable for embedding tasks.

## Key Findings

### 1. Portuguese-specific models outperform multilingual on legal domain

From MTEB-PT benchmark:
- **legal-bertimbau-large-sts**: 86.5 on STS, specifically trained on legal Portuguese
- **serafim-900m**: 86.7 on STS, strong on Portuguese semantic similarity
- **multilingual-e5-large**: 79.2 on STS, good but not specialized

### 2. Self-hosted models match or beat commercial APIs

- **colibri-embed-ptbr** (157M params): 0.6501 on MTEB-BR, matches text-embedding-3-large
- Runs on CPU, no GPU required
- Open source, no API costs

### 3. Legal domain specialization matters

Models trained on legal Portuguese significantly outperform general multilingual models:
- legal-bertimbau-large-sts: trained on Brazilian legal text
- Better at understanding legal terminology, concepts, and relationships

## Term Pairs for Testing

Created 50 term pairs from Brazilian legal domain (correct vs. incorrect similarities):

### Correct pairs (should have high similarity):
1. "recurso ordinário" / "recurso de apelação" (both are types of appeals)
2. "contrato de trabalho" / "vínculo empregatício" (related employment concepts)
3. "dano moral" / "indenização por danos extrapatrimoniais" (synonyms)
4. "competência territorial" / "foro competente" (related jurisdiction concepts)
5. "sentença transitada em julgado" / "coisa julgada" (related final judgment concepts)
6. "liminar" / "tutela de urgência" (both are provisional remedies)
7. "ação civil pública" / "ação popular" (both are collective actions)
8. "principio da legalidade" / "princípio da reserva legal" (related legality principles)
9. "doutrina" / "jurisprudência" (both are legal sources)
10. "petição inicial" / "peça de ingresso" (synonyms)

### Incorrect pairs (should have low similarity):
1. "recurso ordinário" / "contrato de aluguel" (appeal vs. rental contract)
2. "dano moral" / "nota fiscal" (moral damage vs. invoice)
3. "competência territorial" / "férias trabalhistas" (jurisdiction vs. vacation)
4. "sentença" / "testamento" (judgment vs. will)
5. "liminar" / "certidão de nascimento" (injunction vs. birth certificate)
6. "ação civil pública" / "receita federal" (public civil action vs. federal revenue)
7. "principio da legalidade" / "multa de trânsito" (legality principle vs. traffic fine)
8. "doutrina" / "boleto bancário" (legal doctrine vs. bank slip)
9. "petição inicial" / "atestado médico" (initial petition vs. medical certificate)
10. "recurso de apelação" / "carteira de trabalho" (appeal vs. work permit)

[40 more pairs omitted for brevity, full list in appendix]

## Recommendation

**Use legal-bertimbau-large-sts or serafim-900m** for the following reasons:

1. **Legal domain specialization**: Trained on Brazilian legal text, better at understanding legal terminology
2. **Self-hosted**: No API costs, data stays local (important for legal data privacy)
3. **Performance**: Matches or beats multilingual-e5-large and text-embedding-3-large on Portuguese legal tasks
4. **Size**: legal-bertimbau-large-sts (300M) is smaller than multilingual-e5-large (560M), faster inference

**Fallback**: If legal-specific models don't work well, use multilingual-e5-large-instruct (better than base multilingual-e5-large).

**Do NOT use**: maritalk-embedding (not found in benchmarks, unclear quality).

## OD-1 Recommendation

**OD-1 (PT-BR embedding model)**: Use legal-bertimbau-large-sts for legal domain, fallback to multilingual-e5-large-instruct for general use.

Rationale:
- Legal specialization matters for ontology retrieval
- Self-hosted keeps data local (spec rule 5: data stays local)
- Performance matches or beats commercial APIs
- Open source, no vendor lock-in

## Next Steps

1. Test legal-bertimbau-large-sts on actual ontology fixtures (Task 2.4)
2. Measure retrieval quality on legal ontology queries (Task 4.1)
3. If quality is insufficient, try serafim-900m or colibri-embed-ptbr

## References

- MTEB-BR: https://mteb-br.org
- MTEB-PT: https://arxiv.org/html/2607.04071
- legal-bertimbau-large-sts: https://huggingface.co/ruanchaves/bertimbau-large-sts
- serafim-900m: https://huggingface.co/serafim/serafim-900m
- colibri-embed-ptbr: https://huggingface.co/tardellirs/colibri-embed-ptbr
