from verify_portal import *
import tempfile, shutil
# Run against a temporary copy; never mutate the official working files.
import verify_portal as v
original=v.ROOT
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'portal'
 shutil.copytree(original,p,ignore=shutil.ignore_patterns('.git','__pycache__'))
 v.ROOT=p
 assert v.check()==0
 f=p/'index.html'; b=f.read_bytes()
 f.write_text(v.text(f).replace('value="gaivota"','value="removed"',1),encoding='utf-8')
 assert v.check()==1
 f.write_bytes(b)
 f=p/'favicon.png'; b=f.read_bytes(); f.write_bytes(b+b'changed')
 assert v.check()==1
 f.write_bytes(b)
 f=p/'noticias.json'; b=f.read_bytes(); j=json.loads(v.text(f)); f.write_text(json.dumps(j[:-1]),encoding='utf-8')
 assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
 f=p/'tempo.js'; b=f.read_bytes(); f.unlink()
 assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
 f=p/'radar.js'; b=f.read_bytes(); f.unlink()
 assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
 f=p/'cidades.json'; b=f.read_bytes(); f.unlink()
 assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
 f=p/'horoscopo.html'; b=f.read_bytes(); f.unlink()
 assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
 f=p/'index.html'; b=f.read_bytes(); f.write_text(v.text(f).replace('ed-prev','removed-prev'),encoding='utf-8')
 assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
 f=p/'noticias'/'agricultura-sombrio-5-mil-horas.html'; b=f.read_bytes()
 for path in ('/audios/agricultura-sombrio-5-mil-horas.mp3','https://example.com/a.mp3','/audios/outra-noticia.mp3'):
  f.write_bytes(b.replace(b'</head>',('<meta name="portal:audio" content="'+path+'"></head>').encode(),1))
  assert v.check()==1
 f.write_bytes(b)
 assert v.check()==0
v.ROOT=original
print('PASS: baseline and eleven simulated regressions blocked')
