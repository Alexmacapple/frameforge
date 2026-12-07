"""Contrôle puis rend le film hors réseau. À lancer depuis film-chain : python3 -B rendre.py DOSSIER SORTIE.mp4 [controle]"""
import sys,os,subprocess,time,json,shutil,tempfile
from pathlib import Path
sys.path.insert(0,os.getcwd())
import composition_check as cc
film=Path(sys.argv[1]); out=Path(sys.argv[2])
env=dict(os.environ,PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS='900',**cc.NO_TELEMETRY)
work=Path(tempfile.mkdtemp(prefix='rendu-'))/'project'; work.mkdir()
for n in ('index.html','bande-son.wav'): shutil.copyfile(film/n,work/n)
shutil.copytree(film/'images',work/'images'); shutil.copytree(film/'fonts',work/'fonts')
d=subprocess.run(cc.check_command(work),capture_output=True,text=True,env=env,timeout=900)
(film/'proofs/hyperframes-check.json').write_text(d.stdout)
try:
    r=json.loads(d.stdout); print('controle',cc.failures(r))
    print(json.dumps(r['lint']['findings'],ensure_ascii=False)[:1500]); print(json.dumps(r['layout'].get('issues',r['layout'].get('findings')),ensure_ascii=False)[:2500]); print(json.dumps([x for x in r['contrast'].get('findings',r['contrast'].get('failures',[]))],ensure_ascii=False)[:2500])
except Exception as e: print('controle illisible',e,d.stdout[-800:],d.stderr[-800:])
if len(sys.argv)>3: sys.exit()
t=time.time(); r=subprocess.run([a.replace('--workers=2','--workers=1') for a in cc.wrapper.render_command(work,out)],env=env,capture_output=True,text=True)
(film/'proofs/render.log').write_text(r.stdout+r.stderr); print('rendu code',r.returncode,round(time.time()-t),'s'); print((r.stdout+r.stderr)[-500:] if r.returncode else '')
shutil.rmtree(work.parent)
sys.exit(r.returncode)
