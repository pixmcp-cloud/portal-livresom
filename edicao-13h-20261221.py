#!/usr/bin/env python3
"""Edição das 13h de segunda, 21/12/2026 — Moto Verão Arroio (562) nova; tempo (566) atualizado."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
CLIMA = "avocado_v2:vdc_5723"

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

# ---------- ARROIO DO SILVA (nova, item 562) ----------
MOT = "arroio-do-silva-1-moto-verao-30-janeiro-2027-centro"
assert MOT not in {d["slug"] for d in dados}
capa(MOT, Path.home() / "workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-5176b172-fc1f-4436-bc4e-ffaf825c4dd1.webp")
CORPO_MOT = [
 "⏳ Validade deste serviço: 1º Moto Verão de Balneário Arroio do Silva no sábado, 30 de janeiro de 2027, às 10h, no Centro, conforme o calendário oficial do Verão 2026/2027 da Prefeitura. Depois disso, confira a atualização mais recente.",
 "Balneário Arroio do Silva vai receber o 1º Moto Verão, encontro de motociclistas marcado para sábado, 30 de janeiro de 2027, às 10h, no Centro. O evento foi anunciado pela Prefeitura nesta segunda-feira (21) e faz parte do calendário oficial do Verão 2026/2027 do município.",
 "O sábado do Moto Verão terá programação o dia todo no Arroio: às 8h, torneio praiano de vôlei sub-15 feminino e masculino na Quadra Central; às 10h, o encontro de motociclistas no Centro; às 20h, Música na Praça, no Palco 2; e às 22h, show nacional do Overdriver Duo, no Palco Principal.",
 "Serviço — onde: Centro de Balneário Arroio do Silva. Quando: sábado, 30 de janeiro de 2027, às 10h. Como participar: o encontro é aberto ao público no Centro; o Portal LivreSom atualizará esta matéria assim que a Prefeitura divulgar as orientações de inscrição e de chegada dos motociclistas.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.",
]
art_mot = {
 "slug": MOT,
 "titulo": "Balneário Arroio do Silva terá 1º Moto Verão em 30 de janeiro de 2027; veja horário, local e programação do dia",
 "subtitulo": "Encontro de motociclistas será às 10h, no Centro, dentro do calendário oficial do Verão 2026/2027, com vôlei de praia, Música na Praça e show do Overdriver Duo no mesmo sábado",
 "resumo": "1º Moto Verão de Balneário Arroio do Silva está marcado para sábado, 30 de janeiro de 2027, às 10h, no Centro, segundo o calendário oficial da Prefeitura",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
 "categoria": "Agenda", "categoria_key": "agenda",
 "data": "2026-12-21", "hora": "13:00",
 "imagem": MOT + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Motociclistas reunidos ao lado de motos custom estacionadas em rua de cidade praiana, com palmeiras, comércios baixos e o mar ao fundo",
 "fonte_nome": "Prefeitura de Balneário Arroio do Silva, calendário oficial do Verão 2026/2027 (21/12/2026)",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": ordem_max + 1,
 "label": "Agenda · Balneário Arroio do Silva · 21/12, 13:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": MOT + ".mp3", "corpo": CORPO_MOT,
}
audio(MOT + ".mp3", PADRAO, art_mot["titulo"] + ". " + " ".join(CORPO_MOT[1:]))

dados = [dados[0], art_mot] + dados[1:]

def publicar_nova(art, cards, marcador):
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1
    assert marcador in pagina
    pagina = pagina.replace(f"<p>{marcador}", cards + f"<p>{marcador}", 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261221.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261221-og.jpg")
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

cards_mot = (CARDS_CSS + '<h2 class="pl-servico-titulo">🏍️ 1º Moto Verão — Balneário Arroio do Silva</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>📅 Sábado, 30/01/2027</b><span>Encontro de motociclistas às 10h, no Centro</span></div>'
 '<div class="pl-servico-card"><b>🏐 8h · Vôlei sub-15</b><span>Torneio praiano feminino e masculino na Quadra Central</span></div>'
 '<div class="pl-servico-card"><b>🎶 20h · Música na Praça</b><span>Programação da noite no Palco 2</span></div>'
 '<div class="pl-servico-card"><b>🎸 22h · Overdriver Duo</b><span>Show nacional no Palco Principal</span></div>'
 '</div>')
publicar_nova(art_mot, cards_mot, "O sábado do Moto Verão")

# sitemaps da nova
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{MOT}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-21T13:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art_mot['titulo'])}</news:title>\n"
 "      <news:keywords>Balneário Arroio do Silva, Agenda</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")

# ---------- TEMPO (atualização, item 566) ----------
TEMPO = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
upd = ("Atualização — 21/12/2026 hr13:00: a Defesa Civil de Santa Catarina elevou para moderado o risco de ocorrências "
 "associadas aos temporais entre as tardes e noites de terça-feira (22) e quinta-feira (24), véspera de Natal, em "
 "Sombrio, Balneário Gaivota e em toda a AMESC. A observação meteorológica divulgada nesta segunda-feira (21), às "
 "11h10, vale até as 20h de quinta (24) e alerta para temporais isolados e chuva pontualmente intensa, com risco "
 "de destelhamentos, danos na rede elétrica, alagamentos e queda de galhos e árvores. Para a terça-feira (22), "
 "segue valendo o aviso laranja do INMET, o nível de perigo, até as 23h59, com chuva de 30 a 60 milímetros por "
 "hora, ventos de 60 a 100 quilômetros por hora e granizo. Na quarta-feira (23), o INMET mantém aviso amarelo, "
 "de perigo potencial, válido até as 23h59, com chuva de 20 a 30 milímetros por hora, ou até 50 milímetros no "
 "dia, ventos de 40 a 60 quilômetros por hora e possibilidade de granizo, incluindo os municípios da região. "
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: temporais entre as tardes e noites de "
 "terça (22) a quinta-feira (24), com observação da Defesa Civil válida até as 20h de quinta; aviso laranja do "
 "INMET na terça, até as 23h59, e aviso amarelo na quarta, até as 23h59. Como se proteger: não se abrigue "
 "debaixo de árvores, não estacione perto de torres de transmissão e placas e desligue aparelhos elétricos em "
 "caso de descargas frequentes. Em emergência, ligue 199, da Defesa Civil, ou 193, do Corpo de Bombeiros; para "
 "receber alertas por SMS, envie o CEP para 40199. O Portal LivreSom atualizará esta matéria com o novo boletim "
 "da Defesa Civil na manhã de terça-feira.")
cards = (CARDS_CSS + '<h2 class="pl-servico-titulo">🟡 Risco moderado de temporais — terça (22) a quinta (24)</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🟡 Risco moderado</b><span>Defesa Civil de SC: temporais isolados e chuva intensa entre as tardes e noites de terça (22) a quinta (24)</span></div>'
 '<div class="pl-servico-card"><b>🟠 Terça (22)</b><span>Aviso laranja do INMET até as 23h59: chuva de 30 a 60 mm/h, ventos de 60 a 100 km/h e granizo</span></div>'
 '<div class="pl-servico-card"><b>🟡 Quarta (23)</b><span>Aviso amarelo do INMET até as 23h59: chuva de 20 a 30 mm/h, ventos de 40 a 60 km/h e granizo</span></div>'
 '<div class="pl-servico-card"><b>⏳ Validade</b><span>Observação da Defesa Civil válida até quinta (24), às 20h</span></div>'
 '<div class="pl-servico-card"><b>📞 Emergência</b><span>199 Defesa Civil · 193 Bombeiros · alertas por SMS no 40199</span></div>'
 '</div>')
novo_titulo = "Defesa Civil coloca Sombrio, Gaivota e AMESC em risco moderado de temporais de terça (22) a quinta (24)"
novo_sub = "Observação vale até as 20h de quinta; terça tem aviso laranja do INMET e quarta, aviso amarelo, com chuva forte, ventos e granizo na região"
novo_resumo = "Defesa Civil de SC elevou para moderado o risco de temporais entre as tardes e noites de terça (22) a quinta (24) em Sombrio, Balneário Gaivota e toda a AMESC"
pag = (BASE / "noticias" / f"{TEMPO}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr13:00" not in pag
ancora = '<style>.pl-servico-cards'
assert ancora in pag
pag = pag.replace(ancora, cards + f"<p>{upd}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + TEMPO + "-v13.mp3", "/audios/" + TEMPO + "-v14.mp3")
pag = pag.replace('"dateModified": "2026-12-21T12:00:00-03:00"', '"dateModified": "2026-12-21T13:00:00-03:00"')
assert pag.count('name="portal:audio"') == 1
for r in dados:
    if r["slug"] == TEMPO:
        velho = r["titulo"]
        pag = pag.replace(H.escape(velho), H.escape(novo_titulo)).replace(velho, novo_titulo)
        r["titulo"] = novo_titulo; r["subtitulo"] = novo_sub; r["resumo"] = novo_resumo
        r["audio"] = TEMPO + "-v14.mp3"
        r["fonte_nome"] = "Defesa Civil de SC, observação meteorológica de 21/12/2026; INMET, avisos de tempestade de 20/12/2026"
        r["fonte_url"] = ""
        corpo = r.get("corpo") or []
        r["corpo"] = ([corpo[0], upd] + corpo[1:]) if corpo and corpo[0].startswith("⏳") else [upd] + corpo
(BASE / "noticias" / f"{TEMPO}.html").write_text(pag, encoding="utf-8")
audio(TEMPO + "-v14.mp3", CLIMA, novo_titulo + ". " + upd + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
print("atualizada", TEMPO)

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
