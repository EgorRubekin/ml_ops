import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import platform
import statistics
import subprocess
import threading
import time
from pathlib import Path
import httpx
import psutil

ROOT = Path(__file__).resolve().parent
SHORT = ('Describe how a small online shop can collect events, validate input, train a model and monitor predictions. Explain concrete implementation steps and operational checks. ' * 30)
LONG = ('A payment service receives transaction events with timestamps, merchants, amounts, categories and locations. Events are validated, stored and scored. Engineers monitor latency, queue lag, data quality and model versions. Training uses temporal validation and publishes an artifact only after evaluation. Describe the data flow, failure handling and observability in this system. ' * 150)

def ready(url, process):
    for _ in range(120):
        if process.poll() is not None:
            raise RuntimeError('llama-server exited')
        try:
            if httpx.get(url+'/health',timeout=1).status_code==200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(.5)
    raise TimeoutError('Server startup timed out')

def request(url, prompt, output, cache, barrier):
    barrier.wait()
    start = time.perf_counter()
    first = last = None
    final = None
    with httpx.stream('POST',url+'/completion',json={'prompt':prompt,'n_predict':output,'temperature':0,'seed':42,'stream':True,'cache_prompt':cache,'ignore_eos':True},timeout=180) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if not line.startswith('data: '):
                continue
            item = json.loads(line[6:])
            if item.get('content'):
                now = time.perf_counter()
                first = now if first is None else first
                last = now
            if item.get('stop'):
                final = item
    end = time.perf_counter()
    if final is None or first is None:
        raise ValueError('Missing token or final timing')
    n = final['timings']['predicted_n']
    return {'ttft_s':first-start,'tpot_s':(last-first)/max(n-1,1),'latency_s':end-start,'output_tps':n/(end-first),'output_tokens':n,'prompt_tokens':final['timings']['prompt_n'],'cached_tokens':final.get('tokens_cached',0),'server_predicted_tps':final['timings']['predicted_per_second']}

def percentile(values,q):
    values=sorted(values)
    position=(len(values)-1)*q
    lo=int(position)
    hi=min(lo+1,len(values)-1)
    return values[lo]+(values[hi]-values[lo])*(position-lo)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--server',required=True)
    parser.add_argument('--model',required=True)
    parser.add_argument('--port',type=int,default=18080)
    parser.add_argument('--repeats',type=int,default=3)
    args=parser.parse_args()
    if args.repeats<3:
        raise ValueError('At least three repeats required')
    url=f'http://127.0.0.1:{args.port}'
    out=ROOT/'results'
    out.mkdir(exist_ok=True)
    metadata={'model':'Qwen2.5-0.5B-Instruct','quantization':'Q4_K_M','file':Path(args.model).name,'sha256':hashlib.sha256(Path(args.model).read_bytes()).hexdigest(),'engine':subprocess.check_output([args.server,'--version'],stderr=subprocess.STDOUT,text=True),'machine':platform.machine(),'os':platform.platform(),'cpu':subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),'memory_bytes':psutil.virtual_memory().total,'temperature':0,'seed':42,'repeats':args.repeats}
    records=[]
    for label,ngl in [('cpu',0),('metal',99)]:
        command=[str(Path(args.server).resolve()),'-m',str(Path(args.model).resolve()),'--host','127.0.0.1','--port',str(args.port),'-np','3','-c','24576','-ngl',str(ngl),'-t','6','--no-warmup']
        metadata[label+'_command']=command
        with open(out/f'{label}.log','w') as log:
            process=subprocess.Popen(command,stdout=log,stderr=log)
            try:
                ready(url,process)
                prompts={}
                for name,text,size in [('short',SHORT,100),('long',LONG,3000)]:
                    tokens=httpx.post(url+'/tokenize',json={'content':text,'add_special':False},timeout=30).json()['tokens'][:size]
                    if len(tokens)!=size:
                        raise ValueError('Prompt too short')
                    prompts[name]=tokens
                    (out/f'prompt_{name}.json').write_text(json.dumps(tokens))
                for name,prompt,n,concurrent,cache in [('base','short',128,1,False),('long','long',128,1,False),('generation512','short',512,1,False),('concurrent2','short',128,2,False),('concurrent3','short',128,3,False),('prompt_cache','long',128,1,True)]:
                    for repeat in range(args.repeats):
                        barrier=threading.Barrier(concurrent)
                        peak=[0]
                        stop=threading.Event()
                        def sample():
                            while not stop.is_set():
                                try:peak[0]=max(peak[0],psutil.Process(process.pid).memory_info().rss)
                                except psutil.Error:break
                                stop.wait(.02)
                        sampler=threading.Thread(target=sample)
                        sampler.start()
                        started=time.perf_counter()
                        with concurrent_futures(concurrent) as pool:
                            futures=[pool.submit(request,url,prompts[prompt],n,cache and repeat > 0,barrier) for _ in range(concurrent)]
                            batch=[f.result() for f in futures]
                        duration=time.perf_counter()-started
                        stop.set()
                        sampler.join()
                        for i,r in enumerate(batch):
                            records.append({'stack':label,'experiment':name,'repeat':repeat+1,'request':i+1,'concurrency':concurrent,'input_tokens':len(prompts[prompt]),'n_predict':n,'cache_prompt':cache and repeat > 0,'rss_peak_bytes':peak[0],'batch_duration_s':duration,'aggregate_tps':sum(x['output_tokens'] for x in batch)/duration,**r})
                        print(label,name,repeat+1,round(duration,3),flush=True)
                        (out/'raw.json').write_text(json.dumps(records,indent=2))
            finally:
                process.terminate()
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:process.kill();process.wait()
    (out/'metadata.json').write_text(json.dumps(metadata,indent=2))
    with open(out/'raw.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    summaries=[]
    for stack in ['cpu','metal']:
        for exp in ['base','long','generation512','concurrent2','concurrent3','prompt_cache']:
            rows=[r for r in records if r['stack']==stack and r['experiment']==exp]
            row={k:rows[0][k] for k in ['stack','experiment','concurrency','input_tokens','n_predict']}
            for k in ['ttft_s','tpot_s','latency_s','output_tps','rss_peak_bytes']:
                values=[r[k] for r in rows];row[k+'_mean']=statistics.mean(values);row[k+'_median']=statistics.median(values)
            row['latency_p50_s']=percentile([r['latency_s'] for r in rows],.5)
            row['latency_p95_s']=percentile([r['latency_s'] for r in rows],.95)
            row['aggregate_tps_mean']=statistics.mean([r['aggregate_tps'] for r in rows])
            summaries.append(row)
    with open(out/'summary.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=list(summaries[0]));writer.writeheader();writer.writerows(summaries)

concurrent_futures=concurrent.futures.ThreadPoolExecutor

if __name__=='__main__':
    main()
