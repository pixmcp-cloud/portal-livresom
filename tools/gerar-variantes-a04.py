"""Generate only responsive derivatives for referenced heavy images; preserve sources."""
from pathlib import Path
from PIL import Image, ImageOps
from hashlib import sha256
import json, io, re
ROOT=Path(__file__).resolve().parents[1]
def main():
    rows=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
    out=ROOT/'images'/'responsive';out.mkdir(parents=True,exist_ok=True)
    manifest={}
    total=0;count=0
    for r in rows:
        name=r.get('imagem','')
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_.-]+\.(?:jpg|jpeg|png|webp)',name,re.I) or '..' in name:continue
        path=('/' if r.get('pagina_raiz') else '/images/')+name
        if path in manifest:continue
        src=ROOT/path.lstrip('/')
        if not src.is_file() or src.stat().st_size<=120*1024:continue
        raw=src.read_bytes();hashid=sha256(raw).hexdigest()[:16]
        with Image.open(io.BytesIO(raw)) as original:
            if getattr(original,'is_animated',False):continue
            im=ImageOps.exif_transpose(original).convert('RGB')
            variants=[]
            for w in (320,640,960):
                if w>=im.width:continue
                h=max(1,round(im.height*w/im.width))
                thumb=im.resize((w,h),Image.Resampling.LANCZOS)
                buf=io.BytesIO();thumb.save(buf,'WEBP',quality=80,method=4)
                data=buf.getvalue()
                if len(data)>=len(raw):continue
                dest=out/f'{hashid}-{w}.webp'
                if not dest.exists() or dest.read_bytes()!=data:dest.write_bytes(data)
                variants.append({'url':'/images/responsive/'+dest.name,'width':w,'height':h,'bytes':len(data)})
                total+=len(data);count+=1
            if variants:
                manifest[path]={'width':im.width,'height':im.height,'bytes':len(raw),'sha256':sha256(raw).hexdigest(),'variants':variants}
        assert src.read_bytes()==raw
    manifest=dict(sorted(manifest.items()))
    (ROOT/'images'/'responsive-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    print('VARIANTS',json.dumps({'sources':len(manifest),'variants':count,'bytes':total,'originalBytes':sum(x['bytes'] for x in manifest.values())}),flush=True)
if __name__=='__main__': main()
