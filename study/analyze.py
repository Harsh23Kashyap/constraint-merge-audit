import json
import random
import statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    terminal=json.loads((ROOT/'results/TERMINAL.json').read_text())
    assert terminal['state']=='complete' and terminal['cases']==24
    cases=json.loads((ROOT/'study/cases.json').read_text())
    calls=[json.loads(line) for line in (ROOT/'results/calls.jsonl').read_text().splitlines()]
    rows=json.loads((ROOT/'results/outcomes.json').read_text())
    pairs={case['id']:{row['arm']:row for row in rows if row['case']==case['id']} for case in cases}
    deltas=[int(pair['final_text']['success'])-int(pair['fragment']['success']) for pair in pairs.values()]
    rng=random.Random(991)
    bootstrap=sorted(statistics.mean(rng.choices(deltas,k=len(deltas)))*100 for _ in range(10000))
    summary={'cases':24,'physical_calls':len(calls),'difference_pp':statistics.mean(deltas)*100,'ci_pp':[bootstrap[249],bootstrap[9749]],'fixes':deltas.count(1),'losses':deltas.count(-1),'ties':deltas.count(0),'families':{}}
    lookup={row['call']:row for row in calls}
    for arm in ['fragment','final_text']:
        selected=[row for row in rows if row['arm']==arm]
        summary[arm]={'success':sum(row['success'] for row in selected),'false_completion':sum(row['false_completion'] for row in selected),'logical_calls':sum(row['logical_call_count'] for row in selected),'generated_tokens':sum(lookup[c]['output_tokens'] for row in selected for c in row['calls']),'merge_loss_events':sum(bool(t['lost_on_merge']) for row in selected for t in row['transitions']),'keyword_coverage':sum(8-len(row['missing']) for row in selected)/(24*8)}
    for family in ['simple','compound']:
        ps=[pair for key,pair in pairs.items() if pairs[key]['fragment']['family']==family]
        summary['families'][family]={arm:sum(pair[arm]['success'] for pair in ps) for arm in ['fragment','final_text']}
    a,b=summary['fragment']['success'],summary['final_text']['success']
    summary['headline']=f'Both policies completed {a} of 24 paragraphs. Rechecking changed the completion verdicts, not final success.' if a == b else f'Final-text rechecking completed {b} of 24 paragraphs, compared with {a} for fragment bookkeeping.'
    (ROOT/'results/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    projection={'schema':'constraint-merge-audit-v1','cases':cases,'calls':calls,'outcomes':rows,'summary':summary,'protocol':json.loads((ROOT/'results/run-metadata.json').read_text())}
    (ROOT/'website/data.json').write_text(json.dumps(projection,ensure_ascii=False)+'\n')
    (ROOT/'FINDINGS.md').write_text(f'''# Final-text constraint audit: findings

{summary['headline']}

## Paired comparison

The final-text policy fixed {summary['fixes']} cases and lost {summary['losses']} cases relative to the fragment policy; {summary['ties']} tied. The descriptive paired bootstrap interval is [{summary['ci_pp'][0]:.2f}, {summary['ci_pp'][1]:.2f}] percentage points. These 24 authored cases are a fixed diagnostic suite, not a representative population sample.

| Outcome | Fragment ledger | Final-text ledger |
|---|---:|---:|
| Final complete paragraphs / 24 | {a} | {b} |
| False completion / 24 | {summary['fragment']['false_completion']} | {summary['final_text']['false_completion']} |
| Logical model calls | {summary['fragment']['logical_calls']} | {summary['final_text']['logical_calls']} |
| Generated tokens | {summary['fragment']['generated_tokens']} | {summary['final_text']['generated_tokens']} |
| Merge events that lost at least one previously present word | {summary['fragment']['merge_loss_events']} | {summary['final_text']['merge_loss_events']} |

There were {len(calls)} physical model calls; paired policies share their initial call. Logical call totals count that shared output in both arms for the cost comparison. No outputs were replaced, no cases dropped and no model settings changed after scoring.

## Interpretation

The proposed bookkeeping change checks the final text at every repair step. Its zero false-completion count is partly a property of that definition: it cannot report lexical completion while its own verifier reports missing words. The substantive comparison is final paragraph coverage at the same maximum call budget, alongside actual cost. This intervention does not guarantee complete output within the budget.

The source paper motivates iterative repair; our study operationalizes two bookkeeping variants at the merge boundary. It is not a reproduction of the paper's reported experiments or a demonstrated flaw in the authors' released implementation. There was no upstream-code audit. The 0.5B model is a local resource choice, not a frontier-model proxy. English exact-word matching accepts echoes/lists and cannot rate coherence, factuality or task usefulness. Token-capped responses remain in the analysis.

## Application

After the Merge lets a reader compare both policies case by case, inspect initial/repair/merge outputs and their exact prompts, review merge losses and tokens, save local notes and export the actual evidence. Its text inspector checks user-supplied required words locally with no network submission. Neither inspector nor experiment establishes semantic correctness.

## Reproduction

Run `python study/run.py` in a clean checkout with the registered local snapshot and dependencies. The runner refuses an existing call log; use a separate fresh checkout for a new reproduction and preserve this recorded run. Then run `python study/analyze.py` and `python study/validate.py`. Dependencies and snapshot are recorded in `results/run-metadata.json`; exact environment versions are pinned separately. The paper PDF stays private in `sources/` and is not redistributed.
''')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
