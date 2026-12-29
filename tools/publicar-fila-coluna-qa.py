#!/usr/bin/env python3
"""Consume a verified column request. Standard CLI remains loopback-only; official runner opt-in is separate."""
import argparse
from datetime import datetime
import fcntl
import hashlib
import html
from html.parser import HTMLParser
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
CANON="https://portal.livresom.com/"
MAX=8*1024*1024
OFFICIAL_REMOTE="https://github.com/pixmcp-cloud/portal-livresom.git"
OFFICIAL_PRIVATE=Path("/home/u919125494/domains/livresom.com/livresom-login-qa-20261216")


def load(name):
    spec=spec_from_file_location(name.replace("-","_"), HERE/(name+".py"))
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


plan=load("preparar-publicacao-coluna")
commit=load("commit-publicacao-coluna")


class Links(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.hrefs=set()
        self.canonical=set()
        self.feed(raw.decode("utf-8"))
    def handle_starttag(self, tag, raw):
        attrs=dict(raw)
        if tag=="a" and attrs.get("href"):
            self.hrefs.add(attrs["href"])
        if tag=="link" and attrs.get("rel")=="canonical":
            self.canonical.add(attrs.get("href"))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def git(repo,*args):
    return subprocess.run(["git","-C",str(repo),*args], check=True, capture_output=True,
                          text=True, timeout=45, env={**os.environ,"GIT_TERMINAL_PROMPT":"0"}).stdout.strip()


def read(path):
    if path.is_symlink(): raise ValueError("Arquivo privado inválido.")
    with path.open("rb") as f:
        raw=f.read(MAX+1)
    if len(raw)>MAX: raise ValueError("Arquivo privado excede o limite.")
    return json.loads(raw)


def write_once(path,key_data):
    # Concurrent runs use a separate lock; tempfile/replace never exposes a partial receipt.
    fd,name=tempfile.mkstemp(prefix=".column-receipt-",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            json.dump(key_data,f,ensure_ascii=False,separators=(",",":"))
            f.flush()
            os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        Path(name).unlink(missing_ok=True)


def photo_equivalent(reference, delivered, expected_hash):
    """Allow CDN recompression/resize only after strict perceptual equivalence.
    The reference must be the exact verified job image. No public image alone
    is accepted. Use installed PHP GD; fail closed when unavailable.
    """
    if hashlib.sha256(delivered).hexdigest()==expected_hash:
        return True
    if not isinstance(reference,bytes) or hashlib.sha256(reference).hexdigest()!=expected_hash:
        return False
    code=r"""
$a=@getimagesize($argv[1]);$b=@getimagesize($argv[2]);if(!$a||!$b)exit(1);
foreach([$a,$b] as $d)if($d[0]<1||$d[1]<1||$d[0]>4096||$d[1]>4096||$d[0]*$d[1]>12000000)exit(2);
if(abs(($a[0]/$a[1])/($b[0]/$b[1])-1)>0.02)exit(3);
function sample($path){$im=@imagecreatefromstring(file_get_contents($path));if(!$im)return null;$d=imagecreatetruecolor(64,64);
$white=imagecolorallocate($d,255,255,255);imagefilledrectangle($d,0,0,63,63,$white);imagealphablending($d,true);
imagecopyresampled($d,$im,0,0,0,0,64,64,imagesx($im),imagesy($im));imagedestroy($im);return $d;}
$x=sample($argv[1]);$y=sample($argv[2]);if(!$x||!$y)exit(4);$sum=0;$out=0;
for($j=0;$j<64;$j++)for($i=0;$i<64;$i++){
$c=imagecolorat($x,$i,$j);$d=imagecolorat($y,$i,$j);
$r=abs((($c>>16)&255)-(($d>>16)&255));$g=abs((($c>>8)&255)-(($d>>8)&255));$b=abs(($c&255)-($d&255));
$sum+=$r+$g+$b;if(max($r,$g,$b)>20)$out++;}
exit(($sum/(4096*3)<=4&&$out<=122)?0:5);
"""
    try:
        with tempfile.TemporaryDirectory(prefix="livresom-cover-check-") as tmp:
            a,b=Path(tmp)/"reference",Path(tmp)/"delivered"
            a.write_bytes(reference);b.write_bytes(delivered)
            return subprocess.run(["php","-r",code,str(a),str(b)],timeout=20,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    except (OSError,subprocess.SubprocessError):
        return False


def published(origin, article, cover, profile, photo_hash, payload, reference_photo=None):
    opener=build_opener(NoRedirect())
    def get(rel):
        req=Request(origin+rel,headers={"Cache-Control":"no-cache","Accept-Encoding":"identity"})
        with opener.open(req,timeout=8) as res:
            data=res.read(MAX+1)
            if res.status!=200 or res.geturl()!=req.full_url or len(data)>MAX: raise ValueError("Resposta pública inválida.")
            return data
    try:
        body=get(article)
        if CANON+article not in Links(body).canonical:
            return False
        if html.escape(payload["titulo"],quote=True).encode() not in body:
            return False
        if not photo_equivalent(reference_photo,get(cover),photo_hash):
            return False
        expected={article,"/"+article,CANON+article}
        if not all(Links(get(page)).hrefs & expected for page in (profile,"colunistas.html")):
            return False
        catalog=json.loads(get("colunas.json"))
        def has_url(value):
            if isinstance(value,str):
                return value in expected
            if isinstance(value,list):
                return any(has_url(v) for v in value)
            if isinstance(value,dict):
                return any(has_url(v) for v in value.values())
            return False
        return has_url(catalog)
    except (OSError,ValueError,TypeError):
        return False


def run(queue, remote, origin, moment=None):
    return consume(queue, remote, origin, moment, production=False)


def consume(queue, remote, origin, moment, *, production):
    if queue.parent.is_symlink() or not queue.parent.is_dir() or queue.parent.stat().st_mode & 0o077:
        raise ValueError("A fila precisa estar em diretório privado.")
    # QA entry point only. An existing trusted cron/transport must be verified
    # separately before providing a production adapter.
    u=urlsplit(origin)
    if production:
        marker=OFFICIAL_PRIVATE/"column-direct-production.enabled"
        if origin!=CANON or remote!=OFFICIAL_REMOTE or queue.parent.resolve(strict=True)!=OFFICIAL_PRIVATE/"professional-v1" or marker.is_symlink() or not marker.is_file():
            raise ValueError("Publicador oficial não habilitado.")
    else:
        if u.scheme!="http" or u.hostname!="127.0.0.1" or u.username or u.password or not u.port or u.path not in ("","/") or u.query or u.fragment:
            raise ValueError("A confirmação QA aceita apenas HTTP local.")
        origin=f"http://127.0.0.1:{u.port}/"
        if remote.is_symlink() or git(remote,"rev-parse","--is-bare-repository")!="true":
            raise ValueError("Use remoto Git local bare separado do portal.")
    if re.fullmatch(r"publication-[a-f0-9]{32}\.json",queue.name) is None:
        raise ValueError("Arquivo fora da fila de publicação.")
    with open(queue.parent/".column-qa-worker.lock","a",opener=lambda path,flags:os.open(path,flags|os.O_NOFOLLOW,0o600)) as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        job=read(queue)
        ident,rev,author,slug,cover,photo,payload=plan.entrada(job)
        if queue.name!=f"publication-{ident}.json": raise ValueError("Pedido não corresponde ao arquivo.")
        article=f"{author}/{slug}.html"
        receipt=queue.parent/("receipt-"+ident+".json")
        if receipt.exists():
            previous=read(receipt)
            if previous.get("id")!=ident or previous.get("revision")!=rev: raise ValueError("Recibo inconsistente.")
            return previous["status"]
        # Resolve the exact current remote HEAD. Re-runs reconcile rather than creating a new commit.
        with tempfile.TemporaryDirectory(prefix="livresom-column-qa-") as tmp:
            root=Path(tmp)
            clone=root/"source"
            opts=["--no-checkout","--filter=blob:none","--depth=1"] if production else []
            url=remote if production else str(remote.resolve())
            subprocess.run(["git","clone","--quiet","--single-branch","--branch","main",*opts,"--",url,str(clone)],
                           check=True,capture_output=True,timeout=90,env={**os.environ,"GIT_TERMINAL_PROMPT":"0"})
            base=git(clone,"rev-parse","HEAD")
            if production:
                profile=json.loads(git(clone,"show",base+":colunas.json"))["colunistas"][author]["pagina"]
            else:
                profile=json.loads((clone/"colunas.json").read_text())["colunistas"][author]["pagina"]
            if not isinstance(profile,str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}\.html",profile):
                raise ValueError("Perfil inválido.")
            if production:
                patterns=["/"+p for p in (article,cover,profile,"colunistas.html","colunas.json")]
                subprocess.run(["git","-C",str(clone),"sparse-checkout","set","--no-cone","--stdin"],
                               input="\n".join(patterns)+"\n",text=True,check=True,capture_output=True,timeout=45)
            git(clone,"checkout","--detach",base)
            now=moment or datetime.now(ZoneInfo("America/Sao_Paulo"))
            if not (clone/article).exists():
                bundle=root/"bundle"
                plan.plano(job,clone,bundle,now)
                if not production:
                    git(clone,"config","user.name","LivreSom QA")
                    git(clone,"config","user.email","livresom-qa@example.invalid")
                else:
                    # Provision the publisher-only identity in the cron user's Git config.
                    git(clone,"var","GIT_AUTHOR_IDENT")
                source=commit.criar_commit(clone,bundle,base)
                try:
                    git(clone,"push","origin","HEAD:refs/heads/main")
                except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
                    return "awaiting_git"
            else:
                source=base
                raw=commit.safe_read(clone,article)
                if CANON+article not in Links(raw).canonical or html.escape(payload["titulo"],quote=True).encode() not in raw:
                    raise ValueError("URL já ocupada por conteúdo divergente.")
                if commit.safe_read(clone,cover)!=photo:
                    raise ValueError("Foto da publicação divergente.")
            if not published(origin,article,cover,profile,job["image_sha256"],payload,photo):
                return "awaiting_site"
            status="published" if production else "published_qa"
            write_once(receipt,{"schema":1,"status":status,"id":ident,"revision":rev,"author":author,
                                "commit_seen":source,"verified_at":now.isoformat(),"url":origin+article})
            return status


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--pedido",required=True,type=Path)
    a.add_argument("--git-local",required=True,type=Path)
    a.add_argument("--site-local",required=True)
    v=a.parse_args()
    try:
        print(run(v.pedido,v.git_local,v.site_local))
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        a.exit(1,"Publicador QA interrompido sem emitir recibo; confira a fila e o remoto local.\n")
