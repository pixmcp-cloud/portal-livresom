#!/usr/bin/env python3
"""Matéria pro feed (16/12/2026), autoria de Jorge Pimentel: secretário de
Meio Ambiente de Balneário Gaivota registra BO após relatar ameaças ligadas
a notificação em área de dunas. Fato separado de alegação; sem dados
pessoais do BO além dos públicos na nota. Sincronizada com a main a6fa806."""
import importlib.util, json, subprocess, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 310, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

SLUG = "secretario-meio-ambiente-gaivota-registra-bo-ameacas-notificacao-dunas"
TITULO = "Secretário de Meio Ambiente de Balneário Gaivota registra boletim de ocorrência após relatar ameaças por notificação em área de dunas"
SUB = "Gerson Jesus da Silva Pimentel, secretário de Meio Ambiente e diretor de Projetos, relatou à Polícia Civil ter recebido mensagens com intimidações e ameaças depois de notificação a construção irregular nas dunas da orla"
CORPO = [
 "O secretário de Meio Ambiente e diretor de Projetos da Prefeitura de Balneário Gaivota, Gerson Jesus da Silva Pimentel, registrou boletim de ocorrência na tarde desta quarta-feira (16 de dezembro de 2026), após relatar ter sofrido ameaças por aplicativo de mensagens, logo depois de uma notificação referente a uma construção irregular na área de dunas da orla do município.",
 "De acordo com o registro da Delegacia de Polícia de Balneário Gaivota (BO 1398389/2026-BO-00214.2026.0001520), o comunicante informou que sua equipe realizou nova notificação a uma residência construída de forma irregular nas dunas da orla ainda nesta quarta-feira.",
 "Ainda conforme o boletim, no fim da tarde, por volta das 17h, ele passou a receber mensagens de um número de telefone desconhecido fazendo referência à notificação feita pela equipe municipal e contendo intimidações e ameaças, incluindo menções ao local onde mora e ameaças com arma de fogo.",
 "O caso foi registrado na Polícia Civil sob os fatos comunicados de ameaça e desacato, com anexação de capturas de tela das mensagens recebidas. O autor das mensagens ainda não foi identificado, e o registro relata a versão apresentada pelo comunicante.",
 "No boletim, o secretário manifestou o desejo de decidir posteriormente sobre o direito de representação ou queixa, dentro do prazo legal de seis meses previsto em lei.",
 "Por Jorge Pimentel — Portal LivreSom. Narração: repórter do Portal LivreSom."]

nova = {"slug": SLUG, "titulo": TITULO, "subtitulo": SUB, "resumo": SUB[:160],
    "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
    "categoria": "Polícia", "categoria_key": "policia",
    "data": "2026-12-16", "hora": "19:19",
    "imagem": "gerson-pimentel-secretario-meio-ambiente-gaivota-20261216.webp",
    "img_w": 721, "img_h": 1600,
    "imagem_credito": "Divulgação", "imagem_tipo": "foto",
    "fonte_nome": "Delegacia de Polícia de Balneário Gaivota, boletim de ocorrência 1398389/2026-BO-00214.2026.0001520",
    "fonte_url": "",
    "destaque": False, "secao": "grid", "ordem": 190,
    "img_alt": "Gerson Pimentel, secretário de Meio Ambiente de Balneário Gaivota, sentado à mesa de trabalho em seu gabinete",
    "label": "Polícia · Balneário Gaivota · 16/12, 19:19",
    "data_cat": "", "data_city": "",
    "autor": "Jorge Pimentel", "autor_url": "/pimentel.html",
    "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
    "corpo": CORPO}
assert SLUG not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{SLUG}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (TITULO + ". " + " ".join(CORPO)).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:300], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[SLUG] = {"seconds": round(dur, 2), "src": f"/audios/{SLUG}.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{SLUG}.mp3" in html
assert "jorge-pimentel-colunista-20261215-480.webp" in html
assert 'href="/pimentel.html"' in html
(BASE / "noticias" / f"{SLUG}.html").write_text(html, encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|maikon|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK materia gerson pimentel bo")
