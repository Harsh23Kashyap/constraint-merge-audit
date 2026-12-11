"""Run the preregistered paired final-text audit; never overwrite a run."""
import hashlib
import json
import platform
import re
import subprocess
import time
from pathlib import Path
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_REVISION = '7ae557604adf67be50417f59c2c2f167def9a775'
MODEL = Path.home() / '.cache/huggingface/hub/models--Qwen--Qwen2.5-0.5B-Instruct/snapshots' / MODEL_REVISION

def missing(words, text):
    return [w for w in words if not re.search(r'(?<![A-Za-z0-9_])' + re.escape(w) + r'(?![A-Za-z0-9_])', text, re.I)]

def main():
    output = ROOT / 'results/calls.jsonl'
    if output.exists():
        raise SystemExit('Existing call log: refusing to overwrite or rerun.')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True)
    if dirty:
        raise SystemExit('Freeze must be clean before execution.')
    device = 'mps'
    if not torch.backends.mps.is_available():
        raise SystemExit('Registered MPS device unavailable; no silent fallback.')
    torch.manual_seed(20261212)
    tokenizer = AutoTokenizer.from_pretrained(str(MODEL), local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(str(MODEL), local_files_only=True, dtype=torch.float32).to(device).eval()
    metadata = {'protocol_commit':commit, 'model':'Qwen/Qwen2.5-0.5B-Instruct', 'revision':MODEL_REVISION, 'torch':torch.__version__, 'transformers':transformers.__version__, 'device':device, 'dtype':'float32', 'python':platform.python_version(), 'cases_sha256':hashlib.sha256((ROOT/'study/cases.json').read_bytes()).hexdigest(), 'protocol_sha256':hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest(), 'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    (ROOT/'results/run-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    calls=[]
    with output.open('x') as log:
        def generate(case, arm, stage, prompt):
            rendered=tokenizer.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True)
            encoded=tokenizer(rendered,return_tensors='pt').to(device)
            torch.mps.synchronize(); start=time.perf_counter()
            with torch.inference_mode():
                tokens=model.generate(**encoded,do_sample=False,max_new_tokens=96,pad_token_id=tokenizer.eos_token_id)
            torch.mps.synchronize()
            new=tokens[0,encoded.input_ids.shape[1]:]
            text=tokenizer.decode(new,skip_special_tokens=True)
            rec={'call':len(calls)+1,'case':case['id'],'arm':arm,'stage':stage,'prompt':prompt,'response':text,'input_tokens':encoded.input_ids.shape[1],'output_tokens':len(new),'hit_token_cap':len(new)==96,'elapsed_seconds':time.perf_counter()-start}
            log.write(json.dumps(rec,ensure_ascii=False)+'\n');log.flush();calls.append(rec)
            return text,rec['call']
        outcomes=[]
        for case in json.loads((ROOT/'study/cases.json').read_text()):
            words=case['keywords']
            initial,initial_id=generate(case,'shared','initial',case['task']+'\nRequired words: '+', '.join(words))
            for arm in ['fragment','final_text']:
                text=initial; outstanding=missing(words,text); refs=[initial_id]; transitions=[]
                for round_index in range(2):
                    if not outstanding:
                        break
                    patch,patch_id=generate(case,arm,f'patch_{round_index+1}','Write one coherent sentence containing ALL of these exact words: '+', '.join(outstanding)+'. Return only the sentence, without a list.')
                    old_text=text
                    text,merge_id=generate(case,arm,f'merge_{round_index+1}','Merge the two passages into one coherent short paragraph. Preserve all exact words from both passages. Return only the merged paragraph.\nPassage A: '+text+'\nPassage B: '+patch)
                    refs += [patch_id,merge_id]
                    before=set(words)-set(missing(words,old_text+' '+patch))
                    lost=sorted(before.intersection(missing(words,text)))
                    outstanding=missing(outstanding,patch) if arm=='fragment' else missing(words,text)
                    transitions.append({'round':round_index+1,'patch_call':patch_id,'merge_call':merge_id,'lost_on_merge':lost,'outstanding':outstanding[:]})
                final_missing=missing(words,text)
                outcomes.append({'case':case['id'],'family':case['family'],'arm':arm,'keywords':words,'final_text':text,'missing':final_missing,'success':not final_missing,'ledger_complete':not outstanding,'false_completion':not outstanding and bool(final_missing),'calls':refs,'logical_call_count':len(refs),'transitions':transitions})
            print(case['id'], 'completed', len(calls), 'physical calls',flush=True)
        (ROOT/'results/outcomes.json').write_text(json.dumps(outcomes,indent=2,ensure_ascii=False)+'\n')
        (ROOT/'results/TERMINAL.json').write_text(json.dumps({'state':'complete','cases':len(outcomes)//2,'arms':len(outcomes),'physical_calls':len(calls),'ended_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},indent=2)+'\n')
        print('Terminal:',len(outcomes)//2,'paired cases',flush=True)

if __name__=='__main__':main()
