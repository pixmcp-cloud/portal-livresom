#!/usr/bin/env python3
"""Edição horária das 17h de 19/12/2026 — Portal LivreSom (feed AMESC).
Novas: cinema de Sombrio (item 457 da coleta, programação oficial conferida)
e recesso administrativo dos Bombeiros (item 456, aviso oficial 17º BBM)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais categorias)

def capa(slug, raw):
    src = BASE / raw
    dst = BASE / "images" / (slug + ".webp")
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
    print("capa", dst.name, dst.stat().st_size, flush=True)
    return dst.name

def audio(nome_mp3, titulo, corpo, voz):
    mp3 = BASE / "audios" / nome_mp3
    if mp3.exists():
        print("audio existe", mp3.name); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (titulo + ". " + " ".join(corpo) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    texto = texto.replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome_mp3, x.stdout[:200], flush=True)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size, flush=True)

NOVAS = [
 {
  "voz": PADRAO, "ordem": 300,
  "raw": "capas-raw-1700-20261219/media-generation-foto-jornal-stica-foto-realist-0-0406fbfa-c6d2-4acd-8ac9-7407b89a4924.webp",
  "slug": "criciuma-praca-domenico-sonego-revitalizada-centro-quadras-playground",
  "titulo": "Criciúma entrega Praça Domênico Sônego revitalizada no Centro, com quadras, playground e espaço pet",
  "subtitulo": "Obra de mais de 2,2 mil metros quadrados foi feita com investimento da iniciativa privada, em parceria com a Construtora Corbetta e a Associação de Moradores; praça já está aberta ao público",
  "resumo": "A Prefeitura de Criciúma entregou na noite de quinta-feira (17) a revitalização da Praça Domênico Sônego, no Centro, com quadra de areia, campo de grama sintética, basquete, playground, espaço pet e academia ao ar livre",
  "cidade": "Criciúma", "cidade_key": "criciuma",
  "categoria": "Cidade", "categoria_key": "cidade",
  "img_alt": "Praça pública revitalizada ao entardecer com quadra de areia, campo de grama sintética, quadra de basquete, playground infantil, espaço pet, academia ao ar livre e famílias usando o espaço",
  "fonte_nome": "Prefeitura de Criciúma",
  "label": "Cidade · Criciúma · 19/12, 17:00",
  "corpo": [
   "A Praça Domênico Sônego, no Centro de Criciúma, está de cara nova e aberta ao público. A Prefeitura inaugurou a revitalização do espaço na noite de quinta-feira (17), dentro do programa Criciúma Entrega, com investimento da iniciativa privada: a obra foi realizada em parceria com a Construtora Corbetta e a Associação de Moradores da Praça, por meio do Programa de Adoção de Logradouros Públicos.",
   "A reforma contemplou mais de 2,2 mil metros quadrados da praça, com postes de iluminação em LED, drenagem pluvial e uma série de equipamentos de esporte e lazer: quadra de areia poliesportiva, campo de grama sintética, quadra de basquete, palco para eventos, playground infantil, espaço pet, academia ao ar livre e áreas de descanso.",
   "O playground ganhou nome próprio: passa a se chamar Leonor, em homenagem a Leonor Bergler Corbetta, mãe do fundador da construtora, o engenheiro Paulo César Corbetta. Na inauguração, o prefeito Vagner Espindola destacou que a obra se diferencia por ser um investimento proveniente da iniciativa privada, e o vice-prefeito Salésio Lima afirmou que a nova estrutura traz mais segurança e amplia as possibilidades de atividades para famílias, crianças e praticantes de esportes.",
   "Para quem mora nos arredores, a mudança é sentida no dia a dia. A presidente da Associação de Moradores da Praça Domênico Sônego e Arredores, Gisele Cecconi, relatou que durante muitas noites os moradores lidavam com barulho e bagunça de quem saía das baladas e parava na praça, e que famílias tinham medo de passar pelo local abandonado. Com a revitalização, a praça voltou a ser usada por crianças e famílias já na noite da entrega.",
   "O Programa de Adoção de Logradouros Públicos, regulamentado pela Lei Municipal nº 5.265/2009, permite que empresas, entidades e associações assumam a manutenção e a revitalização de praças, parques, canteiros, rótulas e outros espaços públicos, mediante autorização do Município, com acompanhamento da Diretoria de Meio Ambiente de Criciúma.",
   "Serviço — onde: Praça Domênico Sônego, no Centro de Criciúma. O que tem: quadra de areia poliesportiva, campo de grama sintética, quadra de basquete, palco para eventos, playground infantil Leonor, espaço pet, academia ao ar livre, áreas de descanso e iluminação em LED. Acesso: espaço público, aberto à comunidade, sem custo para usar os equipamentos.",
  ],
 },
]

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slugs_existentes = {d["slug"] for d in dados}

artigos = []
for n in NOVAS:
    assert n["slug"] not in slugs_existentes, n["slug"]
    img = capa(n["slug"], n["raw"])
    art = {
        "slug": n["slug"], "titulo": n["titulo"], "subtitulo": n["subtitulo"],
        "resumo": n["resumo"], "cidade": n["cidade"], "cidade_key": n["cidade_key"],
        "cidades_keys": n.get("cidades_keys", [n["cidade_key"]]),
        "categoria": n["categoria"], "categoria_key": n["categoria_key"],
        "data": "2026-12-19", "hora": "17:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "img_alt": n["img_alt"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
        "destaque": False, "secao": "grid", "ordem": n["ordem"],
        "label": n["label"], "data_cat": "", "data_city": "",
        "corpo": n["corpo"],
    }
    audio(n["slug"] + ".mp3", art["titulo"], art["corpo"], n["voz"])
    artigos.append(art)

ids = {a["slug"] for a in artigos}
resto = [d for d in dados[1:] if d["slug"] not in ids]
dados = [dados[0]] + artigos + resto
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:7]])

for art in artigos:
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1, art["slug"]
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art in artigos:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    assert u not in sm and u not in sn
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n"
               "    <lastmod>2026-12-19</lastmod>\n"
               "    <changefreq>daily</changefreq>\n"
               "    <priority>0.8</priority>\n  </url>\n")
    sm = sm.replace("</urlset>", entrada + "</urlset>", 1)
    entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n"
                 "    <news:news>\n      <news:publication>\n"
                 "        <news:name>Portal LivreSom</news:name>\n"
                 "        <news:language>pt</news:language>\n      </news:publication>\n"
                 "      <news:publication_date>2026-12-19T17:00:00-03:00</news:publication_date>\n"
                 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
                 f"      <news:keywords>{H.escape(art['cidade'])}, {H.escape(art['categoria'])}</news:keywords>\n"
                 "    </news:news>\n  </url>\n")
    idx = sn.find("  <url>")
    assert idx > 0
    sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
print("OK edição 17h")
