#!/usr/bin/env python3
"""Edição 10h segunda 28/12/2026 — Turvo: 8.124 faltas em consultas
de saúde em 2026 (Prefeitura de Turvo, Instagram oficial 28/12 08h48).
Itens 887/888/889 da coleta das 09:21 já publicados/atualizados
(Gaivota atendimento normal, BR-101 virada, limpeza Morro dos
Conventos) — sem duplicar. Pendências 875-878/882/883/885 seguem
em apuração sem confirmação primária nova."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SAUDE = "avocado_v2:qvd_03311"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=VOZ_SAUDE):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz.split(":")[-1].split("_")[0] in x.stdout or voz in x.stdout, x.stdout[:300]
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
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def salvar_webp(im, destino, teto=120000):
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

slug = "turvo-8124-faltas-consultas-saude-2026-como-desmarcar"
assert slug not in slugs
# capa real: ESF I São Luís, Turvo (foto Portal Litoral Sul/divulgação, conferida visualmente)
capa = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
if not capa.exists():
    im = Image.open("/tmp/turvo-esf.jpg").convert("RGB")
    # 1200x675 -> 1200x800 com preenchimento desfocado (sem cortar a fachada)
    fundo = im.resize((1422, 800), Image.LANCZOS).crop((111, 0, 1311, 800))
    from PIL import ImageFilter
    fundo = fundo.filter(ImageFilter.GaussianBlur(28))
    fundo.paste(im, (0, 62))
    salvar_webp(fundo, capa)
    fundo.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa", capa.stat().st_size, og.stat().st_size)

corpo = [
 "As unidades de saúde de Turvo registraram 8.124 faltas em consultas médicas e odontológicas ao longo de 2026, segundo balanço divulgado pela Prefeitura de Turvo nesta segunda-feira (28). Foram 5.441 faltas em consultas médicas e 2.683 em consultas odontológicas; a Prefeitura também apresentou, no mesmo balanço, 2.333 faltas em consultas com especialista.",
 "O recado da campanha municipal é direto: cada falta sem aviso é uma vaga que poderia ter atendido outra pessoa. Quem agenda e não pode comparecer deve avisar a unidade de saúde com antecedência, para que o horário seja liberado a outro paciente que também espera atendimento.",
 "O número chama atenção porque Turvo fechou 2026 com uma rede de Atenção Primária movimentada: no balanço de 12 meses divulgado pela Secretaria Municipal de Saúde, foram 55.814 consultas médicas com clínico geral e 5.923 consultas odontológicas nas Unidades Básicas de Saúde, além de 74.837 exames laboratoriais e 480 consultas de telemedicina desde 1º de setembro. As faltas, portanto, acontecem numa rede que atende muito — e cada vaga perdida pesa na fila de quem aguarda.",
 "Para 2027, a Prefeitura pede compromisso de quem agenda: comparecer no dia marcado ou desmarcar com antecedência. O atendimento nas unidades é gratuito pelo SUS, e o aviso prévio é o que permite à equipe reorganizar a agenda e chamar quem está na espera.",
 "Serviço — onde: unidades de saúde de Turvo. Quando: balanço das faltas de 2026 divulgado nesta segunda-feira (28), com pedido válido para os agendamentos de 2027. Quanto custa: o atendimento é gratuito pelo SUS. Como o morador ajuda: agendou, compareça; se não puder ir, avise a sua unidade de saúde com antecedência para liberar a vaga a outro paciente.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo e da Secretaria Municipal de Saúde de Turvo. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug,
 "titulo": "Turvo registra 8.124 faltas em consultas de saúde em 2026; veja como desmarcar e liberar a vaga",
 "subtitulo": "Foram 5.441 faltas em consultas médicas e 2.683 em odontológicas, segundo a Prefeitura de Turvo, que pede aviso prévio a quem não puder comparecer",
 "resumo": "Turvo teve 8.124 faltas em consultas médicas e odontológicas em 2026; Prefeitura pede que quem não puder ir avise a unidade e libere a vaga",
 "cidade": "Turvo", "cidade_key": "turvo", "cidades_keys": ["turvo"],
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-28", "hora": "10:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Unidade de saúde ESF I São Luís, em Turvo. Foto: Portal Litoral Sul/divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Fachada da unidade de saúde ESF I São Luís, da Secretaria Municipal de Saúde de Turvo, vista da rua em dia nublado",
 "fonte_nome": "Prefeitura de Turvo e Secretaria Municipal de Saúde de Turvo",
 "fontes": [
  {"titulo": "Prefeitura de Turvo — faltas em consultas de saúde em 2026: 8.124 registros e pedido de aviso prévio", "slug_curto": "TURVO2026-04"},
  {"titulo": "Prefeitura de Turvo — Balanço da Saúde 2026: Atenção Primária, consultas, exames e telemedicina", "slug_curto": "TURVO2026-05"},
 ],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Saúde · Turvo · 28/12, 10:00", "data_cat": "", "data_city": "",
 **autor, "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo))

dados.insert(1, art)
print("topo:", [d["slug"] for d in dados[:5]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
pagina = gp.render_artigo(art, dados)
ancora = "<p>As unidades de saúde de Turvo"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🏥 Turvo — faltas em consultas em 2026", [
  ("8.124 faltas", "Consultas médicas e odontológicas perdidas nas unidades de saúde de Turvo em 2026"),
  ("5.441 médicas", "Faltas em consultas médicas no balanço da Prefeitura"),
  ("2.683 odontológicas", "Faltas em consultas odontológicas; especialista somou 2.333 faltas no mesmo balanço"),
  ("📞 Não pode ir? Avise", "Avisar a unidade com antecedência libera a vaga para outro paciente"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T10:00:00-03:00</news:publication_date>\n"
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
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=10):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

idx_html = (BASE / "index.html").read_text(encoding="utf-8")
novo = re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/2026\.", "Conteúdo atualizado em 28/12/2026.", idx_html, count=1)
assert novo != idx_html or "Conteúdo atualizado em 28/12/2026." in idx_html
(BASE / "index.html").write_text(novo, encoding="utf-8")
print("rodape index 28/12/2026")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
mp3 = BASE / "audios" / art["audio"]
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
