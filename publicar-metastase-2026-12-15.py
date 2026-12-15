#!/usr/bin/env python3
"""Edição das 11h de 15/12/2026: Operação Metástase (Polícia Civil RS) com
mandados cumpridos também em Torres/RS. Fonte oficial: pc.rs.gov.br,
15/12/2026 07h38. Foto real DCS/Polícia Civil."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 260, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# Capa: foto real das apreensões (DCS/Polícia Civil RS, 800x600), corte 3:2.
src = Path("/tmp/metastase-2.jpeg")
im = Image.open(src).convert("RGB")
w, h = im.size
nh = int(w * 2 / 3)
y = max(0, (h - nh) // 2 - 20)
im = im.crop((0, y, w, y + nh)).resize((1200, 800), Image.LANCZOS)
destino = BASE / "images" / "operacao-metastase-apreensoes-denarc-torres-2026.webp"
assert not destino.exists(), destino
for q in (82, 76, 70, 64, 58, 52, 46):
    im.save(destino, "WEBP", quality=q, method=6)
    if destino.stat().st_size <= 120_000: break
print(destino.name, destino.stat().st_size, "q", q, flush=True)

m = {"slug": "operacao-metastase-torres-34-presos-faccao-vale-dos-sinos",
 "titulo": "Operação Metástase cumpre mandados em Torres e prende 34 em ação contra facção do Vale dos Sinos",
 "subtitulo": "Polícia Civil do RS deflagrou a operação nesta terça-feira (15), com 40 mandados de prisão preventiva e 37 de busca e apreensão em cinco cidades gaúchas e em Penha (SC)",
 "cidade": "Torres", "cidade_key": "torres",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-15", "hora": "11:00",
 "resumo": "Operação Metástase, da Polícia Civil do RS, cumpre mandados em Torres e prende 34 pessoas ligadas a facção do Vale dos Sinos"[:160],
 "imagem": "operacao-metastase-apreensoes-denarc-torres-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "DCS/Polícia Civil RS", "imagem_tipo": "foto",
 "corpo": [
  "A Polícia Civil do Rio Grande do Sul deflagrou nesta terça-feira (15) a Operação Metástase, contra uma organização criminosa oriunda do Vale dos Sinos. Os mandados judiciais foram cumpridos também em Torres, no Litoral Norte gaúcho, cidade vizinha ao sul catarinense.",
  "Ao todo, são 77 medidas judiciais: 40 mandados de prisão preventiva e 37 de busca e apreensão, cumpridos em Porto Alegre, São Leopoldo, Novo Hamburgo, Sapucaia do Sul e Torres, além de Penha, em Santa Catarina. Até a divulgação do balanço, 34 pessoas haviam sido presas. Nas buscas, os policiais apreenderam kit Roni, munições e dinheiro.",
  "Segundo a investigação da 2ª Delegacia de Investigação do Narcotráfico (2ª DIN/Denarc), o grupo atuava no tráfico de drogas, no comércio ilegal de armas e no planejamento de crimes violentos. A polícia apura ainda a interferência em um julgamento do Tribunal do Júri, mediante pagamento a uma testemunha para mudar a versão em benefício de um integrante da organização que respondia por homicídio.",
  "O delegado Wesley Lopes, titular da 2ª DIN/Denarc, destacou a circulação de armamento de alto poder ofensivo entre os investigados, como pistolas, espingarda calibre 12, fuzil e granadas, além de coletes balísticos. De acordo com ele, as prisões preventivas têm como objetivo desarticular a estrutura do grupo, interromper as atividades e impedir novas interferências na produção de provas.",
  "O diretor de Investigações do Denarc, delegado Alencar Carraro, afirmou que a organização contava com integrantes que seguiam atuando mesmo de dentro da penitenciária de segurança máxima, e que a operação alcança a estrutura em todos os níveis ao mesmo tempo, da liderança à base. Denúncias podem ser feitas ao Disque-Denúncia do Denarc, pelo telefone 0800 518 518.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Civil do Rio Grande do Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Polícia Civil do Rio Grande do Sul",
 "fonte_url": "https://www.pc.rs.gov.br/operacao-metastase-mira-organizacao-criminosa-ligada-ao-trafico-de-drogas-e-comercio-ilegal-de-armas-no-rs",
 "destaque": False, "secao": "grid", "ordem": 139,
 "img_alt": "Arma, munições e dinheiro apreendidos expostos em bancada da Polícia Civil durante a Operação Metástase",
 "cidades_keys": ["torres"],
 "label": "Polícia · Torres · 15/12, 11:00", "data_cat": "", "data_city": ""}

novos = [m]
slugs = {a["slug"] for a in artigos}
assert all(r["slug"] not in slugs for r in novos)
artigos = [alpha] + novos + artigos[1:]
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

# Polícia: Stalwart Gong
vozes = {m["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424"}
for r in novos:
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              vozes[r["slug"]], BASE / "audios" / f"{r['slug']}.mp3")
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
print("OK metastase")
