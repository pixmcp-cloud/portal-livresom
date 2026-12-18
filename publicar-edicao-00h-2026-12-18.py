#!/usr/bin/env python3
"""Edição 00h 18/12/2026: prisão por tráfico em Sombrio (item 345 da coleta).
Fonte oficial citada em texto, sem link de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 362, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-00h-20261218"
NOVAS = [
 {"slug": "sombrio-pm-prende-homem-18-anos-trafico-apreende-447-kg-maconha-cocaina-crack",
  "raw": "media-generation-foto-jornal-stica-foto-realist-0-f2ff0b65-58f6-4aed-808b-08e86320cc02.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424", "ordem": 243,
  "titulo": "PM de Sombrio prende homem de 18 anos por tráfico e apreende 4,47 kg de maconha, cocaína e crack",
  "subtitulo": "Ação da 2ª Companhia do 19º BPM teve apoio do Canil e do cão policial Argo; também foram apreendidas 132 porções de cocaína e 73 gramas de crack",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
  "categoria": "Polícia", "categoria_key": "policia",
  "resumo": "PM de Sombrio prendeu um homem de 18 anos por tráfico e apreendeu 4,47 kg de maconha, 132 porções de cocaína e 73 g de crack",
  "corpo": [
   "Um homem de 18 anos foi preso por tráfico de drogas em Sombrio durante diligências da Polícia Militar, segundo divulgou a 2ª Companhia do 19º Batalhão de Polícia Militar (BPM) nesta quinta-feira (17). A ação contou com o apoio do Canil e do cão policial Argo.",
   "De acordo com a PM, foram apreendidos 4,470 quilos de maconha, 132 porções de cocaína e 73 gramas de crack. Os policiais também recolheram duas balanças de precisão e um aparelho celular, materiais que serão analisados no inquérito.",
   "O jovem foi detido e o caso segue para os procedimentos da Polícia Civil. Como em toda ocorrência policial, a responsabilidade criminal só é definida ao fim do processo, com direito à defesa.",
   "Denúncias sobre tráfico de drogas em Sombrio e na região podem ser feitas de forma anônima pelos canais oficiais da Polícia Militar, pelo telefone 190 em situações de emergência.",
   "O Portal LivreSom atualizará esta matéria assim que a Polícia Militar confirmar o bairro e o horário da prisão e para onde o detido foi encaminhado.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Sombrio (2ª Companhia do 19º BPM). Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Polícia Militar de Sombrio (2ª Companhia do 19º BPM)",
  "img_alt": "Viatura policial com luzes acesas em rua residencial à noite, com policial e cão do Canil na calçada",
  "label": "Polícia · Sombrio · 18/12, 00:00"},
]
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
def gerar_audio(a, audio_nome, texto, voz):
    destino = BASE / "audios" / audio_nome
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", voz],
                           input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", audio_nome, x.stdout.strip()[:300], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(audio_nome, destino.stat().st_size, round(dur, 2), flush=True)
    home[a["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{audio_nome}"}
    html = gp.render_artigo(a, artigos)
    assert html.count('name="portal:audio"') == 1 and audio_nome in html
    (BASE / "noticias" / f"{a['slug']}.html").write_text(html, encoding="utf-8")

slugs = [a["slug"] for a in artigos]
novos = []
for n in NOVAS:
    slug = n["slug"]; assert slug not in slugs
    nova = {"slug": slug, "data": "2026-12-18", "hora": "00:00",
     "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
     "titulo": n["titulo"], "subtitulo": n["subtitulo"],
     "cidade": n["cidade"], "cidade_key": n["cidade_key"],
     "cidades_keys": n["cidades_keys"], "categoria": n["categoria"],
     "categoria_key": n["categoria_key"], "resumo": n["resumo"][:160],
     "corpo": n["corpo"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
     "ordem": n["ordem"], "img_alt": n["img_alt"], "label": n["label"]}
    out = BASE / f"images/{slug}.webp"
    if not out.exists():
        im = Image.open(RAW / n["raw"]).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)
    novos.append((nova, n["voz"]))

artigos = [alpha] + [n for n, v in novos] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
for nova, voz in novos:
    gerar_audio(nova, f"{nova['slug']}.mp3",
                nova["titulo"] + ". " + " ".join(p for p in nova["corpo"] if not p.startswith("⏳")), voz)
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas|maikon)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 00h 18/12")
