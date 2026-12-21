#!/usr/bin/env python3
"""Edição das 18h de segunda, 21/12/2026 — coleta 17:21:
590 Maracajá pavimentação (nova), 592 Turvo UOM (nova), 593 Turvo formatura (nova),
595 balneabilidade IMA contexto Litoral Sul (atualização mesma URL).
Itens APURAR segurados (589 divergência ESF, 591, 594, 596, 597)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
SAUDE = "avocado_v2:qvd_03311"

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
 dict(slug="maracaja-pavimentacao-rodovia-esmeraldina-teixeira-simoes-espigao-da-toca",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-53ba3aac-f4f8-4543-a94a-511c1fa38e05.webp",
  titulo="Pavimentação da Rodovia Esmeraldina Teixeira Simões, em Maracajá: veja quanto já foi asfaltado e o investimento da obra",
  subtitulo="Dos 2.482,60 metros da via, no Espigão da Toca, 300 metros já receberam asfalto e 1.450 metros estão com a base pronta; investimento nas três rodovias da comunidade é de R$ 5.148.447,62",
  resumo="Em Maracajá, 300 metros da Rodovia Esmeraldina Teixeira Simões já foram asfaltados e 1.450 metros estão com a base pronta, no Espigão da Toca",
  cidade="Maracajá", cidade_key="maracaja", categoria="Cidade", categoria_key="cidade", voz=PADRAO,
  alt="Rolo compactador amarelo sobre asfalto novo em estrada rural cercada de morros verdes e casas, com cones e trabalhadores ao fundo",
  fonte="Prefeitura de Maracajá (21/12/2026)",
  cards=cards("🛣️ Pavimentação no Espigão da Toca, em Maracajá", [
    ("✅ 300 m asfaltados", "Trecho já pavimentado da Rodovia Esmeraldina Teixeira Simões"),
    ("🧱 1.450 m de base pronta", "Base concluída e preparada para receber o asfalto"),
    ("📏 Via de 2.482,60 m", "Extensão total da rodovia na comunidade do Espigão da Toca"),
    ("💰 R$ 5.148.447,62", "Investimento nas três rodovias da comunidade, pelo Estrada Boa Rural")]),
  marcador="A obra integra o Programa Estrada Boa Rural",
  corpo=[
   "A pavimentação asfáltica da Rodovia Esmeraldina Teixeira Simões, na comunidade de Espigão da Toca, em Maracajá, já tem 300 metros asfaltados e outros 1.450 metros com a base concluída, preparados para receber o asfalto. A via tem 2.482,60 metros de extensão. O prefeito Anibal Brambila vistoriou os trabalhos na sexta-feira (18), acompanhado do engenheiro Evânio Macalossi, e a Prefeitura divulgou o andamento nesta segunda-feira (21).",
   "A obra integra o Programa Estrada Boa Rural, do Governo do Estado, em parceria com o município, e inclui terraplanagem, drenagem, pavimentação e sinalização horizontal e vertical.",
   "O investimento total previsto é de R$ 5.148.447,62 para três rodovias do Espigão da Toca: a MR-427, com 996,06 metros, a Santos Cichella, com 733 metros, e a Esmeraldina Teixeira Simões, com 2.482,60 metros, somando 4.211,66 metros de vias pavimentadas na comunidade.",
   "Serviço — onde: Rodovia Esmeraldina Teixeira Simões, comunidade de Espigão da Toca, em Maracajá. Quando: vistoria na sexta-feira, 18 de dezembro de 2026, com obra em andamento. Quanto: investimento de R$ 5.148.447,62 nas três rodovias. Como afeta o morador: a pavimentação melhora o acesso da comunidade; o Portal LivreSom atualizará esta matéria com o prazo de conclusão e eventuais interdições assim que a Prefeitura divulgar.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Maracajá. Narração: repórter do Portal LivreSom."]),
 dict(slug="turvo-unidade-odontologica-movel-escolas-2027",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-bc7009d3-42cb-4838-bec6-f504552184b6.webp",
  titulo="Turvo recebe Unidade Odontológica Móvel que vai atender alunos nas escolas a partir de 2027; veja como funciona",
  subtitulo="Veículo equipado com cadeira odontológica completa, raio-X e esterilização vai percorrer todas as escolas municipais com dentista e atendente a bordo; é uma das 10 unidades enviadas a Santa Catarina",
  resumo="Turvo recebeu uma Unidade Odontológica Móvel que vai atender os alunos nas escolas municipais a partir do início das aulas em 2027",
  cidade="Turvo", cidade_key="turvo", categoria="Saúde", categoria_key="saude", voz=SAUDE,
  alt="Van branca de unidade odontológica móvel com a porta lateral aberta mostrando a cadeira de dentista, em frente a uma escola com alunos de mochila",
  fonte="Prefeitura de Turvo (21/12/2026)",
  cards=cards("🦷 Unidade Odontológica Móvel de Turvo", [
    ("📅 A partir de 2027", "Atendimento começa com o início das aulas nas escolas municipais"),
    ("🏫 Todas as escolas", "A unidade vai percorrer todas as escolas municipais de Turvo"),
    ("👩‍⚕️ Dentista a bordo", "Equipe com dentista e atendente dentro do veículo"),
    ("🩻 Estrutura completa", "Cadeira odontológica, raio-X, fotopolimerizador e esterilização")]),
  marcador="Equipada com cadeira odontológica completa",
  corpo=[
   "Os alunos das escolas municipais de Turvo vão passar a receber atendimento odontológico na própria escola a partir do início das aulas em 2027. A Prefeitura divulgou nesta segunda-feira (21) o recebimento de uma Unidade Odontológica Móvel (UOM), uma das 10 enviadas a Santa Catarina, que vai percorrer todas as escolas municipais com dentista e atendente a bordo.",
   "Equipada com cadeira odontológica completa, aparelho de raio-X, fotopolimerizador e equipamentos de esterilização e instrumentais, a unidade funciona como um consultório sobre rodas, levando o atendimento até onde os alunos estudam.",
   "A entrega faz parte da ampliação da frota municipal nos últimos dois anos, que também incluiu 3 retroescavadeiras para Agricultura e Obras, 1 caminhão compactador de lixo e 1 caminhão para as estradas municipais, segundo a Prefeitura.",
   "Serviço — onde: escolas municipais de Turvo, com a unidade itinerante. Quando: atendimento a partir do início das aulas em 2027. Como o aluno acessa: na própria escola, durante a passagem da unidade; o Portal LivreSom atualizará esta matéria com o cronograma por escola assim que a Secretaria de Educação e a Secretaria de Saúde divulgarem.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom."]),
 dict(slug="turvo-escola-laurita-manfredini-bristot-formatura-16-alunos",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-f30fee4e-5993-4071-afa6-6a41b7e045d1.webp",
  titulo="Escola Laurita Manfredini Bristot, em Turvo, forma 16 alunos em cerimônia no Centro de Eventos",
  subtitulo="Solenidade reuniu estudantes, familiares, equipe escolar e autoridades; a maioria dos formandos fez toda a trajetória na instituição, desde o pré-escolar",
  resumo="A Escola Laurita Manfredini Bristot, de Turvo, formou 16 alunos em cerimônia no Centro de Eventos do município",
  cidade="Turvo", cidade_key="turvo", categoria="Educação", categoria_key="educacao", voz=PADRAO,
  alt="Alunos de beca e capelo segurando diplomas no palco de um salão de eventos, com famílias aplaudindo na plateia",
  fonte="Prefeitura de Turvo (21/12/2026)",
  cards=cards("🎓 Formatura em Turvo", [
    ("🎓 16 formandos", "Alunos da Escola Laurita Manfredini Bristot"),
    ("📍 Centro de Eventos", "Cerimônia realizada no Centro de Eventos de Turvo"),
    ("📅 Quarta, 16/12", "Formatura realizada na quarta-feira, 16 de dezembro de 2026"),
    ("👨‍👩‍👧 Famílias presentes", "Solenidade reuniu familiares, equipe escolar e autoridades")]),
  marcador="Participaram a diretora Alessandra Trichês",
  corpo=[
   "A Escola de Educação Básica Municipal Laurita Manfredini Bristot, de Turvo, formou 16 alunos em cerimônia realizada na quarta-feira (16), no Centro de Eventos do município. A solenidade reuniu estudantes, familiares, equipe escolar e autoridades, segundo a Prefeitura, que divulgou a formatura nesta segunda-feira (21).",
   "A maioria dos formandos fez toda a trajetória na instituição, desde o pré-escolar, o que deu um tom de despedida especial à noite de entrega dos diplomas.",
   "Participaram a diretora Alessandra Trichês, a professora Edna Feltrin, madrinha da turma, e a secretária municipal de Educação, Liandra Piazza Dal Pont, ex-professora de vários dos formandos.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom."]),
]

for i, a in enumerate(ARTS):
    slug = a["slug"]
    assert slug not in {d["slug"] for d in dados}, slug
    capa(slug, a["src"])
    art = {
     "slug": slug, "titulo": a["titulo"], "subtitulo": a["subtitulo"], "resumo": a["resumo"],
     "cidade": a["cidade"], "cidade_key": a["cidade_key"], "cidades_keys": [a["cidade_key"]],
     "categoria": a["categoria"], "categoria_key": a["categoria_key"],
     "data": "2026-12-21", "hora": "18:00",
     "imagem": slug + "-20261221.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "img_alt": a["alt"], "fonte_nome": a["fonte"], "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + (len(ARTS) - i),
     "label": f"{a['categoria']} · {a['cidade']} · 21/12, 18:00", "data_cat": "", "data_city": "",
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
     "      </news:publication>\n      <news:publication_date>2026-12-21T18:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]

# ---------- 595: balneabilidade, contexto Litoral Sul (mesma URL) ----------
BAL = "balneabilidade-ima-200-pontos-proprios-sul-sc"
upd = ("Atualização — 21/12/2026 hr18:00: no Litoral Sul, entre Paulo Lopes e Passo de Torres, apenas 3 dos 47 pontos "
 "monitorados estão impróprios para banho no terceiro relatório de balneabilidade do IMA, divulgado na sexta-feira (18) — "
 "um em Balneário Arroio do Silva, um em Balneário Gaivota e um na Praia do Rincão. Laguna, Imbituba, Garopaba, Jaguaruna, "
 "Araranguá, Paulo Lopes e Passo de Torres têm todos os pontos próprios. Em Balneário Gaivota seguem 6 dos 7 pontos próprios, "
 "com o Ponto 02 da Praia das Gaivotas, em frente à Rua Espírito Santo, impróprio. O IMA recomenda evitar o banho de mar nas "
 "24 a 48 horas após chuvas fortes, principalmente perto de canais e galerias pluviais, e conferir a placa de balneabilidade "
 "no local. O próximo boletim é esperado nesta terça-feira (22).")
pag = (BASE / "noticias" / f"{BAL}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr18:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr08:00"
assert ancora in pag
cardsb = cards("🏖️ Balneabilidade no Litoral Sul", [
    ("✅ 44 de 47 próprios", "Só 3 pontos impróprios entre Paulo Lopes e Passo de Torres"),
    ("📍 Gaivota: 6 de 7", "Impróprio só o Ponto 02, em frente à Rua Espírito Santo"),
    ("🌧️ Depois da chuva, espere", "Evite o banho 24 a 48 horas após chuva forte, diz o IMA"),
    ("📅 Novo boletim terça (22)", "Relatórios do IMA são semanais na temporada")])
pag = pag.replace(ancora, cardsb + f"<p>{upd}</p>\n        " + ancora, 1)
pag = pag.replace(f"/audios/{BAL}-v2.mp3", f"/audios/{BAL}-v3.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{BAL}.html").write_text(pag, encoding="utf-8")
for r in dados:
    if r["slug"] == BAL:
        r["audio"] = BAL + "-v3.mp3"
        corpo = r.get("corpo") or []
        r["corpo"] = ([corpo[0], upd] + corpo[1:]) if corpo and corpo[0].startswith("⏳") else [upd] + corpo
audio(BAL + "-v3.mp3", SAUDE,
      "Balneabilidade no Litoral Sul: só 3 dos 47 pontos estão impróprios para banho no início do verão, diz o IMA. "
      + upd + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
print("atualizada", BAL)

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
