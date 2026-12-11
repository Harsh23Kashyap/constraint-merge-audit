"""Independently reconstruct lexical verdicts and ledger transitions from calls."""
import json
import hashlib
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def absent(words,text):
    tokens=set(re.findall('[a-z0-9_]+',text.lower()))
    return [word for word in words if word not in tokens]

def main():
    meta=json.loads((ROOT/'results/run-metadata.json').read_text())
    assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==meta['protocol_sha256']
    assert hashlib.sha256((ROOT/'study/cases.json').read_bytes()).hexdigest()==meta['cases_sha256']
    cases=json.loads((ROOT/'study/cases.json').read_text())
    rows=json.loads((ROOT/'results/outcomes.json').read_text())
    calls=[json.loads(line) for line in (ROOT/'results/calls.jsonl').read_text().splitlines()]
    assert [row['call'] for row in calls]==list(range(1,len(calls)+1))
    lookup={row['call']:row for row in calls}
    assert len(rows)==48 and len({(row['case'],row['arm']) for row in rows})==48
    for case in cases:
        pair=[row for row in rows if row['case']==case['id']]
        assert pair[0]['calls'][0]==pair[1]['calls'][0]
        for row in pair:
            assert len(row['calls'])<=5 and row['logical_call_count']==len(row['calls'])
            initial=lookup[row['calls'][0]];words=case['keywords'];pending=absent(words,initial['response']);previous=initial['response']
            for t in row['transitions']:
                assert pending
                patch=lookup[t['patch_call']];merge=lookup[t['merge_call']]
                assert patch['arm']==merge['arm']==row['arm']
                assert patch['case']==merge['case']==case['id']
                expected=absent(pending,patch['response']) if row['arm']=='fragment' else absent(words,merge['response'])
                assert expected==t['outstanding']
                lost=sorted((set(words)-set(absent(words,previous+' '+patch['response']))).intersection(absent(words,merge['response'])))
                assert lost==t['lost_on_merge']
                previous=merge['response'];pending=expected
            assert row['final_text']==previous
            missing=absent(words,previous)
            assert row['missing']==missing and row['success']==(not missing)
            assert row['ledger_complete']==(not pending)
            assert row['false_completion']==(not pending and bool(missing))
    # Boundary and compound-word controls are independent of generated examples.
    assert absent(['cat'],'concatenate catfish')==['cat']
    assert absent(['jellyfish'],'jelly fish')==['jellyfish']
    assert absent(['river'],'RIVER,')==[]
    assert absent(['bridge'],'bridge_name')==['bridge']
    summary=json.loads((ROOT/'results/summary.json').read_text())
    for arm in ['fragment','final_text']:
        assert summary[arm]['success']==sum(row['success'] for row in rows if row['arm']==arm)
        assert summary[arm]['false_completion']==sum(row['false_completion'] for row in rows if row['arm']==arm)
    public=json.loads((ROOT/'website/data.json').read_text()); assert public['cases']==cases and public['calls']==calls and public['outcomes']==rows
    result={'state':'pass','paired_cases':len(cases),'arms':len(rows),'calls_checked':len(calls),'independent_token_set_oracle':True,'ledger_transitions_reconstructed':True,'public_projection_equal':True,'boundary_controls':4}
    (ROOT/'results/validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':main()
