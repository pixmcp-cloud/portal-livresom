#!/usr/bin/env python3
"""Matéria do Jorge Pimentel (feed, Esporte, Balneário Gaivota): final da bocha do Bar do Nelson, 18/12/2026."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageFilter

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_13210_pt_br"  # Bantering Waterfall, voz do Esporte
SLUG = "balneario-gaivota-bocha-bar-nelson-elevadores-castelo-campea-20-mil"
HORA = "22:05"
ML = Path.home() / "workspace/user/media_library/image"
FOTOS = [
 ("86/86e49d4d4f8b4a0206b0958d1d79b83f4af55ab2c15dff69ae41eab30cf70e44.jpg",
  "Jogador da Elevadores Castelo com o troféu de campeão ao lado de autoridades na premiação do Campeonato de Bocha do Bar do Nelson"),
 ("6a/6ab84638a5d5da183b023a9bd242d4c04a2359ab7768c59c03dbfe77066f6710.jpg",
  "Entrega de troféus na premiação da final da bocha no Bar do Nelson, no Rio Novo"),
 ("19/19ce2a9a514e0de83bdd037b25dc6d2968e55670d241709a5cf8dce9974d72a4.jpg",
  "Equipe da Vidraçaria Santa Luzia, vice-campeã, com o troféu ao lado de autoridades e organizadores"),
 ("95/951b5dad5c8e52ef4c5e69dce2146c7b18d2950219d6c0d06d40387993a8f0ed.jpg",
  "Jogadores do Batata's Bocha, de Forquilhinha, com troféu e premiação"),
 ("0e/0e9858d1dd294f11443bcb3f118cc14857843d989add57eaa163e6e937c6ae0a.jpg",
  "Dupla da Vidraçaria Santa Luzia na cancha, com as bochas alinhadas"),
 ("1c/1c5c0c76b304d1a307acc018a0ba0d803123c62677bb37d3137896932094b8f3.jpg",
  "Jogadores na cancha do Bar do Nelson durante a noite da final, com as bochas alinhadas"),
 ("5d/5dc1d6ab954cfa46e69eebb8cb3863d165b0d2b65aac5c309094c783b72d96ef.jpg",
  "Dupla campeã da Elevadores Castelo na cancha do Bar do Nelson, com as bochas alinhadas"),
 ("e9/e92d07da1222e06f7e1b691f8b5424d949b118c017c69a591353eab56c8a361e.jpg",
  "Equipe do Batata's Bar Bocha, de Forquilhinha, na cancha do Bar do Nelson"),
]

def salvar_webp(img, dst, teto=120_000):
    for q in (84, 78, 72, 66, 60, 54, 48):
        img.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= teto:
            break
    print(dst.name, img.size, dst.stat().st_size)

def enquadrar(src, w, h):
    bg = src.resize((w, h)).filter(ImageFilter.GaussianBlur(30))
    arte = src.copy(); arte.thumbnail((w, h), Image.LANCZOS)
    bg.paste(arte, ((w - arte.width) // 2, (h - arte.height) // 2))
    return bg

def imagens():
    nomes = []
    for i, (rel, alt) in enumerate(FOTOS):
        src = Image.open(ML / rel).convert("RGB")
        nome = f"{SLUG}-20261220-{i+1}.webp"
        salvar_webp(enquadrar(src, 1200, 800), BASE / "images" / nome)
        nomes.append(nome)
    og = f"{SLUG}-og-20261220.jpg"
    src = Image.open(ML / FOTOS[0][0]).convert("RGB")
    arte = enquadrar(src, 1200, 630)
    for q in (86, 80, 74, 68, 62):
        arte.save(BASE / "images" / og, "JPEG", quality=q)
        if (BASE / "images" / og).stat().st_size <= 200_000:
            break
    print("og", og, (BASE / "images" / og).stat().st_size)
    return nomes, og

CORPO = [
 "A equipe Elevadores Castelo, de Criciúma, é a campeã do Campeonato de Bocha do Bar do Nelson, em Balneário Gaivota. A grande final foi disputada na noite de sexta-feira (18), na comunidade do Rio Novo, com casa cheia e grande presença de público.",
 "Na decisão, a dupla campeã, formada por Nego e Carlinho, enfrentou a forte equipe da Vidraçaria Santa Luzia, de Içara, em um duelo marcado pelo alto nível técnico e pela emoção do início ao fim. Com a vitória, a Elevadores Castelo garantiu o troféu e a premiação de R$ 20 mil, enquanto a vice-campeã levou R$ 10 mil.",
 "Fechando o pódio, as equipes de Forquilhinha mostraram força na bocha regional: o Batata B conquistou o terceiro lugar, com prêmio de R$ 6 mil, e o Batata A ficou com a quarta colocação, com R$ 4 mil.",
 "Cinco meses de competição",
 "Iniciado em 18 de julho de 2026, o torneio de duplas completou cinco meses de disputas, entre julho e dezembro, movimentando atletas, torcedores e famílias no Bar do Nelson em uma mobilização que já se consolidou no calendário esportivo do município e do Sul catarinense.",
 "A cerimônia de entrega da premiação foi prestigiada por lideranças e autoridades municipais, reforçando a importância da bocha como modalidade tradicional e de integração social. Estiveram presentes o prefeito em exercício, Jônatã Coelho; o prefeito licenciado, Kekinha; e os vereadores José Ênio e Dinei da Farmácia, entre outras autoridades.",
 "Segundo o proprietário do bar, Nelson D'Ávila, 48 equipes participaram do campeonato de 2026. Para o próximo ano, já há equipe inscrita e a previsão de início é para o mês de junho.",
 "Por Jorge Pimentel — Portal LivreSom, com informações da organização do campeonato, do Bar do Nelson e da transmissão da Sidera TV. Fotos: Sandrini fotografia. Narração: repórter do Portal LivreSom.",
]

CARDS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
 '<h2 class="pl-servico-titulo">🏆 Pódio e premiação da final</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🥇 1º · R$ 20.000</b><span>Elevadores Castelo — Criciúma (dupla Nego e Carlinho)</span></div>'
 '<div class="pl-servico-card"><b>🥈 2º · R$ 10.000</b><span>Vidraçaria Santa Luzia — Içara</span></div>'
 '<div class="pl-servico-card"><b>🥉 3º · R$ 6.000</b><span>Batata B — Forquilhinha</span></div>'
 '<div class="pl-servico-card"><b>4º · R$ 4.000</b><span>Batata A — Forquilhinha</span></div>'
 '</div>')

def galeria(nomes):
    figs = []
    for nome, (_, alt) in zip(nomes[1:], FOTOS[1:]):
        figs.append(f'<figure class="artigo-foto"><img src="../images/{nome}" alt="{H.escape(alt)}" loading="lazy">'
                    f'<figcaption>{H.escape(alt)}. Foto: Sandrini fotografia</figcaption></figure>')
    return '<h2 class="pl-servico-titulo">📸 Fotos da final e da premiação</h2>' + "".join(figs)

def audio(titulo, corpo):
    mp3 = BASE / "audios" / (SLUG + ".mp3")
    if mp3.exists():
        print("audio existe"); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = titulo + ". " + " ".join(corpo)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ in x.stdout, "voz diferente da oficial do Esporte"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}, "já existe"
assert not any("bocha" in (d.get("titulo", "") + d["slug"]).lower() for d in dados), "duplicidade bocha"
nomes, og = imagens()
art = {
 "slug": SLUG,
 "titulo": "Elevadores Castelo, de Criciúma, vence a final da bocha do Bar do Nelson em Balneário Gaivota e leva R$ 20 mil",
 "subtitulo": "Dupla Nego e Carlinho bateu a Vidraçaria Santa Luzia, de Içara, na decisão de sexta-feira (18) no Rio Novo; Batata B e Batata A, de Forquilhinha, fecharam o pódio",
 "resumo": "A Elevadores Castelo, de Criciúma, venceu a Vidraçaria Santa Luzia, de Içara, na final do Campeonato de Bocha do Bar do Nelson, no Rio Novo, em Balneário Gaivota, e levou R$ 20 mil",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "data": "2026-12-20", "hora": HORA,
 "imagem": nomes[0], "img_w": 1200, "img_h": 800,
 "imagem_credito": "Campeão da Elevadores Castelo com o troféu na premiação da bocha do Bar do Nelson. Foto: Sandrini fotografia",
 "imagem_tipo": "foto",
 "img_alt": FOTOS[0][1],
 "fonte_nome": "Organização do campeonato e Bar do Nelson",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": f"Esporte · Balneário Gaivota · 20/12, {HORA}", "data_cat": "", "data_city": "",
 "autor": "Jorge Pimentel",
 "autor_url": "/pimentel.html",
 "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
 "audio": SLUG + ".mp3",
 "corpo": CORPO,
}
audio(art["titulo"], CORPO)
dados = [dados[0], art] + dados[1:]
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]], "ordem", art["ordem"])
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
assert "Jorge Pimentel" in pagina and "autor-miniatura" in pagina
assert "Luiz" not in pagina and "Luis" not in pagina
# cards do pódio logo após o 2º parágrafo; galeria antes do parágrafo de assinatura
marcador = "Fechando o pódio"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", CARDS + f"<p>{marcador}", 1)
assinatura = "<p>Por Jorge Pimentel"
assert assinatura in pagina
pagina = pagina.replace(assinatura, galeria(nomes) + assinatura, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{nomes[0]}",
                        f"https://portal.livresom.com/images/{og}")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina), "cards", pagina.count("pl-servico-card"), "figs", pagina.count("artigo-foto"))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
assert u not in sm and u not in sn
sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-20</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
             "      </news:publication>\n      <news:publication_date>2026-12-20T" + HORA + ":00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
             "      <news:keywords>Balneário Gaivota, Esporte</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
