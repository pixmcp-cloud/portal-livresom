#!/usr/bin/env python3
"""Edição das 13h de 15/12/2026: aviso amarelo INMET sábado (19) com
Sombrio/Gaivota na área (item 216 da coleta) + Dia de Campo do arroz
Epagri em Turvo (item 217). Capas foto-realistas inéditas conferidas."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 261, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw_glob, destino_nome):
    src = sorted((BASE / "capas-raw-1300").glob(raw_glob))[0]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    destino = BASE / "images" / destino_nome
    assert not destino.exists(), destino
    for q in (82,76,70,64,58,52,46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

capa("media-generation-capa-1300-inmet-sabado-*.webp", "inmet-aviso-amarelo-tempestade-sabado-19-sombrio-gaivota-20261215.webp")
capa("media-generation-capa-1300-turvo-arroz-*.webp", "epagri-dia-campo-arroz-turvo-lavoura-20261215.webp")

inmet = {"slug": "inmet-aviso-amarelo-tempestade-sabado-19-sombrio-gaivota",
 "titulo": "INMET emite aviso amarelo de tempestade para sábado (19), com Sombrio e Balneário Gaivota na área",
 "subtitulo": "Aviso de perigo potencial prevê chuva de até 50 milímetros no dia, ventos de 40 a 60 km/h e granizo; instabilidade volta entre a noite de sexta (18) e o sábado",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Clima", "categoria_key": "clima",
 "data": "2026-12-15", "hora": "13:00",
 "resumo": "INMET emite aviso amarelo de tempestade para sábado (19), com Sombrio, Balneário Gaivota e cidades da AMESC na área"[:160],
 "imagem": "inmet-aviso-amarelo-tempestade-sabado-19-sombrio-gaivota-20261215.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade deste alerta: sábado, 19/12/2026, até as 23h59 (INMET). Depois disso, considere encerrado e confira a atualização mais recente.",
  "O Instituto Nacional de Meteorologia (INMET) emitiu aviso de tempestade de grau amarelo, o nível de perigo potencial, para o próximo sábado (19), com Sombrio e Balneário Gaivota dentro da área abrangida. O aviso foi publicado na segunda-feira (14), às 21h, e vale para o sábado até as 23h59.",
  "Na região, também constam na lista de municípios do aviso Torres, Passo de Torres, Praia Grande, Santa Rosa do Sul e São João do Sul. Ao todo, são 2.146 municípios de sete estados: Paraná, Santa Catarina, Rio Grande do Sul, São Paulo, Mato Grosso do Sul, Minas Gerais e Rio de Janeiro.",
  "A previsão do aviso é de chuva entre 20 e 30 milímetros por hora ou de até 50 milímetros ao longo do dia, ventos intensos de 40 a 60 quilômetros por hora e queda de granizo. O risco é considerado baixo para corte de energia elétrica, estragos em plantações, queda de galhos de árvores e alagamentos.",
  "O aviso confirma a tendência já apontada pela Defesa Civil de Santa Catarina: depois de quinta (17) e sexta (18) de tempo mais firme, a instabilidade volta entre a noite de sexta e o sábado (19). Quem tem programação ao ar livre no fim de semana em Sombrio, Balneário Gaivota e nas praias da região deve acompanhar as atualizações da previsão.",
  "Em caso de rajadas de vento, a orientação do INMET é não se abrigar debaixo de árvores nem estacionar veículos perto de torres de transmissão e placas de propaganda, e evitar usar aparelhos eletrônicos ligados à tomada. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
  "Por Maikon Cristian — Portal LivreSom, com informações do INMET. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "INMET",
 "fonte_url": "https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-mg-ms-pr-rj-19-12-2026-56721/",
 "destaque": False, "secao": "grid", "ordem": 141,
 "img_alt": "Céu de tempestade com nuvens escuras e chuva sobre o mar em praia do litoral sul, com coqueiros curvados pelo vento e guarda-sóis fechados na areia",
 "cidades_keys": ["sombrio", "gaivota", "passo-de-torres", "praia-grande", "santa-rosa-do-sul", "sao-joao-do-sul", "torres"],
 "label": "Clima · Sombrio · 15/12, 13:00", "data_cat": "", "data_city": ""}

turvo = {"slug": "epagri-dia-campo-arroz-turvo-maior-produtor-sc-104-mil-toneladas",
 "titulo": "Turvo, maior produtor de arroz de SC, recebe Dia de Campo da Epagri com 104 mil toneladas previstas",
 "subtitulo": "Encontro na propriedade da família Manenti reuniu rizicultores para manejo de doenças, sementes e custos; safra catarinense 2026/27 é estimada em 1,19 milhão de toneladas",
 "cidade": "Turvo", "cidade_key": "turvo",
 "categoria": "Economia", "categoria_key": "economia",
 "data": "2026-12-15", "hora": "13:00",
 "resumo": "Epagri realiza Dia de Campo do arroz em Turvo, maior produtor catarinense, com 104.116 toneladas previstas para o próximo ciclo"[:160],
 "imagem": "epagri-dia-campo-arroz-turvo-lavoura-20261215.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Turvo, o maior produtor de arroz de Santa Catarina, recebeu um Dia de Campo da Epagri voltado aos rizicultores da região. A atividade foi realizada no dia 8 de dezembro, na propriedade da família Manenti, uma das 10 Unidades de Referência Tecnológica (URTs) de arroz que a Epagri mantém pelo estado — propriedades de famílias agricultoras selecionadas para receber inovações tecnológicas e servir de modelo para as famílias da região.",
  "O município tem 104.116 toneladas de arroz previstas para o próximo ciclo agrícola. No estado, a safra 2026/27 é estimada em 1.195.472 toneladas, o que mantém Santa Catarina como o segundo maior produtor nacional do grão, segundo a Epagri.",
  "Durante o encontro, os participantes receberam orientações sobre estratégias de manejo de plantas daninhas, manejo de doenças em anos de El Niño, melhoramento e qualidade de sementes, graus-dia, manejo nutricional, custo de produção e o impacto do projeto SC+Arroz, que organiza a cadeia produtiva do arroz catarinense.",
  "O objetivo do SC+Arroz é integrar toda a cadeia, do produtor ao consumidor. “A Epagri está mais como um link, onde, dentro dessa dinâmica, alinha toda a engrenagem, desde o produtor até o consumidor, pensando em pesquisa, extensão, produtor, empresas do agro — seja de insumos, seja de máquinas e equipamentos —, cooperativas e instituições parceiras acadêmicas e financeiras”, explica Ricieiri Vedi, extensionista rural e coordenador do Programa Grãos na Epagri.",
  "O projeto é baseado em dois eixos: o técnico, ambiental e social, com diagnóstico estratégico da propriedade, planejamento, gestão e qualidade de vida da família; e o estratégico, voltado a qualificar e padronizar informações, apoiar a integração dos elos da cadeia, qualificar a sucessão familiar e valorizar o arroz catarinense em mercados estratégicos. A intenção final, segundo o coordenador, é entregar ao consumidor um arroz de qualidade, produzido de forma sustentável.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Epagri. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Página Rural / Epagri",
 "fonte_url": "https://www.paginarural.com.br/noticia/342361/epagri-leva-tecnologia-e-gestao-aos-rizicultores-durante-dia-de-ceo-em-turvo",
 "destaque": False, "secao": "grid", "ordem": 140,
 "img_alt": "Agricultores e técnicos reunidos à beira de lavoura de arroz irrigado com lâmina d'água refletindo o céu e morros verdes ao fundo",
 "cidades_keys": ["turvo"],
 "label": "Economia · Turvo · 15/12, 13:00", "data_cat": "", "data_city": ""}

novos = [inmet, turvo]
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

# Clima: Solemn Pillar; demais: Stalwart Gong
vozes = {inmet["slug"]: "avocado_v2:vdc_5723", turvo["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424"}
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
print("OK edicao 13h")
