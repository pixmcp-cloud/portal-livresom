#!/usr/bin/env python3
"""Edição 12h quinta 24/12/2026 — coleta das 11:21, itens 752-756:
nova matéria do loteamento Morro dos Conventos Zona Nobre deferido no
Arroio do Silva (753, fonte primária Prefeitura + contexto IMA/SC);
atualização na mesma URL do 1º Moto Verão com os shows anunciados (755).
Item 754 (Pavilhão Farroupilha) já publicado às 11:53 com material do
Maikon; itens 752 (banana boat Gaivota) e 756 (patinetes Torres) seguem
em apuração, sem preço/regras confirmados — não publicados como serviço."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"      # Stalwart Gong (demais)
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=VOZ, siglas=()):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    tts = texto.replace("Maikon", "Máikon")
    for nome_ent, sigla in siglas:
        tts = tts.replace(sigla, nome_ent + ", " + " ".join(sigla), 1)
        tts = tts.replace(sigla, " ".join(sigla))
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=tts, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.",
                  "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def salvar_webp(im, destino, teto=120000):
    if destino.exists():
        print("capa existe", destino.name); return
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_foto(src_rel, slug):
    src = ImageOps.exif_transpose(Image.open(BASE / src_rel)).convert("RGB").resize((1200, 675))
    salvar_webp(src, BASE / "images" / f"{slug}-20261224.webp")
    og = BASE / "images" / f"{slug}-20261224-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("og", og.name, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
por_slug = {d["slug"]: d for d in dados}
paginas = {}

# ---------- NOVA: LOTEAMENTO MORRO DOS CONVENTOS ZONA NOBRE (item 753) ----------
slug_lot = "balneario-arroio-silva-loteamento-morro-conventos-zona-nobre-praia-meta-deferido"
assert slug_lot not in por_slug
capa_foto("instagram/capas-1200-20261224/media-generation-foto-jornal-stica-realista-em-0-d5a3c872-89dc-490a-b5ac-37d2a139aef3.webp", slug_lot)
corpo_lot = [
 "A Prefeitura de Balneário Arroio do Silva anunciou nesta quinta-feira (24) que o projeto urbanístico do loteamento Morro dos Conventos Zona Nobre, na Praia da Meta, foi deferido. Com o deferimento, o empreendimento pode avançar para a implantação definitiva, segundo a prefeitura.",
 "O anúncio foi feito pelo prefeito Jorge Luiz Freitas, ao lado do secretário de Planejamento Urbano, Felipe Fontanella, e do secretário de Administração e Finanças, Amarante Jairo de Matos. O loteamento será implantado pela empresa Weber, de Braço do Norte, responsável por executar toda a infraestrutura prevista no projeto. Ao final da implantação, os proprietários poderão utilizar e comercializar os lotes da área, informou a prefeitura.",
 "A área fica na Praia da Meta, junto à divisa com Araranguá, ao longo da Avenida Beira-Mar, entre a Rua T11 e um sangradouro que marca a transição entre os municípios. São cerca de 69,8 hectares em macrozona urbana do Plano Diretor, conforme o Instituto do Meio Ambiente de Santa Catarina (IMA), onde o empreendimento tramita no processo URB/28559/CRS, na Coordenadoria Regional de Criciúma.",
 "O projeto trata da regularização de uma ocupação já parcialmente implantada, atendendo a termo de acordo firmado junto ao Tribunal Regional Federal da 4ª Região, com infraestrutura adequada de urbanização. O Relatório de Impacto Ambiental do empreendimento, da Weber Participações, foi apresentado em audiência pública do IMA em fevereiro deste ano, no Centro de Eventos Everton Pinto, no Arroio do Silva.",
 "Serviço — onde: Praia da Meta, Balneário Arroio do Silva, junto à divisa com Araranguá. Quando: deferimento do projeto urbanístico anunciado nesta quinta-feira, 24 de dezembro de 2026; o cronograma de implantação da infraestrutura ainda será divulgado. Quanto: investimento da empresa Weber, valor não divulgado. Como o morador é afetado: ao fim da implantação, os proprietários poderão utilizar e comercializar os lotes; número de lotes, prazos e a infraestrutura exigida serão detalhados pelo Portal LivreSom assim que a prefeitura publicar o ato do deferimento.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva e do IMA. Narração: repórter do Portal LivreSom.",
]
art_lot = {
 "slug": slug_lot,
 "titulo": "Loteamento Morro dos Conventos Zona Nobre, na Praia da Meta, é deferido em Balneário Arroio do Silva",
 "subtitulo": "Prefeitura anunciou nesta quinta (24) o deferimento do projeto urbanístico na Praia da Meta, junto à divisa com Araranguá; empresa Weber, de Braço do Norte, executará a infraestrutura e, ao final, os proprietários poderão utilizar e comercializar os lotes",
 "resumo": "Prefeitura do Arroio do Silva anuncia deferimento do loteamento Morro dos Conventos Zona Nobre, na Praia da Meta; Weber executará a infraestrutura",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "cidades_keys": ["arroio-do-silva"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "data": "2026-12-24", "hora": "12:00",
 "imagem": slug_lot + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Vista aérea de loteamento em implantação à beira-mar, com quadras demarcadas e casas em construção. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Vista aérea de loteamento à beira-mar com ruas de terra, quadras demarcadas, casas baixas em construção, faixa de praia larga e mar azul ao fundo",
 "fonte_nome": "Prefeitura de Balneário Arroio do Silva, anúncio do deferimento em 24/12/2026; IMA/SC, processo URB/28559/CRS",
 "fontes": [{"titulo": "Prefeitura de Balneário Arroio do Silva — deferimento do loteamento Morro dos Conventos Zona Nobre, 24/12/2026",
             "slug_curto": "LOTEAMENTO2026-01"},
            {"titulo": "IMA/SC — audiência pública do RIMA do Loteamento Zona Nobre, Weber Participações, processo URB/28559/CRS",
             "slug_curto": "LOTEAMENTO2026-02"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Cidade · Balneário Arroio do Silva · 24/12, 12:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_lot + ".mp3", "corpo": corpo_lot,
}
audio(art_lot["audio"], art_lot["titulo"] + ". " + " ".join(corpo_lot),
      siglas=[("Instituto do Meio Ambiente de Santa Catarina", "IMA")])
dados.insert(1, art_lot)
por_slug[slug_lot] = art_lot
paginas[slug_lot] = (cards("🏘️ Loteamento Morro dos Conventos Zona Nobre — o que foi anunciado", [
 ("✅ Projeto deferido", "Prefeitura do Arroio do Silva anunciou nesta quinta (24) o deferimento do projeto urbanístico, que avança para a implantação definitiva"),
 ("📍 Praia da Meta", "Área de cerca de 69,8 hectares junto à divisa com Araranguá, ao longo da Avenida Beira-Mar, segundo o IMA"),
 ("🏗️ Infraestrutura da Weber", "Empresa de Braço do Norte executará toda a infraestrutura prevista; ao final, proprietários poderão utilizar e comercializar os lotes"),
 ("🌿 Regularização", "Projeto regulariza ocupação já parcialmente implantada, em acordo junto ao Tribunal Regional Federal da 4ª Região; RIMA apresentado em audiência do IMA em fevereiro"),
 ("🗓️ Próximos passos", "Cronograma, número de lotes e prazos serão detalhados quando a prefeitura publicar o ato do deferimento"),
]), "<p>A Prefeitura de Balneário",
 f"https://portal.livresom.com/images/{slug_lot}-20261224.webp",
 f"https://portal.livresom.com/images/{slug_lot}-20261224-og.jpg")

# ---------- ATUALIZAÇÃO: 1º MOTO VERÃO, SHOWS ANUNCIADOS (item 755) ----------
moto = por_slug["arroio-do-silva-1-moto-verao-30-janeiro-2027-centro"]
bloco_moto = ("Atualização — 24/12/2026 hr12:00: a Prefeitura de Balneário Arroio do Silva divulgou "
 "nesta quinta-feira (24) novos detalhes do 1º Moto Verão, marcado para sábado, 30 de janeiro de "
 "2027, a partir das 10h, no Centro, com entrada gratuita. A programação do encontro de "
 "motociclistas terá shows de Sovaco de Cobra e Barra RaRa, anunciou a prefeitura. O evento faz "
 "parte do calendário oficial do Verão 2026/2027, detalhado abaixo.")
if not any(p.startswith("Atualização — 24/12/2026 hr12:00") for p in moto["corpo"]):
    # corpo[0] é a caixa de validade; atualização entra logo depois dela
    moto["corpo"].insert(1, bloco_moto)
    moto["label"] = "Agenda · Balneário Arroio do Silva · 24/12, 12:00"
    moto["fonte_nome"] = ("Prefeitura de Balneário Arroio do Silva, calendário oficial do Verão "
                          "2026/2027 e shows do 1º Moto Verão anunciados em 24/12/2026")
    if not any(f.get("slug_curto") == "MOTOVERAO2027-01" for f in (moto.get("fontes") or [])):
        moto["fontes"] = (moto.get("fontes") or []) + [
            {"titulo": "Prefeitura de Balneário Arroio do Silva — shows do 1º Moto Verão anunciados em 24/12/2026",
             "slug_curto": "MOTOVERAO2027-01"}]
    moto["audio"] = moto["slug"] + "-v2.mp3"
    audio(moto["audio"], moto["titulo"] + ". " + bloco_moto +
          " Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário "
          "Arroio do Silva. Narração: repórter do Portal LivreSom.")
paginas[moto["slug"]] = (cards("🏍️ 1º Moto Verão do Arroio do Silva — sábado, 30 de janeiro de 2027", [
 ("📍 Centro, a partir das 10h", "Encontro de motociclistas com entrada gratuita, no calendário oficial do Verão 2026/2027"),
 ("🎸 Shows anunciados", "Sovaco de Cobra e Barra RaRa, divulgados pela Prefeitura nesta quinta (24)"),
 ("🏐 Mesmo sábado", "Vôlei de praia sub-15 às 8h na Quadra Central, Música na Praça às 20h e Overdriver Duo às 22h no Palco Principal"),
]), "<p>Balneário Arroio do Silva vai receber", None, None)

print("topo:", [d["slug"] for d in dados[:6]])

# ---------- páginas + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
novas = [art_lot]
for s in [slug_lot, moto["slug"]]:
    art_ = por_slug[s]
    pagina = gp.render_artigo(art_, dados)
    if s in paginas:
        t_cards, ancora, img_url, og_url = paginas[s]
        assert ancora in pagina, s
        pagina = pagina.replace(ancora, t_cards + ancora, 1)
        if img_url and og_url:
            pagina = pagina.replace(img_url, og_url)
    pagina = re.sub(r'("dateModified": ")[^"]+', r"\g<1>2026-12-24T12:00:00-03:00", pagina, count=1)
    travas(pagina, s)
    (BASE / "noticias" / f"{s}.html").write_text(pagina, encoding="utf-8")
    print("pagina", s, len(pagina))
for art in novas:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-24T12:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]

limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])
