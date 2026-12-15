#!/usr/bin/env python3
"""Edição 23h 14/12/2026: item 209 da coleta (CISAMESC), pauta
confirmada no edital oficial do DOM/SC (eleição dos conselhos).
Sem fato novo em Sombrio/Gaivota; Criciúma segue segurada (50/10/40)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 252, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(src, nome):
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x, 0, x+nw, h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0, y, w, y+nh))
    im = im.resize((1200, 800))
    destino = BASE / "images" / nome
    assert not destino.exists(), destino
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q)
        if destino.stat().st_size <= 120_000: break
    print(nome, destino.stat().st_size, "q", q, flush=True)

capa("/tmp/portal-23h/media-generation-capa-cisamesc-assembleia-23h-0-4c211473-5b0d-41c1-b0c0-46c7c728e8b2.webp",
     "cisamesc-assembleia-prefeitos-eleicao-conselhos-ararangua-2026.webp")

r = {"slug": "cisamesc-assembleia-prefeitos-quinta-17-eleicao-conselhos-ararangua",
 "titulo": "Prefeitos da AMESC se reúnem na quinta-feira (17), em Araranguá, para eleger os conselhos do CISAMESC",
 "subtitulo": "Assembleia geral extraordinária do consórcio de saúde foi convocada pelo presidente Alex Sandro Pereira Bianchin, prefeito de São João do Sul; primeira chamada às 10h30, na sede do consórcio, no Centro Cívico",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-14", "hora": "23:00",
 "resumo": "CISAMESC convoca prefeitos dos municípios consorciados para assembleia na quinta (17), em Araranguá, com eleição dos conselhos Administrativo e Fiscal"[:160],
 "imagem": "cisamesc-assembleia-prefeitos-eleicao-conselhos-ararangua-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade deste aviso: assembleia na quinta-feira, 17/12/2026, com primeira convocação às 10h30 (edital de convocação do CISAMESC, publicado no Diário Oficial dos Municípios de Santa Catarina em 11/12/2026). Depois disso, considere encerrado e confira a atualização mais recente.",
  "Os prefeitos dos municípios consorciados ao Consórcio Público Intermunicipal de Saúde da AMESC, o CISAMESC, foram convocados para a Assembleia Geral Extraordinária nº 006/2026, marcada para a quinta-feira (17), de forma presencial, em Araranguá.",
  "A convocação é do presidente do consórcio, Alex Sandro Pereira Bianchin, prefeito de São João do Sul. A reunião será na sede administrativa do CISAMESC, na Avenida XV de Novembro, nº 911, no bairro Centro Cívico, com primeira convocação às 10h30, contando com a maioria simples dos consorciados, e segunda chamada às 10h45, com qualquer número de presentes.",
  "Na ordem do dia estão a eleição dos membros dos Conselhos Administrativo e Fiscal do consórcio e assuntos gerais. O CISAMESC é o consórcio que reúne os municípios da AMESC na área da saúde, com sede em Araranguá.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina — edital de convocação do CISAMESC (11/12/2026)",
 "fonte_url": "https://staticdom.consorciociga.gov.br/?r=site/autopublicacaoAssinado&id=9053215",
 "destaque": False, "secao": "grid", "ordem": 131,
 "img_alt": "Prefeitos reunidos em torno de mesa de reunião com papéis e microfone, em sala administrativa",
 "cidades_keys": ["ararangua"],
 "label": "Saúde · Araranguá · 14/12, 23:00", "data_cat": "", "data_city": ""}

assert r["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, r] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", destino.name, x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:qvd_03311", BASE / "audios" / f"{r['slug']}.mp3")  # Saúde
home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
html = gp.render_artigo(r, artigos)
assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
(BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas brasil-e-mundo")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 23h")
