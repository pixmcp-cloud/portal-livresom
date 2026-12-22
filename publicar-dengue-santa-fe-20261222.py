#!/usr/bin/env python3
"""Matéria Saúde Gaivota 22/12/2026 15:55 — última Força-Tarefa dengue
Santa Fé II, material do Jorge Pimentel via Maikon. Cronograma oficial
Prefeitura: Santa Fé II (ESF Erotides Fernandes Batista) 21–23/12."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
SAUDE = "avocado_v2:qvd_03311"  # Peculiar Root
SLUG = "balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas"
ML = Path.home() / "workspace/user/media_library/image"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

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

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=120000):
    if destino.exists(): return
    for q in (74, 68, 62, 56, 50, 44, 38):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

# capa: equipe posando (94), recorte central 16:9 sem esticar
src = ImageOps.exif_transpose(Image.open(ML / "94/94c422b4a2d13750a03115bfe44501094b9defd2bc1f3f58cd1892f62db88274.jpg")).convert("RGB")
w, h = src.size; alvo = int(w * 9 / 16); topo = max(0, (h - alvo) // 3)
capa_im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675))
salvar_webp(capa_im, BASE / "images" / f"{SLUG}-20261222.webp")
og = BASE / "images" / f"{SLUG}-20261222-og.jpg"
if not og.exists():
    capa_im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
print("og", og.stat().st_size)

GALERIA = [
 ("82/8237a934cec7458ccb3949475ab8a034f5b57eb1ed5827bcb809b3d040cb8c00.jpg",
  "Larvas do mosquito encontradas em água parada durante a vistoria no Santa Fé II"),
 ("cc/cc742922204b35ae94dad955ee141fb633a4479c66d9373b9b48b13ef86dd358.jpg",
  "Agente de combate a endemias recolhe pneu abandonado em quintal do Santa Fé II"),
 ("c5/c5c9f3a20c216f1bb0af9945b60fd9f283088955db6f3f603b89f378f824ab1a.jpg",
  "Piscina inflável com água verde acumulada, possível criadouro do Aedes aegypti"),
 ("b3/b3eecd88410c522fdd1f476c256bd9abf023293d2d7475c256554fc55587982f.jpg",
  "Banheira descartada com brinquedos e água acumulada em quintal vistoriado"),
 ("fb/fb0a694058a685ba51fc778743caa275c8d989c670906f7ed814a0c4f977b346.jpg",
  "Agente da Vigilância em Saúde Epidemiológica durante a Força-Tarefa no Santa Fé II"),
 ("28/2844c308a2f06b16f82ebe9feec42156de62b0c1adf1961eefb744713a28ee77.jpg",
  "Piscina com água verde em quintal, um dos pontos de atenção das equipes"),
 ("a7/a77d8813d309d8b8cd9a4990c4c73e1dc64e9d24b72e5acd934dae271aa174ea.jpg",
  "Pneu abandonado com água acumulada entre sucatas"),
 ("ec/ecd965a2d87c8b28890d66be34d757125dc59a485dd86fddcfe062f7dfa87147.jpg",
  "Caixa de concreto com água parada e vegetação em quintal"),
 ("01/01858d626376c3942507c5ec81ee3398b1a9091a1cb64c31d5d4c531476344d1.jpg",
  "Lona preta e balde com água acumulada encontrados na vistoria"),
 ("8e/8ede50310dcf3962bb139d53dd2251a8796323dd07ce5b80758fbae544d8c7fc.jpg",
  "Equipe da Vigilância em Saúde e do ESF Erotides Fernandes Batista no Santa Fé II"),
]
figs = []
for i, (rel, legenda) in enumerate(GALERIA, start=2):
    im = ImageOps.exif_transpose(Image.open(ML / rel)).convert("RGB")
    im.thumbnail((1000, 1000))
    nome = f"{SLUG}-20261222-{i}.webp"
    salvar_webp(im, BASE / "images" / nome)
    figs.append(f'<figure class="artigo-foto"><img src="../images/{nome}" alt="{H.escape(legenda)}" loading="lazy">'
                f'<figcaption>{H.escape(legenda)}. Foto: Vigilância em Saúde de Balneário Gaivota/divulgação</figcaption></figure>')
galeria_html = '<h2 class="pl-servico-titulo">📸 O que as equipes encontraram no Santa Fé II</h2>' + "".join(figs)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}, "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "A Vigilância em Saúde de Balneário Gaivota, por meio do Setor de Endemias, encerrou o calendário de 2026 com a última Força-Tarefa contra a dengue e a chikungunya no bairro Santa Fé II. A mobilização reuniu Agentes de Combate a Endemias e Agentes Comunitários de Saúde do ESF Erotides Fernandes Batista, seguindo o cronograma de ações do município, que previa o bairro entre os dias 21 e 23 de dezembro.",
 "Durante as vistorias nos imóveis, as equipes identificaram diversos possíveis criadouros do mosquito Aedes aegypti e eliminaram focos ativos que já apresentavam larvas — piscinas com água verde, pneus, baldes, lonas e recipientes descartados nos quintais. O recado das equipes é direto: o trabalho do poder público não basta sozinho, e a população precisa fazer a sua parte dentro de casa e nos pátios.",
 "A orientação central para este período de calor é a rotina dos 10 minutos diários contra o mosquito. Em poucos minutos por dia, cada morador interrompe o ciclo do Aedes antes que ele se espalhe: eliminar a água de vasos e pratos de plantas, desobstruir ralos e calhas, guardar ou descartar recipientes e sucatas e manter bebedouros e caixas d'água lavados e bem vedados.",
 "Durante a ação, as equipes também reforçaram a importância da vacina contra a dengue para crianças e adolescentes de 10 a 14 anos, ampliando a proteção coletiva junto às medidas ambientais de eliminação de criadouros.",
 "Serviço — onde: bairro Santa Fé II, em Balneário Gaivota, com a equipe do ESF Erotides Fernandes Batista. O que fazer em casa: 10 minutos diários de vistoria no quintal, eliminando água parada de vasos, ralos, calhas, recipientes e caixas d'água. Quem deve se vacinar: crianças e adolescentes de 10 a 14 anos contra a dengue, conforme orientação das equipes de saúde do município.",
 "Por Jorge Pimentel — Portal LivreSom, com informações da Vigilância em Saúde de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art = {
 "slug": SLUG,
 "titulo": "Balneário Gaivota: última Força-Tarefa contra a dengue de 2026 acha focos com larvas no Santa Fé II",
 "subtitulo": "Equipes da Vigilância em Saúde e do ESF Erotides Fernandes Batista eliminaram criadouros do Aedes aegypti e reforçam os 10 minutos diários contra o mosquito e a vacina para 10 a 14 anos",
 "resumo": "Última Força-Tarefa de 2026 contra dengue e chikungunya no Santa Fé II, em Balneário Gaivota, eliminou focos com larvas; orientação é 10 minutos diários e vacina para 10 a 14 anos",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-22", "hora": "15:55",
 "imagem": SLUG + "-20261222.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Equipe da Vigilância em Saúde e do ESF Erotides Fernandes Batista durante a Força-Tarefa no Santa Fé II. Foto: Vigilância em Saúde de Balneário Gaivota/divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Equipe de agentes de saúde de coletes verdes e azuis posando em rua do bairro Santa Fé II, em Balneário Gaivota, durante a Força-Tarefa contra a dengue",
 "fonte_nome": "Vigilância em Saúde de Balneário Gaivota (22/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Saúde · Balneário Gaivota · 22/12, 15:55", "data_cat": "", "data_city": "",
 "autor": "Jorge Pimentel", "autor_url": "/pimentel.html",
 "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
 "audio": SLUG + ".mp3", "corpo": corpo,
}
audio(art["audio"], SAUDE, art["titulo"] + ". " + " ".join(corpo))
dados.insert(2 if dados[1].get("hora", "") > "15:55" else 1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🦟 Força-Tarefa no Santa Fé II — o essencial", [
 ("📍 Onde foi", "Bairro Santa Fé II, em Balneário Gaivota, última ação de 2026"),
 ("👥 Quem atuou", "Agentes de Combate a Endemias e ACS do ESF Erotides Fernandes Batista"),
 ("🔎 O que foi achado", "Possíveis criadouros e focos ativos com larvas do mosquito, eliminados na vistoria"),
 ("💉 Vacina", "Contra a dengue para crianças e adolescentes de 10 a 14 anos"),
])
pagina = pagina.replace("<p>A Vigilância em Saúde de Balneário Gaivota", t_cards + "<p>A Vigilância em Saúde de Balneário Gaivota", 1)
d_cards = cards("⏱️ 10 minutos diários contra o mosquito", [
 ("🪴 Vasos e pratos", "Eliminar água acumulada, limpar as bordas ou preencher com areia"),
 ("🚿 Ralos e calhas", "Desobstruir folhas e conferir o escoamento da água"),
 ("🛢️ Recipientes e sucatas", "Guardar garrafas, lonas e embalagens sob cobertura ou descartar"),
 ("🐶 Bebedouros e caixas d'água", "Lavar com escova e manter os reservatórios bem vedados"),
])
pagina = pagina.replace("<p>Durante a ação, as equipes também reforçaram",
                        d_cards + "<p>Durante a ação, as equipes também reforçaram", 1)
pagina = pagina.replace("<p>Por Jorge Pimentel", galeria_html + "<p>Por Jorge Pimentel", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261222.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261222-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-22T15:55:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Balneário Gaivota, Saúde</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    (BASE / "sitemap-news.xml").write_text(sn[:idx] + entrada + sn[idx:], encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
