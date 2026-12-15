#!/usr/bin/env python3
"""Edição das 19h de 15/12/2026: itens 232 e 233 da coleta das 18:21, ambos de
Torres/RS, conferidos nas páginas oficiais da Prefeitura de Torres.
Capas foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 271, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw_glob, destino_nome):
    src = sorted((BASE / "capas-raw-1900").glob(raw_glob))[0]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    destino = BASE / "images" / destino_nome
    if destino.exists(): print(destino.name,"ja existe"); return
    for q in (82,76,70,64,58,52,46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

capa("media-generation-capa-1900-torres-fiscalizacao-*.webp",
     "torres-prefeitura-brigada-militar-fiscalizacao-verao-20261215.webp")
capa("media-generation-capa-1900-torres-antiga-rodovi-*.webp",
     "torres-antiga-rodoviaria-novos-proprietarios-20261215.webp")

def base(slug, titulo, subtitulo, categoria, categoria_key,
         imagem, ordem, alt, fonte_nome, fonte_url):
    return {"slug": slug, "titulo": titulo, "subtitulo": subtitulo,
     "cidade": "Torres", "cidade_key": "torres",
     "categoria": categoria, "categoria_key": categoria_key,
     "data": "2026-12-15", "hora": "19:00",
     "resumo": subtitulo[:160],
     "imagem": imagem, "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "fonte_nome": fonte_nome, "fonte_url": fonte_url,
     "destaque": False, "secao": "grid", "ordem": ordem,
     "img_alt": alt, "cidades_keys": ["torres"],
     "label": f"{categoria} · Torres · 15/12, 19:00", "data_cat": "", "data_city": ""}

fiscalizacao = base("prefeitura-torres-brigada-militar-fiscalizacao-seguranca-verao-2026-2027",
 "Prefeitura de Torres e Brigada Militar alinham fiscalização e segurança para o verão 2026/2027",
 "Reunião na tarde desta terça-feira (15) reuniu Fiscalização, Vigilância Sanitária e o comando do 2º BPAT para ordenar a orla, cuidar da segurança alimentar e dar apoio às equipes na alta temporada",
 "Cidades", "cidades",
 "torres-prefeitura-brigada-militar-fiscalizacao-verao-20261215.webp", 151,
 "Reunião de planejamento com mapa da orla sobre a mesa e policial militar de farda, com a praia de Torres ao fundo pela janela",
 "Prefeitura de Torres/RS",
 "https://torres.rs.gov.br/2026/12/15/mais-integracao-e-seguranca-prefeitura-de-torres-e-brigada-militar-alinham-acoes-de-fiscalizacao-para-o-verao-2026-2027/")
fiscalizacao["corpo"] = [
 "A Prefeitura de Torres e a Brigada Militar alinharam, na tarde desta terça-feira (15), as ações integradas de fiscalização e segurança para a temporada de verão 2026/2027. A reunião reuniu as diretorias municipais de Fiscalização e de Vigilância Sanitária com o capitão Guilherme Hermeto Schneider, comandante da 2ª Companhia do 2º Batalhão de Policiamento em Áreas Turísticas, o 2º BPAT, sediado no município.",
 "Participaram do encontro o diretor de Fiscalização, Jairo Morelle, e o diretor da Vigilância Sanitária, Sandro Andrade. O objetivo é preparar a cidade para o grande fluxo de veranistas da alta temporada, com a orla organizada, alimentos comercializados dentro das exigências sanitárias e tranquilidade para moradores e turistas.",
 "Entre os focos definidos estão a segurança alimentar na orla, com acompanhamento rigoroso dos produtos vendidos à beira-mar; o ordenamento dos espaços públicos e da beira-mar, para a boa convivência e a qualidade dos serviços; e o apoio operacional da Brigada Militar e da Guarda Municipal às equipes municipais, para que a fiscalização ocorra com segurança em todo o município, tanto na faixa de orla quanto nos demais pontos de Torres.",
 "Segundo a prefeitura, a integração entre Fiscalização, Vigilância Sanitária, Guarda Municipal, Brigada Militar e demais órgãos públicos busca respostas mais ágeis e eficientes às demandas da temporada, valorizando quem trabalha dentro das normas e fortalecendo o turismo e a economia local.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]

rodoviaria = base("prefeito-torres-recebe-novos-proprietarios-area-antiga-rodoviaria",
 "Prefeito de Torres recebe representantes dos novos proprietários da área da antiga rodoviária",
 "Encontro no gabinete, na tarde desta terça-feira (15), reuniu integrantes da Casa Nobre e da Compagna Imóveis para tratar de novos investimentos e das perspectivas para a área",
 "Economia", "economia",
 "torres-antiga-rodoviaria-novos-proprietarios-20261215.webp", 150,
 "Dois empresários de costas, com prancheta, observando o terreno e o prédio desativado de uma antiga rodoviária em cidade litorânea",
 "Prefeitura de Torres/RS",
 "https://torres.rs.gov.br/2026/12/15/desenvolvimento-e-novos-investimentos-prefeito-recebe-representantes-dos-novos-proprietarios-da-area-da-antiga-rodoviaria-em-torres/")
rodoviaria["corpo"] = [
 "O prefeito de Torres, Delci Dimer, recebeu em seu gabinete, na tarde desta terça-feira (15), os representantes dos novos proprietários da área da antiga rodoviária do município. Participaram da agenda Vitor Mello e José Inácio, da Casa Nobre, além de Almeida e André, da Compagna Imóveis.",
 "Segundo a prefeitura, o grupo apresentou perspectivas de novos investimentos para Torres e tratou do crescimento do município. A área da antiga rodoviária ocupa uma localização estratégica da área urbana, e a chegada de novos proprietários com o propósito de investir no local é vista pela administração como um passo importante para o desenvolvimento integrado da cidade.",
 "A prefeitura informou que segue de portas abertas para o diálogo e para parcerias que impulsionem o progresso de Torres. O Portal LivreSom atualizará esta matéria assim que forem divulgados o projeto previsto para a área, os valores de investimento e os prazos.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]

novas = [fiscalizacao, rodoviaria]
slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)

artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    if destino.exists():
        print(destino.name,"ja existe")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration", "-of", "csv=p=0", str(destino)],
                   capture_output=True, text=True).stdout)
        return dur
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

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Cidades/Economia)
for n in novas:
    dur = tts((n["titulo"] + ". " + " ".join(n["corpo"])).replace("Maikon", "Máikon"),
              VOZ, BASE / "audios" / f"{n['slug']}.mp3")
    home[n["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{n['slug']}.mp3"}
    html = gp.render_artigo(n, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{n['slug']}.mp3" in html
    (BASE / "noticias" / f"{n['slug']}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 19h")
