#!/usr/bin/env python3
"""Edição das 19h de segunda, 21/12/2026 — coleta 18:21:
602 Torres selo Prata alfabetização (nova), 603 Santa Rosa do Sul formatura 9º anos (nova),
600 crocheteiras Gaivota guirlandas instaladas (atualização mesma URL),
604 Natal Torres São Jorge (atualização mesma URL),
599 Ícaro & Gilmar camarotes esgotados (shows.html).
598 Câmara Gaivota sem resultado localizado — segurado p/ coleta 19:21. 601/605 APURAR."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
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

def capa(slug, src):
    im = Image.open(src).convert("RGB").resize((1200, 675))
    webp = BASE / "images" / f"{slug}-20261221.webp"
    og = BASE / "images" / f"{slug}-20261221-og.jpg"
    if not webp.exists():
        for q in (72, 66, 60, 54, 48, 42, 36):
            im.save(webp, "WEBP", quality=q, method=6)
            if webp.stat().st_size <= 120000: break
    if not og.exists():
        im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("capa", slug, webp.stat().st_size, og.stat().st_size)
    assert webp.stat().st_size <= 122880

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
IMG = Path.home() / "workspace/imagine_media"

ARTS = [
 dict(slug="torres-selo-prata-nacional-compromisso-alfabetizacao-mec",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-bc8e45c6-7b38-43ff-beab-b7a9c5595194.webp",
  titulo="Torres recebe selo Prata nacional de compromisso com a alfabetização do MEC; veja o que o reconhecimento avalia",
  subtitulo="Certificado do programa Compromisso Nacional Criança Alfabetizada, assinado pelo ministro Camilo Santana, foi recebido pelo prefeito Delci Dimer, pelo vice André Pozzi e pela secretária Rosa Maria Lummertz",
  resumo="Torres recebeu o selo Prata nacional de compromisso com a alfabetização, concedido pelo Ministério da Educação à rede municipal de ensino",
  cidade="Torres", cidade_key="torres", categoria="Educação", categoria_key="educacao", voz=PADRAO,
  alt="Professora ajudando crianças em sala de aula de escola municipal, com livro de alfabetização aberto e alunos levantando a mão",
  fonte="Prefeitura de Torres (21/12/2026)",
  cards=cards("🥈 Selo Prata de alfabetização em Torres", [
    ("🥈 Categoria Prata", "Selo Nacional Compromisso com a Alfabetização, do MEC"),
    ("📚 Criança Alfabetizada", "Reconhecimento dentro do programa nacional do Ministério da Educação"),
    ("🏫 Rede municipal", "Destaque para o planejamento pedagógico das escolas de Torres"),
    ("✍️ Assinado pelo ministro", "Certificado assinado por Camilo Santana, ministro da Educação")]),
  marcador="O reconhecimento destaca o planejamento pedagógico",
  corpo=[
   "Torres recebeu o Certificado de Reconhecimento do Selo Nacional Compromisso com a Alfabetização, na categoria Prata, concedido pelo Ministério da Educação (MEC) dentro do programa Compromisso Nacional Criança Alfabetizada. A Prefeitura divulgou o reconhecimento nesta segunda-feira (21).",
   "O certificado, assinado pelo ministro da Educação, Camilo Santana, foi recebido pelo prefeito Delci Dimer, pelo vice-prefeito André Pozzi e pela secretária municipal de Educação, Rosa Maria Lummertz.",
   "O reconhecimento destaca o planejamento pedagógico, o fortalecimento da aprendizagem e a dedicação das escolas da rede municipal de ensino de Torres no trabalho de alfabetização das crianças.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]),
 dict(slug="santa-rosa-do-sul-escolas-municipais-formatura-9-anos",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-a62184a9-6dec-47f3-86af-578c85101dfc.webp",
  titulo="Escolas municipais de Santa Rosa do Sul realizam formatura dos 9º anos; veja como foi a cerimônia",
  subtitulo="Solenidade na sexta-feira (18) celebrou o encerramento de uma etapa da trajetória escolar dos estudantes, com homenagens e a presença de familiares, professores e equipes escolares",
  resumo="As escolas municipais de Santa Rosa do Sul realizaram na sexta-feira (18) a formatura dos alunos dos 9º anos",
  cidade="Santa Rosa do Sul", cidade_key="santa-rosa-do-sul", categoria="Educação", categoria_key="educacao", voz=PADRAO,
  alt="Alunos de beca e capelo segurando diplomas no palco de um auditório, com familiares aplaudindo na plateia",
  fonte="Prefeitura de Santa Rosa do Sul (21/12/2026)",
  cards=cards("🎓 Formatura dos 9º anos em Santa Rosa do Sul", [
    ("🎓 9º anos formados", "Alunos da rede municipal encerraram o ensino fundamental"),
    ("📅 Sexta, 18/12", "Cerimônia realizada na sexta-feira, 18 de dezembro de 2026"),
    ("👨‍👩‍👧 Famílias presentes", "Homenagens com familiares, professores e equipes escolares"),
    ("🏫 Rede municipal", "Formatura das escolas municipais de Santa Rosa do Sul")]),
  marcador="A solenidade celebrou o encerramento",
  corpo=[
   "As escolas da rede municipal de ensino de Santa Rosa do Sul realizaram na sexta-feira (18) a formatura dos 9º anos. A Prefeitura divulgou a cerimônia nesta segunda-feira (21).",
   "A solenidade celebrou o encerramento de uma etapa da trajetória escolar dos estudantes, com homenagens e a presença de familiares, professores e equipes escolares, em uma noite de despedida do ensino fundamental.",
   "O Portal LivreSom atualizará esta matéria com o número de formandos e as escolas participantes assim que a Secretaria Municipal de Educação divulgar os dados completos da cerimônia.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Santa Rosa do Sul. Narração: repórter do Portal LivreSom."]),
]

for i, a in enumerate(ARTS):
    slug = a["slug"]
    assert slug not in {d["slug"] for d in dados}, slug
    capa(slug, a["src"])
    art = {
     "slug": slug, "titulo": a["titulo"], "subtitulo": a["subtitulo"], "resumo": a["resumo"],
     "cidade": a["cidade"], "cidade_key": a["cidade_key"], "cidades_keys": [a["cidade_key"]],
     "categoria": a["categoria"], "categoria_key": a["categoria_key"],
     "data": "2026-12-21", "hora": "19:00",
     "imagem": slug + "-20261221.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "img_alt": a["alt"], "fonte_nome": a["fonte"], "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + (len(ARTS) - i),
     "label": f"{a['categoria']} · {a['cidade']} · 21/12, 19:00", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": a["corpo"],
    }
    audio(art["audio"], a["voz"], art["titulo"] + ". " + " ".join(a["corpo"]))
    dados.insert(1 + i, art)
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1
    assert f"<p>{a['marcador']}" in pagina
    pagina = pagina.replace(f"<p>{a['marcador']}", a["cards"] + f"<p>{a['marcador']}", 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}-20261221.webp",
                            f"https://portal.livresom.com/images/{slug}-20261221-og.jpg")
    (BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
    print("pagina", slug, len(pagina))
    u = f"https://portal.livresom.com/noticias/{slug}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-21T19:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]

# ---------- 600: crocheteiras Gaivota, guirlandas instaladas (mesma URL) ----------
CRO = "crocheteiras-balneario-gaivota-guirlandas-decoracao-prefeitura-natal"
upd_cro = ("Atualização — 21/12/2026 hr19:00: as guirlandas de crochê produzidas pelas crocheteiras de Balneário Gaivota "
 "já enfeitam a Prefeitura. As peças, feitas na semana passada em parceria com a Secretaria Municipal de Cultura, "
 "foram instaladas nesta segunda-feira (21) no prédio da Prefeitura, segundo a Gaiva TV. Quem passar pelo local já "
 "pode ver a decoração natalina feita à mão pelo Projeto Crocheteiras Arte das Linhas.")
pag = (BASE / "noticias" / f"{CRO}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr19:00" not in pag
ancora = "<p>As crocheteiras de Balneário Gaivota se reuniram"
assert ancora in pag
cards_cro = cards("🧶 Guirlandas instaladas na Prefeitura da Gaivota", [
    ("✅ Instaladas nesta segunda (21)", "Guirlandas de crochê já enfeitam o prédio da Prefeitura"),
    ("🧶 Feitas à mão", "Peças do Projeto Crocheteiras Arte das Linhas"),
    ("🏛️ Parceria com a Cultura", "Produção em parceria com a Secretaria Municipal de Cultura"),
    ("📍 Prefeitura da Gaivota", "Decoração natalina visível para quem passa pelo local")])
pag = pag.replace(ancora, cards_cro + f"<p>{upd_cro}</p>\n        " + ancora, 1)
pag = pag.replace(f"/audios/{CRO}.mp3", f"/audios/{CRO}-v2.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{CRO}.html").write_text(pag, encoding="utf-8")
for r in dados:
    if r["slug"] == CRO:
        r["audio"] = CRO + "-v2.mp3"
        r["corpo"] = [upd_cro] + (r.get("corpo") or [])
audio(CRO + "-v2.mp3", PADRAO,
      "Guirlandas de crochê das crocheteiras de Balneário Gaivota já enfeitam a Prefeitura. " + upd_cro +
      " Por Máikon Cristian — Portal LivreSom, com informações da Gaiva TV. Narração: repórter do Portal LivreSom.")
print("atualizada", CRO)

# ---------- 604: Natal Torres, parada São Jorge (mesma URL) ----------
NAT = "natal-torres-papai-noel-bairros-fim-de-semana-praia-paraiso-itapeva-vila-sao-joao"
upd_nat = ("Atualização — 21/12/2026 hr19:00: o Papai Noel nos Bairros, do Natal de Torres, passou na noite de domingo (20) "
 "pela Praça José Katiel, no bairro São Jorge, com a chegada do Papai Noel para fotos com as crianças e shows da Banda "
 "Kadosh e do grupo Pé de Fulo, com entrada gratuita, segundo a Prefeitura. A programação segue nesta segunda-feira (21), "
 "na Orla Gastronômica, na terça-feira (22), próximo à Guti-Guti, na Avenida José Bonifácio, e na quarta-feira (23), na "
 "Praça Getúlio Vargas, sempre a partir das 19h e de graça.")
pag = (BASE / "noticias" / f"{NAT}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr19:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr12:00"
assert ancora in pag
pag = pag.replace(ancora, f"<p>{upd_nat}</p>\n        " + ancora, 1)
pag = pag.replace(f"/audios/{NAT}-v2.mp3", f"/audios/{NAT}-v3.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{NAT}.html").write_text(pag, encoding="utf-8")
for r in dados:
    if r["slug"] == NAT:
        r["audio"] = NAT + "-v3.mp3"
        r["corpo"] = [upd_nat] + (r.get("corpo") or [])
audio(NAT + "-v3.mp3", PADRAO,
      "Papai Noel nos Bairros de Torres encanta o São Jorge com shows na Praça José Katiel. " + upd_nat +
      " Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom.")
print("atualizada", NAT)

# ---------- 599: Ícaro & Gilmar, camarotes esgotados (shows.html) ----------
shows = (BASE / "shows.html").read_text(encoding="utf-8")
velho = "Domingo, 27/12, no Mailing Lagoa. Portões às 15h."
novo = ("Domingo, 27/12, no Mailing Lagoa. Portões às 15h. Camarotes esgotados, segundo a casa nesta segunda-feira (21); "
        "restam poucos ingressos dos últimos lotes. Classificação de 16 anos.")
assert velho in shows and "Camarotes esgotados" not in shows
(BASE / "shows.html").write_text(shows.replace(velho, novo, 1), encoding="utf-8")
print("shows.html atualizado")

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
