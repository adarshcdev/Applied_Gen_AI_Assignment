import argparse,csv,json,statistics,time,urllib.request,urllib.error
from pathlib import Path
from pydantic import ValidationError
from registry.registry import get_prompt
from schemas.models import SCHEMAS
ROOT=Path(__file__).resolve().parents[1]

def call(model,messages,url,timeout):
    body=json.dumps({'model':model,'messages':messages,'stream':False,'format':'json','options':{'temperature':0,'num_predict':1200}}).encode()
    req=urllib.request.Request(url.rstrip('/')+'/api/chat',data=body,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as response: return json.load(response)

def validate(text,schema):
    try:return schema.model_validate_json(text),''
    except (ValidationError,ValueError) as e:return None,str(e)[:400]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--models',nargs='+',default=['qwen3:8b','deepseek-r1:7b','gpt-oss:20b'])
    ap.add_argument('--url',default='http://localhost:11434')
    ap.add_argument('--limit',type=int,default=0)
    ap.add_argument('--timeout',type=int,default=240)
    ap.add_argument('--repair',action='store_true')
    a=ap.parse_args()
    cases=[json.loads(s) for s in (ROOT/'data/golden_set.jsonl').read_text().splitlines() if s.strip()]
    if a.limit:cases=cases[:a.limit]
    results=ROOT/'eval/results';results.mkdir(parents=True,exist_ok=True)
    path=results/'runs.jsonl'
    with path.open('a') as output:
      for model in a.models:
       for case in cases:
        name=case['prompt'];version=case.get('version','v1.0.0')
        ins,outs=SCHEMAS[name]
        try: inp=ins.model_validate(case['input'])
        except ValidationError as e: raise ValueError(f"Invalid golden input {case['id']}: {e}") from e
        prompt=get_prompt(name,version).replace('{{incident_json}}',json.dumps(inp.model_dump())).replace('{{output_schema}}',json.dumps(outs.model_json_schema()))
        messages=[{'role':'user','content':prompt}]
        row={'case_id':case['id'],'prompt':name,'version':version,'model':model,'split':case.get('split'),'edge_case':case.get('edge_case',False)}
        start=time.perf_counter()
        try:
         response=call(model,messages,a.url,a.timeout)
         text=response['message']['content'];first,error=validate(text,outs)
         row.update(first_pass_valid=first is not None,after_repair_valid=first is not None,repair_attempted=False,error=error,raw_output=text,latency_s=round(time.perf_counter()-start,3),input_tokens=response.get('prompt_eval_count'),output_tokens=response.get('eval_count'))
         parsed=first
         if first is None and a.repair:
          row['repair_attempted']=True
          repair=call(model,messages+[{'role':'assistant','content':text},{'role':'user','content':'Your JSON failed schema validation: '+error+' Return ONLY corrected JSON matching the original schema. Do not add facts.'}],a.url,a.timeout)
          parsed,repair_error=validate(repair['message']['content'],outs)
          row['after_repair_valid']=parsed is not None
          row['repair_error']=repair_error
          row['repair_output']=repair['message']['content']
          row['input_tokens']=(row['input_tokens'] or 0)+(repair.get('prompt_eval_count') or 0)
          row['output_tokens']=(row['output_tokens'] or 0)+(repair.get('eval_count') or 0)
          row['latency_s']=round(time.perf_counter()-start,3)
         if parsed is not None:
          obj=parsed.model_dump();row['parsed']=obj
          expected=case.get('expected',{})
          row['quality_fields_correct']=sum(obj.get(k)==v for k,v in expected.items())
          row['quality_fields_total']=len(expected)
          row['exact_expected_match']=bool(expected) and all(obj.get(k)==v for k,v in expected.items())
         else:row.update(quality_fields_correct=0,quality_fields_total=len(case.get('expected',{})),exact_expected_match=False)
        except Exception as e:row.update(first_pass_valid=False,after_repair_valid=False,error=repr(e),latency_s=round(time.perf_counter()-start,3),quality_fields_correct=0,quality_fields_total=len(case.get('expected',{})),exact_expected_match=False)
        output.write(json.dumps(row)+'\n');output.flush()
        print(model,case['id'],'first',row['first_pass_valid'],'final',row['after_repair_valid'],'quality',row['exact_expected_match'],'seconds',row['latency_s'],flush=True)
    print('Saved:',path)
if __name__=='__main__':main()
