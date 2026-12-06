"""Generate per-prompt, per-model and paired-version CSVs from real JSONL runs.
Usage (repository root): python analyze_results.py
No synthetic metrics are generated. Requires eval/results/*_24.jsonl.
"""
import csv, json
from pathlib import Path
from collections import defaultdict
from statistics import mean

root=Path(__file__).resolve().parent
paths=sorted((root/'eval/results').glob('*_24.jsonl'))
if not paths:
    raise SystemExit('No eval/results/*_24.jsonl files found. Copy actual Colab result JSONL files first.')
records={}
for path in paths:
    for line in path.read_text().splitlines():
        if not line.strip():continue
        try:
            r=json.loads(line)
            key=(r['model'],r['prompt'],r['version'],r['case_id'])
            if key not in records or r.get('after_repair_valid') is True:
                records[key]=r
        except (ValueError,KeyError):continue

out=root/'eval/results'
def write(name,headers,rows):
    with (out/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
    print('Saved:',out/name)

groups=defaultdict(list)
for r in records.values():groups[(r['model'],r['prompt'],r['version'])].append(r)
rows=[]
for (model,prompt,version),rs in sorted(groups.items()):
    n=len(rs); first=sum(r.get('first_pass_valid') is True for r in rs)
    final=sum(r.get('after_repair_valid') is True for r in rs)
    exact=sum(r.get('exact_expected_match') is True for r in rs)
    correct=sum(r.get('quality_fields_correct') or 0 for r in rs)
    total=sum(r.get('quality_fields_total') or 0 for r in rs)
    latency=sorted(float(r['latency_s']) for r in rs if r.get('after_repair_valid') is True and isinstance(r.get('latency_s'),(int,float)))
    def pct(q):
        if not latency:return ''
        i=(len(latency)-1)*q;lo=int(i);hi=min(lo+1,len(latency)-1)
        return round(latency[lo]+(latency[hi]-latency[lo])*(i-lo),2)
    rows.append([model,prompt,version,n,first,final,exact,correct,total,
                 round(correct/total,3) if total else '',pct(.5),pct(.95),
                 sum(r.get('input_tokens') or 0 for r in rs),sum(r.get('output_tokens') or 0 for r in rs)])
write('per_prompt_model_metrics.csv',['model','prompt','version','cases','first_pass_valid','after_repair_valid','partial_exact','expected_fields_correct','expected_fields_total','field_accuracy','p50_valid_s','p95_valid_s','input_tokens','output_tokens'],rows)

pairs=[]
for model in sorted({r['model'] for r in records.values()}):
    v1={r['case_id']:r for r in records.values() if r['model']==model and r['prompt']=='incident_triage' and r['version']=='v1.0.0'}
    v2={r['case_id']:r for r in records.values() if r['model']==model and r['prompt']=='incident_triage' and r['version']=='v1.1.0'}
    for cid in sorted(v1.keys() & v2.keys()):
        a,b=v1[cid],v2[cid]
        pairs.append([model,cid,a.get('first_pass_valid'),b.get('first_pass_valid'),a.get('after_repair_valid'),b.get('after_repair_valid'),a.get('exact_expected_match'),b.get('exact_expected_match'),a.get('latency_s'),b.get('latency_s')])
write('paired_version_comparison.csv',['model','case_id','v1_first_valid','v2_first_valid','v1_final_valid','v2_final_valid','v1_partial_exact','v2_partial_exact','v1_latency_s','v2_latency_s'],pairs)
print('Paired cases:',len(pairs),'| Unique model-case results:',len(records))
