#!/usr/bin/env python3
"""Edição horária das 10h de 18/12/2026 — Portal LivreSom (feed AMESC).
Matéria nova: Programa Sinal Bom (item 363 da coleta, confirmado no Governo de SC)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SLUG = "sinal-bom-sc-edital-578-milhoes-688-antenas-4g-interior-rodovias"
IMG = SLUG + ".webp"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Serviço/demais)

src = next((BASE / "capas-raw-1000-20261218").glob("*.webp"))
dst = BASE / "images" / IMG
im = Image.open(src).convert("RGB")
w, h = im.size; alvo = 1200 / 800
if w / h > alvo:
    nw = int(h * alvo); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
else:
    nh = int(w / alvo); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
im = im.resize((1200, 800), Image.LANCZOS)
for q in (82, 76, 70, 64, 58, 52, 46):
    im.save(dst, "WEBP", quality=q, method=6)
    if dst.stat().st_size <= 120_000:
        break
print("capa", dst.name, dst.stat().st_size)

AMESC = ['sombrio','gaivota','ararangua','arroio-do-silva','criciuma','ermo',
 'jacinto-machado','maracaja','meleiro','morro-grande','passo-de-torres',
 'praia-grande','santa-rosa-do-sul','sao-joao-do-sul','timbe-do-sul','torres','turvo']
artigo = {
 "slug": SLUG,
 "titulo": "Sinal Bom: SC abre edital de R$ 578 milhões para 688 antenas 4G no interior e nas rodovias",
 "subtitulo": "Programa mira as “zonas de sombra” sem cobertura — trechos de rodovia, comunidades rurais e localidades do interior; operadoras apresentam propostas até 29 de janeiro de 2027",
 "resumo": "O Governo de Santa Catarina abriu a licitação do Programa Sinal Bom: R$ 578 milhões para implantar e operar 688 estações de telefonia móvel 4G ou superior, com foco inicial em rodovias, comunidades rurais e interior sem cobertura",
 "cidade": "Santa Catarina", "cidade_key": "regiao", "cidades_keys": AMESC,
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-18", "hora": "10:00",
 "imagem": IMG, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Torre metálica de telefonia móvel com antenas setoriais em área rural, cercada por plantação, pasto e rodovia ao fundo",
 "fonte_nome": "Governo de Santa Catarina e Secretaria de Estado da Ciência, Tecnologia e Inovação (SCTI)",
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 256,
 "label": "Serviço · Santa Catarina · 18/12, 10:00", "data_cat": "", "data_city": "",
 "corpo": [
  "⏳ Validade deste serviço: propostas das operadoras de 14 de dezembro de 2026 a 29 de janeiro de 2027 (edital SEA nº 857/2026, do Governo de Santa Catarina). Depois disso, confira o resultado da licitação e o cronograma de instalação das antenas.",
  "Quem mora, produz ou circula pelo interior catarinense conhece bem as “zonas de sombra”: trechos de rodovia, comunidades rurais e localidades agrícolas onde o celular simplesmente não pega. É esse gargalo que o Governo de Santa Catarina quer atacar com o Programa Sinal Bom, cuja licitação foi aberta nesta sexta-feira (18).",
  "Publicada por meio do edital SEA nº 857/2026, executado pela Secretaria de Estado da Ciência, Tecnologia e Inovação (SCTI), a chamada prevê investimento de R$ 578 milhões para a implantação e a operação de 688 Estações Rádio Base (ERBs) — as torres com antenas de telefonia móvel — com tecnologia 4G ou superior. O foco inicial está em trechos de rodovias, comunidades rurais e localidades do interior onde hoje não há cobertura.",
  "O modelo é de fomento: o Estado entra com o aporte financeiro e cobra, em contrapartida, a instalação e a operação das antenas pelas operadoras. O edital separa Santa Catarina em lotes que combinam áreas de maior e menor atratividade econômica, para garantir cobertura homogênea entre as regiões. A localização das antenas faz parte do escopo: a SCTI e a Secretaria de Estado do Planejamento (SEPLAN) fizeram um estudo preliminar e consolidaram a demanda dos pontos onde as torres devem ser posicionadas.",
  "“Conectividade deixou de ser comodidade para se tornar infraestrutura básica de desenvolvimento e segurança pública. A falta de sinal no interior e nas estradas limita a produtividade no campo e dificulta o atendimento rápido em momentos críticos”, afirmou o secretário de Estado da Ciência, Tecnologia e Inovação, Fábio Wagner Pinto. Com sinal estável, equipes da Defesa Civil, Polícia Militar, Polícia Civil, Corpo de Bombeiros Militar e SAMU ganham melhores condições de comunicação, geolocalização e resposta rápida, segundo o secretário.",
  "O prazo para as operadoras apresentarem as propostas vai de 14 de dezembro de 2026 a 29 de janeiro de 2027. A licitação integra a política estadual de conectividade instituída pela Lei nº 19.936/2026 e regulamentada pelo Decreto nº 1.692/2026, que soma até R$ 830 milhões ao incluir também a previsão de até R$ 250 milhões para expansão de rede de fibra óptica em pequenos municípios, zonas rurais e regiões de menor densidade populacional, com execução do programa prevista até 2030.",
  "Para o sul do estado, onde comunidades do interior da AMESC e trechos de rodovia ainda convivem com sinal fraco ou inexistente, o edital é o primeiro passo: depois das propostas, vêm a escolha das operadoras e o cronograma de instalação. O Portal LivreSom acompanhará a lista de pontos contemplados na região assim que ela for divulgada."],
}

mp3 = BASE / "audios" / f"{SLUG}.mp3"
if not mp3.exists():
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (artigo["titulo"] + ". " + " ".join(artigo["corpo"][1:]) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", mp3.name, mp3.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert all(d["slug"] != SLUG for d in dados), "slug já existe"
dados.insert(1, artigo)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

pagina = gp.render_artigo(artigo, dados)
assert pagina.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
assert SLUG not in sm
entrada = ("  <url>\n"
           f"    <loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n"
           "    <lastmod>2026-12-18</lastmod>\n"
           "    <changefreq>daily</changefreq>\n"
           "    <priority>0.8</priority>\n  </url>\n")
(BASE / "sitemap.xml").write_text(sm.replace("</urlset>", entrada + "</urlset>", 1), encoding="utf-8")

sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
assert SLUG not in sn
entrada_n = ("  <url>\n"
             f"    <loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n"
             "    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n"
             "        <news:language>pt</news:language>\n      </news:publication>\n"
             "      <news:publication_date>2026-12-18T10:00:00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(artigo['titulo'])}</news:title>\n"
             "      <news:keywords>Santa Catarina, Serviço</news:keywords>\n"
             "    </news:news>\n  </url>\n")
marca = '  <url>\n    <loc>https://portal.livresom.com/noticias/balneario-gaivota-boletim-dengue-59-notificacoes-2026-um-caso-autoctone.html</loc>'
assert marca in sn
(BASE / "sitemap-news.xml").write_text(sn.replace(marca, entrada_n + marca, 1), encoding="utf-8")
print("sitemaps ok")
