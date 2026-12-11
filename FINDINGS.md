# Final-text constraint audit: findings

Both policies completed 3 of 24 paragraphs. Rechecking changed the completion verdicts, not final success.

## Paired comparison

The final-text policy fixed 0 cases and lost 0 cases relative to the fragment policy; 24 tied. The descriptive paired bootstrap interval is [0.00, 0.00] percentage points. These 24 authored cases are a fixed diagnostic suite, not a representative population sample.

| Outcome | Fragment ledger | Final-text ledger |
|---|---:|---:|
| Final complete paragraphs / 24 | 3 | 3 |
| False completion / 24 | 19 | 0 |
| Logical model calls | 90 | 110 |
| Generated tokens | 5642 | 6819 |
| Merge events that lost at least one previously present word | 30 | 41 |

There were 176 physical model calls; paired policies share their initial call. Logical call totals count that shared output in both arms for the cost comparison. No outputs were replaced, no cases dropped and no model settings changed after scoring.

## Interpretation

The proposed bookkeeping change checks the final text at every repair step. Its zero false-completion count is partly a property of that definition: it cannot report lexical completion while its own verifier reports missing words. The substantive comparison is final paragraph coverage at the same maximum call budget, alongside actual cost. This intervention does not guarantee complete output within the budget.

The source paper motivates iterative repair; our study operationalizes two bookkeeping variants at the merge boundary. It is not a reproduction of the paper's reported experiments or a demonstrated flaw in the authors' released implementation. There was no upstream-code audit. The 0.5B model is a local resource choice, not a frontier-model proxy. English exact-word matching accepts echoes/lists and cannot rate coherence, factuality or task usefulness. Token-capped responses remain in the analysis.

## Application

After the Merge lets a reader compare both policies case by case, inspect initial/repair/merge outputs and their exact prompts, review merge losses and tokens, save local notes and export the actual evidence. Its text inspector checks user-supplied required words locally with no network submission. Neither inspector nor experiment establishes semantic correctness.

## Reproduction

Run `python study/run.py` in a clean checkout with the registered local snapshot and dependencies. The runner refuses an existing call log; use a separate fresh checkout for a new reproduction and preserve this recorded run. Then run `python study/analyze.py` and `python study/validate.py`. Dependencies and snapshot are recorded in `results/run-metadata.json`; exact environment versions are pinned separately. The paper PDF stays private in `sources/` and is not redistributed.
