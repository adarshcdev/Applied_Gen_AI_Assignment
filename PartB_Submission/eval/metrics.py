import json,statistics
from collections import defaultdict
from pathlib import Path
p=Path(__file__).resolve().parent/'results/runs.jsonl'
rows=[json.loads(s) for s in p.read_text().splitlines() if s.strip()]
groups=defaultdict(list)
for row in rows:groups[(row['model'],row['prompt'],row['version'])].append(row)
def percentile(values,q):
 values=sorted(values)
 if not values:return None
 index=(len(values)-1)*q;lo=int(index);hi=min(lo+1,len(values)-1)
 return round(values[lo]+(values[hi]-values[lo])*(index-lo),2)
for key,items in groups.items():
 n=len(items);lat=[r['latency_s'] for r in items]
 total=sum(r.get('quality_fields_total',0) for r in items)
 print(key,'n=',n,'first_valid=',round(sum(r['first_pass_valid'] for r in items)/n,3),'repaired_valid=',round(sum(r['after_repair_valid'] for r in items)/n,3),'field_accuracy=',round(sum(r.get('quality_fields_correct',0) for r in items)/total,3) if total else 'NA','P50_s=',percentile(lat,.5),'P95_s=',percentile(lat,.95),'input_tokens=',sum(r.get('input_tokens') or 0 for r in items),'output_tokens=',sum(r.get('output_tokens') or 0 for r in items))
