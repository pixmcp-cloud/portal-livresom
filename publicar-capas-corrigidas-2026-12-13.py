#!/usr/bin/env python3
"""Correção de capas 13/12/2026 (reclamação Maikon 22:38: capa repetida + desenho).
Auditoria visual completa (216 matérias): 27 grupos duplicados (39 trocas),
23 desenho/card/arte, +1 giroflex parecida = 62 capas novas foto-realistas
inéditas (imagens-capas-corrigidas-20261213/lote1..6.json, 1200x800 webp).
Troca só imagem/alt/crédito/tipo/dimensões no noticias.json e, cirurgicamente,
na página da matéria (og/twitter/JSON-LD/img/figcaption) — regenerar pelo
template regrediria portal-extras v20261213-banner1 e mudaria relacionadas.
Título/texto/data/slug/ordem intactos; Alpha fixada continua 1º registro.
dHash: nenhuma das 62 duplica entre si nem com as mantidas (distância >8/64).
"""
import glob, html as htmlmod, json, re, shutil, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE / "imagens-capas-corrigidas-20261213"
items = []
for f in sorted(glob.glob(str(SRC / "lote*.json"))):
    items += json.load(open(f, encoding="utf-8"))
assert len(items) == 62 and len({i["slug"] for i in items}) == 62

arts = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert arts[0]["slug"].startswith("telemensagem-alpha") and arts[0].get("fixado") is True
by = {a["slug"]: a for a in arts}
antes = [(a["slug"], a["titulo"], a.get("data")) for a in arts]

for i in items:
    a = by[i["slug"]]
    velha = a["imagem"]
    nova = i["arquivo"]
    destino = BASE / "images" / nova
    origem = SRC / nova
    assert origem.exists(), origem
    if destino.exists():
        assert destino.read_bytes() == origem.read_bytes(), f"{nova} já existe com outro conteúdo"
    else:
        shutil.copyfile(origem, destino)
    # página da matéria: troca cirúrgica (4 ocorrências do arquivo antigo)
    pagina = BASE / "noticias" / f"{i['slug']}.html"
    h = pagina.read_text(encoding="utf-8")
    assert h.count(velha) == 4, (i["slug"], h.count(velha))
    h = h.replace(velha, nova)
    alt = htmlmod.escape(i["alt_pt"], quote=True)
    h, n = re.subn(r'(<img src="\.\./images/' + re.escape(nova) + r'" alt=")[^"]*(")',
                   lambda m: m.group(1) + alt + m.group(2), h, count=1)
    assert n == 1, i["slug"]
    h, n = re.subn(r"<figcaption>.*?</figcaption>",
                   "<figcaption>Imagem ilustrativa</figcaption>", h, count=1)
    assert n == 1, i["slug"]
    h = re.sub(r'(<meta property="og:image:width" content=")\d+(")', r"\g<1>1200\g<2>", h)
    h = re.sub(r'(<meta property="og:image:height" content=")\d+(")', r"\g<1>800\g<2>", h)
    pagina.write_text(h, encoding="utf-8")
    # registro
    a["imagem"] = nova
    a["img_alt"] = i["alt_pt"]
    a["imagem_credito"] = "Imagem ilustrativa"
    a["imagem_tipo"] = "ilustrativa"
    a["img_w"] = 1200
    a["img_h"] = 800
    print("capa", i["slug"], velha, "->", nova)

assert [(a["slug"], a["titulo"], a.get("data")) for a in arts] == antes
assert arts[0].get("fixado") is True and arts[0].get("destaque") is True
(BASE / "noticias.json").write_text(
    json.dumps(arts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(arts))
subprocess.run([sys.executable, "tools/gerar-feed.py", "--limite", "50"],
               cwd=BASE, check=True)
subprocess.run([sys.executable, "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("CONCLUIDO 62 capas")
