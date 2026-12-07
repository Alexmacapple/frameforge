import sys,json,re,difflib,unicodedata
from pathlib import Path
from faster_whisper import WhisperModel
film=Path(sys.argv[1]); out=Path(sys.argv[2])
m=WhisperModel('Systran/faster-whisper-medium',device='cpu',compute_type='int8',local_files_only=True)
norm=lambda s:re.findall(r"[a-z0-9]+",unicodedata.normalize('NFD',s.lower().replace('œ','oe')).encode('ascii','ignore').decode())
res={}
for c in json.loads((film/'narration-synthesis.json').read_text())['clips']:
    seg,_=m.transcribe(str(film/c['audio_ref']),language='fr',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    w=[(x.word,round(x.start,2),round(x.end,2)) for s in seg for x in s.words]
    res[c['audio_ref']]=w
    a=norm(c['text']); b=norm(' '.join(x[0] for x in w))
    d=[(' '.join(a[i:j]),' '.join(b[k:l])) for t,i,j,k,l in difflib.SequenceMatcher(None,a,b,False).get_opcodes() if t!='equal']
    print(c['audio_ref'],d,flush=True)
out.write_text(json.dumps(res,ensure_ascii=False))
