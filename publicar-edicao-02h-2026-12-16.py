#!/usr/bin/env python3
"""Edição 02h de 16/12/2026: varredura dos 17 municípios sem fato novo em
Sombrio/Gaivota nem nas demais cidades (item 241 da coleta, parque infantil
de Timbé do Sul, já publicado em 14/12 — duplicidade evitada). Hora
preenchida com o item 210 da coleta (Câmara de Criciúma, multas por descarte
irregular de resíduos), conferido na fonte direta, conforme o complemento
da meta 50/10/40. Capa foto-realista inédita conferida visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 281, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0200-20261216" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

slug = "camara-criciuma-aprova-multas-descarte-irregular-residuos-pl-84-2026"
img = capa("media-generation-foto-jornal-stica-foto-realist-0-04c94980-6537-4eb8-8baf-b222bd726fc4.webp",
           "descarte-irregular-residuos-entulho-pneus-moveis-criciuma-20261216.webp")
titulo = "Câmara de Criciúma aprova multas de até 1.800 UFMs por descarte irregular de resíduos"
sub = ("Projeto de Lei nº 84/2026, do prefeito Vagner Espindola, foi aprovado por unanimidade; "
       "multas vão de 5 a 600 UFMs, com acréscimo em área de preservação e dobra em caso de reincidência")
corpo = [
 "Quem descartar lixo doméstico, móveis, pneus ou entulho de obras em local irregular em Criciúma poderá ser multado. A Câmara de Vereadores aprovou por unanimidade, na segunda-feira (14), o Projeto de Lei nº 84/2026, de autoria do prefeito Vagner Espindola, que prevê multas para pessoas e empresas que fizerem o descarte irregular de resíduos no município.",
 "As multas previstas vão de 5 a 600 Unidades Fiscais do Município (UFMs) e podem chegar a 1.800 UFMs por ocorrência, conforme os agravantes. O valor depende de fatores como o volume e o tipo de resíduo, a gravidade da infração e os danos causados.",
 "O projeto prevê ainda acréscimo de 50% na multa se o descarte ou a queima dos resíduos atingir áreas de preservação permanente, unidades de conservação ou corpos hídricos. Em caso de reincidência específica, a multa pode dobrar.",
 "O texto também exige a instalação e a manutenção de lixeiras adequadas nos imóveis. Nesses casos, a multa prevista é de 10 a 40 UFMs, se a irregularidade não for corrigida no prazo indicado após a notificação.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Vitrine do Sul e do portal Engeplus. Narração: repórter do Portal LivreSom."]
nova = {"slug": slug, "titulo": titulo, "subtitulo": sub, "resumo": sub[:160],
        "cidade": "Criciúma", "cidade_key": "criciuma", "categoria": "Política",
        "categoria_key": "politica", "data": "2026-12-16", "hora": "02:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": "Vitrine do Sul, com informações do portal Engeplus",
        "fonte_url": "https://www.vitrinedosul.com.br/noticia/6481/camara-de-criciuma-aprova-projeto-que-preve-multas-por-descarte-irregular-de-residuos-cn-67293",
        "destaque": False, "secao": "grid", "ordem": 160,
        "img_alt": "Entulho de obra, pneus usados, móveis velhos e sacos de lixo descartados em terreno baldio junto à calçada",
        "cidades_keys": ["criciuma"],
        "label": "Política · Criciúma · 16/12, 02:00", "data_cat": "", "data_city": "",
        "corpo": corpo}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (titulo + ". " + " ".join(corpo)).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 02h")
