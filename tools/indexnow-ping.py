#!/usr/bin/env python3
"""Ping IndexNow do Portal LivreSom — chamar a cada edição publicada.

Uso:
  python3 tools/indexnow-ping.py https://portal.livresom.com/noticias/<slug>.html [outras URLs...]
  python3 tools/indexnow-ping.py --slugs slug1 slug2   # monta as URLs das matérias

Envia POST https://api.indexnow.org/indexnow com host, key, keyLocation e
urlList. A chave é pública por design (arquivo <chave>.txt na raiz do site).
Resposta esperada: HTTP 200 (aceito) ou 202 (aceito, validação pendente).
"""
import json, sys, urllib.request, urllib.error

HOST = "portal.livresom.com"
KEY = "1528e142cb6345889b5e4a2acf0d9076"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"

def main(argv):
    if argv and argv[0] == "--slugs":
        urls = [f"https://{HOST}/noticias/{s}.html" for s in argv[1:]]
    else:
        urls = argv
    if not urls:
        print(__doc__); return 2
    payload = {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": urls}
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow HTTP {r.status} — {len(urls)} URL(s) enviada(s)")
            return 0
    except urllib.error.HTTPError as e:
        print(f"IndexNow HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")
        return 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
