# Embeddings plus small deciders, not an LLM

Memorify classifies Captures with a shared pre-trained embedding model that runs locally, plus small trained Deciders on top of the Embeddings: one Kind decider for everyone and one Collection decider per user. User text stays on our machine, cost stays near zero, the owner learns supervised learning by building and comparing the Deciders, and a Correction changes the Collection decider immediately (add or remove an Example) without retraining.

## Considered Options

- **Hosted LLM (for example the Gemini intent classification in the prototype)**: no training needed, but every Saved Message would leave our machine, cost grows per message, results are hard to evaluate, and unlearning a Correction is not possible. Kept only as a zero-shot comparison in the Phase 6 evaluation.
- **Keyword rules**: simple, but brittle for mixed English and Amharic. Kept as the baseline the Deciders must beat.

## Consequences

- Hosted AI on user text needs a new ADR first (Invariant I11).
- Each stored vector records its embedding model name and version, so a model change means re-embedding.
- Which embedding model handles Amharic well enough is still Open, decided by measurement in Phase 5.
