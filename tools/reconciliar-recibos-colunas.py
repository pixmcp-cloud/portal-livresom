#!/usr/bin/env python3
"""Reconcile already-live, exact columns without republishing or deleting drafts.
Dry-run by default. Apply only on authorized production host with private marker.
All output is counts/statuses; never prints private article content or credentials.
"""
import argparse, fcntl, hashlib, html, json, os, re, subprocess
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from urllib.request import Request
from urllib.parse import urlsplit
from datetime import datetime,timezone
spec=spec_from_file_location("publisher",Path(__file__).with_name("publicar-fila-coluna-qa.py"))
worker=module_from_spec(spec);spec.loader.exec_module(worker)
PUBLIC=worker.OFFICIAL_PRIVATE.parent/"public_html"/"portal"
def canonical(author): return {"maikon-cristian":"maikon"}.get(author,author)
def norm(v): return re.sub(r"\s+"," ",v).strip()
def text_body(raw):
    m=re.search(r'<div class="artigo-corpo"[^>]*>(.*?)</div>',raw.decode("utf-8"),re.S)
    if not m:return None
    return norm(html.unescape(re.sub(r"<[^>]*>","",re.sub(r"</p>|</h2>"," ",m.group(1)))))
def ident_job(j):
    return j["id"],canonical(j["author"]),norm(j["payload"]["titulo"]).casefold(),norm(j["payload"]["texto"])
def tracked(root,head,path):
    p=root/path
    if not p.is_file() or p.is_symlink(): raise ValueError("not regular")
    data=p.read_bytes()
    committed=subprocess.check_output(["git","-C",str(root),"show",head+":"+path],timeout=20,stderr=subprocess.DEVNULL)
    if data!=committed:raise ValueError("file differs from official checkout")
    return data
def public_bytes(rel):
    op=worker.build_opener(worker.NoRedirect())
    req=Request(worker.CANON+rel,headers={"Cache-Control":"no-cache","Accept-Encoding":"identity"})
    with op.open(req,timeout=9) as rsp:
        data=rsp.read(worker.MAX+1)
        if rsp.status!=200 or rsp.geturl()!=req.full_url or len(data)>worker.MAX:raise ValueError("public read failed")
        return data
def safe_receipt(queue,path,receipt,apply):
    if path.is_symlink(): raise ValueError("invalid receipt")
    if path.exists(): return False
    if apply:
        # Create exclusively; never overwrite an existing receipt.
        raw=json.dumps(receipt,ensure_ascii=False,separators=(",",":")).encode()
        import tempfile
        fd,tmp=tempfile.mkstemp(prefix=".reconcile-",dir=queue)
        try:
            with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
            try:os.link(tmp,path)
            except FileExistsError:return False
        finally:Path(tmp).unlink(missing_ok=True)
    return True
def main(apply):
    q=worker.OFFICIAL_PRIVATE/"professional-v1"
    marker=worker.OFFICIAL_PRIVATE/"column-direct-production.enabled"
    if not marker.is_file() or marker.is_symlink() or q.is_symlink() or not q.is_dir() or q.stat().st_mode&0o077: raise ValueError("private production guard")
    fd=os.open(q/".column-qa-worker.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        head=worker.git(PUBLIC,"rev-parse","HEAD")
        catalog=json.loads(tracked(PUBLIC,head,"colunas.json"))
        livecat=json.loads(public_bytes("colunas.json"))
        liveitems={i.get("url"):i for i in livecat["artigos"]}
        jobs={}
        for f in q.glob("publication-*.json"):
            if f.is_symlink() or not re.fullmatch(r"publication-[a-f0-9]{32}\.json",f.name):continue
            j=worker.read(f)
            if j.get("status")!="pending":continue
            ident,author,title,body=ident_job(j)
            if f.name!="publication-"+ident+".json" or not re.fullmatch(r"[a-z0-9-]+",author) or not body:raise ValueError("invalid job")
            jobs[ident]=(j,author,title,body)
        proofs={}
        for ident,(j,author,title,body) in jobs.items():
            for item in catalog["artigos"]:
                if item.get("autor")!=author or norm(item.get("titulo","")).casefold()!=title:continue
                slug=item.get("slug","")
                if not re.fullmatch(r"coluna-[a-f0-9]{32}",slug):continue
                target=slug[7:]; rel=author+"/"+slug+".html"; url=worker.CANON+rel
                if item.get("url")!=url or url not in liveitems:continue
                if target not in jobs or jobs[target][1:]!=(author,title,body):continue
                raw=tracked(PUBLIC,head,rel)
                if text_body(raw)!=body:continue
                if target not in proofs:
                    if public_bytes(rel)!=raw:continue
                    cover=item.get("foto","")
                    if not re.fullmatch(r"images/[a-zA-Z0-9_.-]+",cover):continue
                    # An already published article may have a CDN-resized card (actual production
                    # 1672x941 -> 1600x900). Verify the committed article and its exact live body,
                    # canonical URL, current public catalogue and an actual image at its tracked URL.
                    # Do not claim that the optimized public bytes equal the original upload.
                    tracked(PUBLIC,head,cover)
                    picture=public_bytes(cover)
                    if len(picture)<16 or not (picture.startswith(b"\x89PNG\r\n\x1a\n") or picture.startswith(b"\xff\xd8\xff") or (picture.startswith(b"RIFF") and picture[8:12]==b"WEBP")):continue
                    if url not in worker.Links(raw).canonical:continue
                    # Profile is accessible and exact author catalogue entry is on the public site.
                    public_bytes(catalog["colunistas"][author]["pagina"])
                    proofs[target]=url
        if worker.git(PUBLIC,"rev-parse","HEAD")!=head:raise ValueError("checkout advanced; retry dry-run")
        matches={}
        for target,url in proofs.items():
            j,author,title,body=jobs[target]
            matches[target]=(target,url)
            for ident,other in jobs.items():
                if other[1:]==(author,title,body) and ident!=target: matches.setdefault(ident,(target,url))
        # If multiple canonical publications match a group, do not attest a duplicate arbitrarily.
        for ident,(j,a,t,b) in jobs.items():
            candidates=[target for target in proofs if jobs[target][1:]==(a,t,b)]
            if len(candidates)>1:matches.pop(ident,None)
        created=0
        for ident,(target,url) in sorted(matches.items(),key=lambda pair:pair[0]!=pair[1][0]):
            j=jobs[ident][0]
            receipt={"schema":1,"status":"published" if ident==target else "duplicate_of","id":ident,"revision":j["revision"],"author":j["author"],"commit_seen":head,"verified_at":datetime.now(timezone.utc).isoformat(),"url":url}
            if ident!=target:
                receipt["duplicate_of"]=target
                parent=q/("receipt-"+target+".json")
                if apply:
                    if not parent.is_file() or parent.is_symlink():continue
                    r=worker.read(parent)
                    if r.get("status")!="published" or r.get("url")!=url or r.get("commit_seen")!=head:continue
            if safe_receipt(q,q/("receipt-"+ident+".json"),receipt,apply):created+=1
        print("jobs",len(jobs),"exact_live",len(matches),"canonical",len(proofs),"new_receipts" if apply else "would_create",created,"unmatched",len(jobs)-len(matches),"mode","apply" if apply else "dry-run")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--apply",action="store_true")
    try: main(p.parse_args().apply)
    except Exception as e: print("reconciliation stopped:",type(e).__name__);raise SystemExit(1)
