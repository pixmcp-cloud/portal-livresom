#!/usr/bin/env python3
"""Atualização substancial 24/12/2026, na MESMA URL, da matéria do
Réveillon de Araranguá (10/12): planejamento anunciado pelo chefe de
gabinete Sandro Ramos em entrevista à Rádio Araranguá, relatada por
Diego Macan na Rádio Araranguá em 24/12 às 08h30 — estacionamento da
parte baixa do Largo Joênio Pires, no Morro dos Conventos, deverá fechar
em 31/12 com circulação desviada para o entorno do campo de futebol;
Balneário Ilhas com programação própria, queima de fogos e previsão de
balsa até 1h de 1º/1; atração sertaneja ainda em contratação; fogos de
baixo ruído e shows no Morro. Horário da Dazaranha NÃO cravado: a
contratação anterior indicava 23h e a entrevista indica após a virada.
Capa nova: foto real do Morro dos Conventos (arquivo de 03/08/2013),
Giuliana Frassetto / Wikimedia Commons, CC BY-SA 4.0, sem corte."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"      # Stalwart Gong (demais/Eventos)
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = agora.strftime("%H:%M")
SLUG = "reveillon-ararangua-dazaranha"

def audio(nome, texto, voz=VOZ):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    tts = texto.replace("Maikon", "Máikon")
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

# ---------- fontes curtas (registrar antes de publicar) ----------
for slug_curto, titulo_fonte, url in [
    ("REVEILLON2026-01",
     "Rádio Araranguá — Araranguá prepara Réveillon com shows, queima de fogos e programação também em Balneário Ilhas (entrevista de Sandro Ramos relatada por Diego Macan em 24/12/2026)",
     "https://radioararangua.com.br/ararangua-prepara-reveillon-com-shows-queima-de-fogos-e-programacao-especial-tambem-em-balneario-ilhas/"),
    ("REVEILLON2026-02",
     "Wikimedia Commons — Praia de Morro dos Conventos, foto de Giuliana Frassetto (arquivo de 03/08/2013), CC BY-SA 4.0",
     "https://commons.wikimedia.org/wiki/File:Praia_de_Morro_dos_Conventos.jpg"),
    ("REVEILLON2026-03",
     "Licença Creative Commons CC BY-SA 4.0 da foto da capa",
     "https://creativecommons.org/licenses/by-sa/4.0/"),
]:
    subprocess.run(["python3", "tools/fonte_curta.py", "registrar", slug_curto,
                    titulo_fonte, url, SLUG], cwd=BASE, check=True)

# ---------- capa real, sem corte (1280x960 -> webp) ----------
destino = BASE / "images" / f"{SLUG}-morro-conventos-2013-20261224.webp"
if not destino.exists():
    src = Path.home() / "workspace/muse-mail/attachments/morro-dos-conventos-2013-giuliana-frassetto-1280.jpg"
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    assert im.size == (1280, 960), im.size
    for q in (82, 76, 70, 64, 58, 52):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 160000:
            break
    print("capa", destino.name, destino.stat().st_size, im.size)
else:
    print("capa existe", destino.name, destino.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
por_slug = {d["slug"]: d for d in dados}
art = por_slug[SLUG]
posicao = dados.index(art)
print("posicao no catalogo (sem rejuvenescer):", posicao, "data original:", art["data"])

corpo = [
 "⏳ Validade deste serviço: Réveillon de Araranguá na quinta-feira, 31 de dezembro de 2026, no Morro dos Conventos e no Balneário Ilhas, conforme o planejamento anunciado pelo chefe de gabinete da Prefeitura, Sandro Ramos, em entrevista relatada nesta quinta-feira (24). O horário exato do fechamento do estacionamento, as vias alternativas e a operação definitiva da balsa ainda serão confirmados pela Prefeitura. Depois da virada, considere encerrado e confira a atualização mais recente.",
 f"Atualização — 24/12/2026 hr{HORA}: quem for passar a virada do ano no Morro dos Conventos, em Araranguá, precisa planejar onde deixar o carro. Em 31 de dezembro, todo o estacionamento da parte baixa do Largo Joênio Pires, em frente ao deck da beira-mar, deverá ficar fechado, com desvio de trânsito para a circulação em torno do campo de futebol. O planejamento foi detalhado pelo chefe de gabinete da Prefeitura, Sandro Ramos, em entrevista ao apresentador Lucas Casagrande, da Rádio Araranguá, relatada por Diego Macan nesta quinta-feira (24), às 8h30. É o anúncio do planejamento da virada: o horário exato do bloqueio e as vias alternativas ainda serão detalhados pela Prefeitura, e o Portal LivreSom atualizará esta matéria assim que a orientação definitiva de trânsito for publicada.",
 "O Balneário Ilhas também terá festa própria na virada. Segundo Sandro Ramos, a administração prevê programação no local, com queima de fogos, e a ampliação do funcionamento da balsa até 1h da sexta-feira, 1º de janeiro, para o retorno de moradores e veranistas. A operação definitiva da balsa ainda será confirmada. A contratação da atração sertaneja para o Balneário Ilhas ainda estava sendo concluída no momento da entrevista, sem nome anunciado.",
 "No Morro dos Conventos, a programação principal será em torno do Largo Joênio Pires, com atividades previstas das 20h de 31 de dezembro até cerca de 3h da madrugada. O DJ Belada deve abrir a programação musical por volta das 20h, com horário a ser ajustado pela organização, e a banda Scorpions também está entre as atrações confirmadas. A queima de fogos será na região do parapente, com baixo estampido e baixo ruído, no modelo adotado nos últimos anos. A atração principal segue sendo a Dazaranha, mas o horário do show ainda precisa da confirmação da programação oficial: a contratação anterior indicava a apresentação a partir das 23h de 31 de dezembro, enquanto a entrevista desta semana indica o show logo após a queima de fogos, à meia-noite, com a banda Scorpions na sequência. Até a Prefeitura divulgar a programação definitiva, o horário final não está cravado. Sandro Ramos convidou o público a chegar cedo e levar cadeiras e cooler, e a Prefeitura já se reuniu com as equipes de segurança privada e de organização do trânsito.",
 "Na publicação original desta matéria, em 10 de dezembro, o show da Dazaranha na beira-mar do Morro dos Conventos estava previsto para as 23h da quinta-feira (31/12), com cerca de 1h40 de duração e contrato de R$ 70 mil publicado no PNCP em 3 de dezembro; na época, a queima de fogos ainda estava em licitação, com propostas até 18 de dezembro. O planejamento detalhado agora pelo chefe de gabinete atualiza esse cenário, com o fechamento do estacionamento, a programação do Balneário Ilhas, a previsão de balsa até 1h e os fogos de baixo ruído no Morro.",
 "Serviço — onde: Morro dos Conventos (Largo Joênio Pires, parte baixa, com circulação pelo entorno do campo de futebol) e Balneário Ilhas, em Araranguá. Quando: quinta-feira, 31 de dezembro de 2026, na virada para 1º de janeiro de 2027. Como planejar: chegue com antecedência ao Morro dos Conventos, sem contar com o estacionamento da parte baixa do Largo Joênio Pires; no Balneário Ilhas, a previsão é de balsa funcionando até 1h de 1º de janeiro. Horário exato do bloqueio, vias alternativas, operação definitiva da balsa e horário final do show da Dazaranha serão atualizados nesta matéria quando a Prefeitura divulgar a programação oficial.",
 "Por Maikon Cristian — Portal LivreSom, com informações da entrevista do chefe de gabinete Sandro Ramos à Rádio Araranguá, relatada por Diego Macan. Narração: repórter do Portal LivreSom.",
]

art.update({
 "titulo": "Réveillon em Araranguá: estacionamento do Largo Joênio Pires deve fechar no Morro dos Conventos e balsa do Balneário Ilhas pode ir até 1h",
 "subtitulo": "Planejamento detalhado pelo chefe de gabinete Sandro Ramos: programação das 20h às 3h no Largo Joênio Pires, com DJ Belada, Dazaranha e banda Scorpions, fogos de baixo ruído no parapente, festa e fogos no Balneário Ilhas e horário final da Dazaranha ainda a confirmar",
 "resumo": "Réveillon de Araranguá em 31/12: estacionamento da parte baixa do Largo Joênio Pires, no Morro dos Conventos, deverá fechar, com desvio pelo entorno do campo de futebol; Balneário Ilhas terá programação e fogos, com previsão de balsa até 1h de 1º/1, segundo o chefe de gabinete Sandro Ramos",
 "imagem": destino.name, "img_w": 1280, "img_h": 960,
 "imagem_credito": "Praia do Morro dos Conventos, em Araranguá, em foto de arquivo de 3 de agosto de 2013; a imagem não retrata a montagem do Réveillon. Foto: Giuliana Frassetto / Wikimedia Commons, CC BY-SA 4.0",
 "imagem_tipo": "foto",
 "img_alt": "Vista da praia do Morro dos Conventos, em Araranguá, com cactos em primeiro plano, dunas, faixa de areia e o mar ao fundo sob céu azul",
 "fonte_nome": "Entrevista do chefe de gabinete Sandro Ramos ao apresentador Lucas Casagrande, da Rádio Araranguá, relatada por Diego Macan em 24/12/2026, às 8h30",
 "fontes": [
   {"titulo": "Rádio Araranguá — Araranguá prepara Réveillon com shows, queima de fogos e programação também em Balneário Ilhas (24/12/2026)", "slug_curto": "REVEILLON2026-01"},
   {"titulo": "Wikimedia Commons — Praia de Morro dos Conventos, foto de Giuliana Frassetto, arquivo de 03/08/2013, CC BY-SA 4.0", "slug_curto": "REVEILLON2026-02"},
   {"titulo": "Licença Creative Commons CC BY-SA 4.0 da foto da capa", "slug_curto": "REVEILLON2026-03"},
 ],
 "fonte_url": "",
 "label": f"Eventos · Araranguá · 24/12, {HORA}",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + "-v2.mp3",
 "corpo": corpo,
})
# data/hora originais e posição preservadas: atualização não rejuvenesce
assert art["data"] == "2026-12-10" and dados.index(art) == posicao
art.pop("fonte", None)

audio(art["audio"], art["titulo"] + ". " + " ".join(corpo[1:5]) + " " + corpo[6])

pagina = gp.render_artigo(art, dados)
extra = cards("🎆 Réveillon de Araranguá — quinta, 31 de dezembro de 2026", [
 ("🚗 Estacionamento fechado", "Parte baixa do Largo Joênio Pires, no Morro dos Conventos, deverá ficar fechada em 31/12"),
 ("🔀 Circulação desviada", "Desvio pelo entorno do campo de futebol; horário exato do bloqueio e vias alternativas ainda serão detalhados"),
 ("⛴️ Balsa até 1h", "Previsão de ampliação do funcionamento da balsa do Balneário Ilhas até 1h de sexta, 1º de janeiro"),
 ("🎇 Balneário Ilhas", "Programação própria e queima de fogos previstas; atração sertaneja ainda em contratação, sem nome anunciado"),
 ("🕗 Das 20h às 3h", "Programação no Largo Joênio Pires: DJ Belada abre por volta das 20h e a festa segue até cerca de 3h da madrugada"),
 ("🎸 Dazaranha e Scorpions", "Dazaranha é a atração principal e a banda Scorpions também está confirmada; horário final da Dazaranha a confirmar — contratação anterior indicava 23h e a entrevista fala em show após os fogos, à meia-noite"),
 ("🔇 Fogos de baixo ruído", "Queima na região do parapente, com baixo estampido e baixo ruído, no modelo dos últimos anos"),
])
ancora = f"<p>Atualização — 24/12/2026 hr{HORA}"
assert ancora in pagina
pagina = pagina.replace(ancora, extra + ancora, 1)
pagina = re.sub(r'("dateModified": ")[^"]+',
                rf"\g<1>2026-12-24T{HORA}:00-03:00", pagina, count=1)
travas(pagina, SLUG)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", SLUG, len(pagina))

# sitemap.xml: lastmod da URL atualizada
sm_path = BASE / "sitemap.xml"
sm = sm_path.read_text(encoding="utf-8")
sm2 = re.sub(r"(reveillon-ararangua-dazaranha\.html</loc>\n    <lastmod>)[^<]+",
             r"\g<1>2026-12-24", sm, count=1)
if sm2 != sm:
    sm_path.write_text(sm2, encoding="utf-8"); print("sitemap lastmod 2026-12-24")

# sitemap-news: poda 48h (matéria atualizada não entra como nova)
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter = set(), []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        continue
    vistos.add(loc); manter.append(b)
(BASE / "sitemap-news.xml").write_text(
    sn[:sn.find("  <url>")] + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter))
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), "posicao", posicao)

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
mp3 = BASE / "audios" / art["audio"]
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[SLUG] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[SLUG])
