#!/usr/bin/env python3
"""Official cron entry point. Run privately as the scoped publisher identity."""
from datetime import datetime
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import re
import subprocess

spec=spec_from_file_location("column_publisher",Path(__file__).with_name("publicar-fila-coluna-qa.py"))
worker=module_from_spec(spec)
spec.loader.exec_module(worker)

def log_refusal(queue,job,error):
    # Private diagnostic only: exception class/message and git subcommand.
    # Never log the request payload, photo, credentials or stderr contents.
    detail=""
    if isinstance(error,subprocess.CalledProcessError) and error.cmd:
        detail=" git:"+" ".join(str(part) for part in error.cmd[1:3])
    line=(f"{datetime.now().isoformat(timespec='seconds')} {job.name} "
          f"{type(error).__name__}: {str(error)[:300]}{detail}\n")
    try:
        with open(queue/"publisher-error.log","a",encoding="utf-8") as f:
            f.write(line)
    except OSError:
        pass

def main():
    private=worker.OFFICIAL_PRIVATE
    marker=private/"column-direct-production.enabled"
    if marker.is_symlink() or not marker.is_file():
        return
    queue=private/"professional-v1"
    pending=sorted((p for p in queue.glob("publication-*.json")
                    if re.fullmatch(r"publication-[a-f0-9]{32}\.json",p.name)
                    and not (queue/p.name.replace("publication-","receipt-",1)).is_file()),
                   key=lambda p:p.stat().st_mtime)
    # Anti-duplicado/empacar: mesmo autor+título já publicado vira recibo
    # duplicate_of (sai da fila); pendente repetido espera o primeiro.
    seen={}
    for job in list(pending):
        try:
            data=json.loads(job.read_text(encoding="utf-8"))
            key=((data.get("author") or ""),((data.get("payload") or {}).get("titulo") or "").strip().lower())
        except (OSError,ValueError):
            continue
        if key in seen:
            first=seen[key]
            receipt=queue/("receipt-"+first.name[12:])
            if receipt.is_file():
                try:
                    r=json.loads(receipt.read_text(encoding="utf-8"))
                except (OSError,ValueError):
                    r={}
                if r.get("status")=="published":
                    dup={"schema":1,"status":"duplicate_of","id":job.name[12:-5],
                         "revision":data.get("revision"),"author":data.get("author"),
                         "duplicate_of":first.name[12:-5],"url":r.get("url"),
                         "commit_seen":r.get("commit_seen")}
                    (queue/("receipt-"+job.name[12:])).write_text(json.dumps(dup,ensure_ascii=False),encoding="utf-8")
                    pending.remove(job); continue
            pending.remove(job); continue
        seen[key]=job
    for job in pending[:10]:
        try:
            status=worker.consume(job,worker.OFFICIAL_REMOTE,worker.CANON,None,production=True)
        except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as error:
            log_refusal(queue,job,error)
            print("column: refused; no confirmation")
            continue
        print("column:",status)
        # awaiting_git/awaiting_site não empaca a fila: tenta o próximo
        # e este de novo na próxima rodada do cron.

if __name__=="__main__":
    main()
