# Final-text constraint audit: prospective protocol

Frozen before model loading and scoring, 12 December 2026.

## Question
Does recomputing the missing keyword set from the final merged text reduce false completion compared with a fragment-coverage ledger, under an identical call budget? This is a bounded diagnostic inspired by Li et al., EMNLP 2024, not a replication of their reported model results or proof that their released implementation has a bug. The paper does not specify a production merge verifier.

## Fixed study
24 authored cases, 12 ordinary-word and 12 compound-word cases, each with eight constraints. Fixed random seed 20261212 and saved case file. No CommonGen or paper dataset is used. Qwen2.5-0.5B-Instruct, local snapshot 7ae557604adf67be50417f59c2c2f167def9a775; greedy generation, maximum 96 new tokens per call, no sampling, torch float32/MPS. The local small model is selected for executable resource bounds and is not a proxy for current frontier models.

Both policies share the same initial response. At most two repair rounds are allowed, each consisting of a missing-word fragment call and a merge call: at most five calls per arm including initial generation. Policy A, fragment ledger, removes matched fragment words from its outstanding set after each generation. Policy B, final-text ledger, recomputes outstanding constraints from the merged output. The merger is asked to preserve both texts and all exact words. Stop when the respective ledger is empty or two rounds are exhausted. Count actual calls and tokens; sharing the initial response is logical paired cost, not two physical calls.

## Outcomes
Primary: final all-keyword success, paired difference B minus A over the 24 cases. Secondary: false completion (ledger says done but final text fails), per-keyword coverage, repair calls, generated-token totals, merge regressions (word present before merge missing afterward). Report family breakdown and all individual cases. Paired bootstrap over whole cases with seed 991 and 10000 samples; its interval is descriptive for this fixed authored suite, not population coverage. No human fluency ratings, semantic quality claims, downstream safety claims or generalization beyond this suite.

## Verifier
Case-insensitive exact ASCII word-boundary matching. Compound words must be contiguous; inflections do not count. Punctuation around a word is allowed. Empty or token-truncated responses are retained and marked, never dropped. Prompt echoes/checklists can still satisfy this lexical metric; report the limitation. Both policies use the identical verifier.

## Integrity and stopping
Commit this protocol, inputs and runner before execution. Save every prompt/response/token count and elapsed time to an append-only JSONL. No retries that replace outputs, tuning, cherry-picking, changing inputs or rerunning based on outcomes. A failed run is retained and reported; resumption must not overwrite completed calls. Full study must finish before aggregate findings are claimed. No email is sent.
