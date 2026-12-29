#!/usr/bin/env python3
"""Official cron: shared scan lock, exact-content dedupe, verified receipts."""
from datetime import datetime, timedelta
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
from zoneinfo import ZoneInfo

spec=spec_from_file_location("column_publisher",Path(__file__).with_name("publicar-fila-coluna-qa.py"))
worker=module_from_spec(spec)
spec.loader.exec_module(worker)

def log_refusal(queue,job,error):
    # No payload, photo, credentials or stderr are written.
    detail=""
    if isinstance(error,subprocess.CalledProcessError) and error.cmd:
        detail=" git:"+" ".join(str(part) for part in error.cmd[1:3])
    line=(f"{datetime.now().isoformat(timespec='seconds')} {job.name} "
          f"{type(error).__name__}{detail}\n")
    try:
        fd=os.open(queue/"publisher-error.log",os.O_WRONLY|os.O_APPEND|os.O_CREAT|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,"a",encoding="utf-8") as f: f.write(line)
    except OSError:
        pass

def read_json(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("invalid private queue file")
    if path.stat().st_size > 10*1024*1024:
        raise ValueError("oversized queue file")
    item=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(item,dict): raise ValueError("invalid queue record")
    return item

def canonical(author):
    return {"maikon-cristian":"maikon"}.get(author,author)

def content_key(job):
    p=job.get("payload") or {}
    author=canonical(job.get("author"))
    title=p.get("titulo")
    body=p.get("texto")
    if not isinstance(author,str) or not re.fullmatch(r"[a-z0-9-]+",author) or not isinstance(title,str) or not isinstance(body,str) or not title.strip() or not body.strip():
        raise ValueError("invalid content identity")
    normalized=body.replace("\r\n","\n").replace("\r","\n").strip()
    return (author,title.strip().lower(),hashlib.sha256(normalized.encode("utf-8")).hexdigest())

def receipt_path(queue,job):
    return queue/("receipt-"+job.name[12:])

def valid_published_receipt(job, data, receipt):
    ident=job.name[12:-5]
    author=canonical(data.get("author"))
    sha=receipt.get("commit_seen")
    return (receipt.get("schema")==1 and receipt.get("status")=="published"
            and receipt.get("id")==ident and receipt.get("revision")==data.get("revision")
            and canonical(receipt.get("author"))==author
            and isinstance(sha,str) and re.fullmatch(r"[a-f0-9]{40}",sha) and sha!="0"*40
            and receipt.get("url")==worker.CANON+author+"/coluna-"+ident+".html")

BRASILIA=ZoneInfo("America/Sao_Paulo")

def due_at(requested):
    if type(requested) is not int or requested<=0:
        raise ValueError("invalid request time")
    submitted=datetime.fromtimestamp(requested,BRASILIA)
    noon=submitted.replace(hour=12,minute=0,second=0,microsecond=0)
    return noon+(timedelta(days=1) if submitted>noon else timedelta())

def process_queue(queue, now=None):
    now=now or datetime.now(BRASILIA)
    # The daily sweep starts at noon; retries may continue for that day's eligible work.
    if now.astimezone(BRASILIA).hour<12: return

    # All jobs, not just pending: otherwise a receipt hides the original next round.
    jobs=sorted((p for p in queue.glob("publication-*.json") if
                 re.fullmatch(r"publication-[a-f0-9]{32}\.json",p.name) and not p.is_symlink()),
                key=lambda p:(p.stat().st_mtime,p.name))
    records=[]; published={}; blocked=set()
    for job in jobs:
        try:
            data=read_json(job)
            if data.get("status")!="pending": continue
            key=content_key(data)
            rec=receipt_path(queue,job)
            if rec.exists() or rec.is_symlink():
                result=read_json(rec)
                if valid_published_receipt(job,data,result):
                    published.setdefault(key,(job,data,result))
                elif result.get("status")!="duplicate_of":
                    blocked.add(key)
                    raise ValueError("unverified receipt")
            else:
                if due_at(data.get("requested_at"))<=now: records.append((job,data,key))
        except (OSError,ValueError,KeyError,TypeError) as error:
            log_refusal(queue,job,error)
    def last_attempt(record):
        job,data,key=record
        path=queue/("attempt-"+job.name[12:])
        try:
            last=read_json(path).get("attempted_at",0)
            return (float(last),data["requested_at"],job.name)
        except (OSError,ValueError,KeyError,TypeError):
            return (0,data.get("requested_at",0),job.name)
    primary={}
    for job,data,key in sorted(records,key=lambda item:(0 if last_attempt(item)[0]>0 else 1,item[1]["requested_at"],item[0].stat().st_mtime,item[0].name)):
        primary.setdefault(key,job)
    records.sort(key=last_attempt)
    attempts=0; waiting=set(blocked)
    for job,data,key in records:
        if attempts>=10: break
        if key in waiting or (key not in published and primary.get(key)!=job): continue
        attempts+=1
        try:
            attempt_path=queue/("attempt-"+job.name[12:])
            if attempt_path.is_symlink(): raise ValueError("invalid attempt path")
            worker.write_once(attempt_path,{"attempted_at":now.timestamp()})
            if key in published:
                original,original_data,r=published[key]
                # Verify canonical page, image and catalog again before attesting a duplicate.
                ident,rev,author,slug,cover,photo,payload=worker.plan.entrada(original_data)
                profile=author+".html"
                # Canonical profile slugs in catalog are maikon.html, franco.html, pimentel.html.
                if not worker.published(worker.CANON,author+"/"+slug+".html",cover,profile,original_data["image_sha256"],payload,photo):
                    waiting.add(key)
                    continue
                dup={"schema":1,"status":"duplicate_of","id":job.name[12:-5],
                     "revision":data["revision"],"author":data["author"],
                     "duplicate_of":original.name[12:-5],"url":r["url"],
                     "commit_seen":r["commit_seen"]}
                worker.write_once(receipt_path(queue,job),dup)
                print("column: duplicate_of")
                continue
            status=worker.consume(job,worker.OFFICIAL_REMOTE,worker.CANON,None,production=True)
            print("column:",status)
            if status=="published":
                r=read_json(receipt_path(queue,job))
                if not valid_published_receipt(job,data,r): raise ValueError("unverified receipt")
                published[key]=(job,data,r)
            else:
                waiting.add(key)
        except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as error:
            waiting.add(key)
            log_refusal(queue,job,error)
            print("column: refused; no confirmation")

def main():
    private=worker.OFFICIAL_PRIVATE
    marker=private/"column-direct-production.enabled"
    if marker.is_symlink() or not marker.is_file(): return
    queue=private/"professional-v1"
    if queue.is_symlink() or not queue.is_dir() or stat.S_IMODE(queue.stat().st_mode)&0o077: return
    # Serialize scan/reconciliation across cron invocations without holding PHP draft locks.
    fd=os.open(queue/".column-cron.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"a+") as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: return
        process_queue(queue)

if __name__=="__main__":
    main()
