#!/usr/bin/env python3
"""Edição das 09h de segunda, 21/12/2026 — Sombrio educação/VAAR (item 547 da coleta)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
SLUG = "sombrio-educacao-vaar-fundeb-salas-climatizadas-balanco-2026"
assert SLUG not in {d["slug"] for d in dados}
CORPO = [
 "A rede municipal de ensino de Sombrio fecha o ano letivo de 2026 com todas as salas de aula das escolas e dos Centros de Educação Infantil (CEIs) climatizadas, segundo balanço divulgado pela Prefeitura nesta segunda-feira (21). No mesmo balanço, a Secretaria Municipal de Educação afirma ter cumprido todas as condicionalidades do Valor Aluno Ano por Resultado (VAAR), complementação do Fundeb ligada a gestão, aprendizagem e redução das desigualdades.",
 "O cumprimento das condicionalidades é uma das etapas para a rede concorrer à complementação-VAAR; o valor e a habilitação final dependem da avaliação e da publicação oficial do Ministério da Educação e do FNDE. O Portal LivreSom atualizará esta matéria quando houver confirmação oficial de habilitação e de eventual valor para Sombrio, sem antecipar número.",
 "O balanço de 2026 cita ainda formação continuada dos profissionais com o Sistema Aprende Brasil, capacitações em parceria com a APAE e a OAB, a Oficina Maker de Robótica com o SESI na Escola Antônio Stuart, no Retiro da União, dois seminários municipais de educação e as etapas teóricas do Plano de Contingência escolar (Plancon). A avaliação é assinada pelo secretário municipal de Educação, Jonas D'Ávila.",
 "Serviço — onde: escolas e CEIs da rede municipal de Sombrio. Quando: balanço do ano letivo de 2026, divulgado em 21 de dezembro de 2026. Como afeta o morador: salas climatizadas para alunos e professores e, se a habilitação ao VAAR for confirmada pelo MEC/FNDE, recursos complementares do Fundeb para a educação municipal.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": SLUG,
 "titulo": "Educação de Sombrio fecha 2026 com 100% das salas climatizadas e condicionalidades do VAAR/Fundeb cumpridas",
 "subtitulo": "Balanço da Prefeitura cita formação de professores, robótica com o SESI e Plancon; habilitação e valor do VAAR ainda dependem de confirmação do MEC/FNDE",
 "resumo": "Sombrio encerra 2026 com todas as salas de escolas e CEIs climatizadas e, segundo a Prefeitura, as condicionalidades do VAAR/Fundeb cumpridas",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Educação", "categoria_key": "educacao",
 "data": "2026-12-21", "hora": "09:00",
 "imagem": SLUG + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Sala de aula de escola municipal com ar-condicionado ligado, carteiras organizadas e kit de robótica sobre a mesa do professor",
 "fonte_nome": "Prefeitura de Sombrio (balanço da Secretaria Municipal de Educação, 21/12/2026)",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": "Educação · Sombrio · 21/12, 09:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": CORPO,
}
audio(SLUG + ".mp3", "avocado_v2:vdc_5723_pt_br_2324b424", art["titulo"] + ". " + " ".join(CORPO))
dados = [dados[0], art] + dados[1:]
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
cards = (CARDS_CSS + '<h2 class="pl-servico-titulo">🎓 Balanço da educação de Sombrio em 2026</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>❄️ 100% climatizadas</b><span>Salas de aula das escolas e dos CEIs da rede municipal</span></div>'
 '<div class="pl-servico-card"><b>📚 VAAR/Fundeb</b><span>Condicionalidades cumpridas, segundo a Prefeitura; habilitação e valor aguardam o MEC/FNDE</span></div>'
 '<div class="pl-servico-card"><b>🤖 Robótica</b><span>Oficina Maker com o SESI na Escola Antônio Stuart, no Retiro da União</span></div>'
 '<div class="pl-servico-card"><b>👩‍🏫 Formação</b><span>Sistema Aprende Brasil, capacitações com APAE e OAB e dois seminários municipais</span></div>'
 '</div>')
marcador = "O cumprimento das condicionalidades"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", cards + f"<p>{marcador}", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261221.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261221-og.jpg")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina), "ordem", art["ordem"])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-21T09:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Sombrio, Educação</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
