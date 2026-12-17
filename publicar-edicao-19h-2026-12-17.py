#!/usr/bin/env python3
"""Edição 19h 17/12/2026: documentário do balonismo em cinema ao ar livre em
Torres (item 329 da coleta das 18:21, AeroJota citado em texto) e atualização
da matéria do Posto de Guarda-Vidas da Gaivota (item 295: cerimônia aberta à
comunidade confirmada para 22/12, 10h; Gaivota Online citado em texto)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 353, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-19h-20261217"
NOVAS = [
 {"slug": "torres-documentario-ceu-nos-olhos-de-um-balao-cinema-ao-ar-livre-sabado",
  "raw": "media-generation-photo-realistic-news-photograp-0-44dad338-b6b1-412c-b3d3-a14d29eff83b.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424", "ordem": 233,
  "titulo": "Documentário sobre o balonismo de Torres terá cinema ao ar livre neste sábado (19), na Praça XV",
  "subtitulo": "“Céu nos Olhos de um Balão” conta quase quatro décadas do Festival Internacional de Balonismo; sessão aberta ao público começa às 20h",
  "cidade": "Torres", "cidade_key": "torres",
  "cidades_keys": ["torres"],
  "categoria": "Cultura", "categoria_key": "cultura",
  "resumo": "Documentário “Céu nos Olhos de um Balão” será exibido ao ar livre neste sábado (19), às 20h, na Praça XV de Novembro, em Torres",
  "corpo": [
   "⏳ Validade desta agenda: exibição neste sábado, 19 de dezembro de 2026, às 20h, na Praça XV de Novembro, em Torres (RS). Por ser ao ar livre, acompanhe os canais oficiais para eventuais alterações por causa do tempo.",
   "Torres troca, por uma noite, o espetáculo dos balões no céu pela tela do cinema ao ar livre. Neste sábado (19), às 20h, a Praça XV de Novembro recebe a exibição do documentário “Céu nos Olhos de um Balão”, aberto ao público, sobre a história do Festival Internacional de Balonismo de Torres.",
   "O filme retrata a dimensão humana do festival: os balões em formatos especiais, o calor dos queimadores, a expectativa das decolagens e a emoção das famílias que, há quase quatro décadas, transformaram Torres em referência internacional do balonismo. O festival começou em 1989, com apenas dez balões, e hoje atrai competidores nacionais e estrangeiros ao litoral norte gaúcho.",
   "O projeto tem apoio institucional da Prefeitura de Torres, por meio da Secretaria Municipal de Turismo, pelo Chamamento Público nº 006/2026. A sessão é uma opção de passeio também para moradores de Passo de Torres, São João do Sul, Praia Grande e Sombrio, que ficam a poucos quilômetros de Torres.",
   "Quem for deve levar agasalho leve e calçado confortável, manter as crianças acompanhadas e respeitar as orientações dos organizadores na praça. O Portal LivreSom atualizará esta matéria assim que a Prefeitura de Torres confirmar eventual mudança de local ou horário em razão do tempo.",
   "Por Máikon Cristian — Portal LivreSom, com informações do AeroJota e da Prefeitura de Torres. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "AeroJota, com apoio institucional da Prefeitura de Torres (Secretaria Municipal de Turismo)",
  "img_alt": "Famílias assistindo a cinema ao ar livre à noite em praça, com balões coloridos sobre o mar na tela grande",
  "label": "Cultura · Torres · 17/12, 19:00"},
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
        print("tts", audio_nome, x.stdout.strip()[:200], flush=True)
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
    nova = {"slug": slug, "data": "2026-12-17", "hora": "19:00",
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

gv = next(a for a in artigos if a["slug"] == "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro")
bloco = ("Atualização — 17/12/2026 hr19:00: a cerimônia de inauguração do novo Posto Central de "
 "Guarda-Vidas, na terça-feira, 22 de dezembro, às 10h, na Avenida Beira-Mar, no Centro, será aberta "
 "à comunidade, segundo o Gaivota Online. A data de 22/12 é a da entrega oficial da estrutura de "
 "160 metros quadrados, com sala de observação elevada, para as equipes do Corpo de Bombeiros Militar "
 "na temporada de verão. O Portal LivreSom atualizará esta matéria assim que a Prefeitura de "
 "Balneário Gaivota divulgar a programação completa da cerimônia.")
if not any(p.startswith("Atualização — 17/12/2026 hr19:00") for p in gv["corpo"]):
    gv["corpo"] = [p.replace("segunda-feira, 22/12/2026", "terça-feira, 22/12/2026") for p in gv["corpo"]]
    gv["corpo"] = [gv["corpo"][0], bloco] + gv["corpo"][1:]
gv["audio"] = "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro-v2.mp3"

artigos = [alpha] + [n for n, v in novos] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
for nova, voz in novos:
    gerar_audio(nova, f"{nova['slug']}.mp3",
                nova["titulo"] + ". " + " ".join(p for p in nova["corpo"] if not p.startswith("⏳")), voz)
gerar_audio(gv, gv["audio"], gv["titulo"] + ". " + " ".join(p for p in gv["corpo"] if not p.startswith("⏳")),
            "avocado_v2:vdc_5723_pt_br_2324b424")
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
print("OK edicao 19h 17/12")
