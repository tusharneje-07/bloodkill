#!/usr/bin/env python3
"""Reproducible wall-time benchmark for BloodKill's JSON scan mode."""
import argparse, json, os, statistics, subprocess, time
p=argparse.ArgumentParser(); p.add_argument('path'); p.add_argument('-n','--runs',type=int,default=5); p.add_argument('--bin',default='./bloodkill'); p.add_argument('--mode',choices=('combined','discovery'),default='combined'); a=p.parse_args()
exe=os.path.abspath(a.bin); samples=[]; last=None
for _ in range(a.runs):
 args=[exe,'--path',a.path,'--no-tui','--json']
 if a.mode=='discovery': args.append('--discovery-only')
 t=time.perf_counter(); r=subprocess.run(args,capture_output=True,text=True,check=True); samples.append(time.perf_counter()-t); last=json.loads(r.stdout)
print(json.dumps({'mode':a.mode,'binary':exe,'root':os.path.abspath(a.path),'runs':a.runs,'seconds':samples,'median_seconds':statistics.median(samples),'directories_scanned':last['directories_scanned'],'matches':len(last['matches'])},indent=2))
