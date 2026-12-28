#!/usr/bin/env python3
"""Edição 18h segunda 28/12/2026 — coleta 17:21 itens 925-929.
926 Maracajá (novo), 928 PRF (atualização mesma URL, divergência nomeada).
925 poste Gaivota, 927 Torres CEEE, 929 lei fogos Gaivota: sem confirmação
oficial nesta hora, segurados para apuração."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_POLICIA = "avocado_v2:vdc_5723_pt_br_2324b424"
VOZ_TRANSITO = "avocado_v2:melody"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz):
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
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0px 8px 22px rgba(10,42,94,.25)}'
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
def capa_1200x800(origem, slug, foco_y=0.5):
    capa = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
    if capa.exists() and og.exists():
        print("capa existe", slug); return
    im = Image.open(origem).convert("RGB")
    w, h = im.size; alvo_h = int(w * 2 / 3)
    if alvo_h <= h:
        topo = int((h - alvo_h) * foco_y); im = im.crop((0, topo, w, topo + alvo_h))
    else:
        alvo_w = int(h * 3 / 2); esq = (w - alvo_w) // 2; im = im.crop((esq, 0, esq + alvo_w, h))
    im = im.resize((1200, 800), Image.LANCZOS)
    salvar_webp(im, capa)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("og", og.name, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 603, len(dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

# ---------- 928: atualização PRF (mesma URL) ----------
SLUG_P = "prf-operacao-natal-2026-br-101-sul-fluxo-restricao-carga"
art_p = next(d for d in dados if d["slug"] == SLUG_P)
assert "PRF2026-01" not in str(art_p.get("fontes"))
atualizacao = ("Atualização — 28/12/2026, às 18h00: a Operação Natal terminou e o foco agora é o Ano Novo. "
 "A Polícia Rodoviária Federal encerrou às 23h59 de domingo (27) a Operação Natal 2026 nas rodovias federais "
 "de Santa Catarina, depois de quatro dias de fiscalização, de quinta-feira (24) a domingo (27). No balanço "
 "da PRF em Santa Catarina, divulgado nesta segunda-feira (28), foram 84 acidentes, 128 pessoas feridas e "
 "três mortes no estado — no ano passado, com um dia a mais de operação, foram 149 acidentes, 173 feridos e "
 "quatro mortes. As três mortes deste ano aconteceram no domingo, em duas colisões frontais: na BR-116, em "
 "Água Doce, e na BR-280, em Rio Negrinho, fora da região do Portal. A fiscalização flagrou ainda 362 "
 "excessos de velocidade, 235 ultrapassagens em local proibido, 213 pessoas sem cinto de segurança e 74 "
 "motoristas sob efeito de álcool, segundo a PRF/SC. Atenção à divergência entre os balanços oficiais: o "
 "balanço nacional preliminar da PRF, também publicado nesta segunda-feira (28), traz números maiores para "
 "Santa Catarina — 98 sinistros e 149 feridos, com as mesmas três mortes — e avisa que as estatísticas ainda "
 "são preliminares, aguardando a consolidação nos sistemas da corporação. O Portal LivreSom mantém os dois "
 "balanços lado a lado e atualizará esta matéria quando a PRF consolidar os números. Para quem vai viajar na "
 "virada, a Operação Ano Novo começa à meia-noite desta quinta-feira (31) e segue até as 23h59 de domingo, "
 "3 de janeiro de 2027, com reforço nas rodovias federais, entre elas a BR-101, que corta Sombrio, Balneário "
 "Gaivota e toda a região. A orientação da PRF é planejar a viagem, revisar o veículo, não dirigir após "
 "beber e, em emergência em rodovia federal, ligar 191.")
art_p["corpo"].insert(0, atualizacao)
art_p["titulo"] = "BR-101: Operação Natal fecha com três mortes em SC; veja o reforço da PRF para o Ano Novo"
art_p["subtitulo"] = ("Balanço da PRF/SC aponta 84 acidentes e 128 feridos em quatro dias; balanço nacional "
 "preliminar traz 98 sinistros e 149 feridos para SC — Operação Ano Novo vai de quinta (31) a domingo (3)")
art_p["resumo"] = ("PRF encerrou a Operação Natal em SC com três mortes; Operação Ano Novo começa quinta (31) "
 "e vai até domingo (3), com reforço na BR-101")
art_p["fontes"] = list(art_p.get("fontes") or []) + [
 {"titulo": "Polícia Rodoviária Federal — PRF encerra Operação Natal 2026, balanço nacional preliminar, 28/12/2026",
  "slug_curto": "PRF2026-01"},
 {"titulo": "Conexão em Pauta, com informações da PRF/SC — balanço da Operação Natal e reforço para o Ano Novo em SC, 28/12/2026",
  "slug_curto": "PRF2026-02"}]
art_p["audio"] = SLUG_P + "-v2.mp3"
texto_p = ("Atualização da BR-101 e das rodovias federais de Santa Catarina. " + atualizacao
 .replace("BR-116", "BR cento e dezesseis").replace("BR-280", "BR duzentos e oitenta")
 .replace("BR-101", "BR cento e um")
 + " Narração: repórter do Portal LivreSom.")
audio(art_p["audio"], texto_p, VOZ_TRANSITO)

# ---------- 926: Maracajá motoristas (novo) ----------
slug = "maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo"
assert slug not in slugs
corpo = [
 "Dois motoristas de aplicativo foram assaltados e feridos com golpes de faca em Maracajá neste domingo (27), durante corridas com passageiros. Um dos carros levados foi recuperado pela Polícia Militar em Içara, horas depois do primeiro crime. As duas ocorrências foram registradas e encaminhadas para investigação, segundo relatos atribuídos à Polícia Militar divulgados nesta segunda-feira (28).",
 "O primeiro assalto foi durante a madrugada de domingo. Um motorista de 42 anos transportava três passageiros que embarcaram no bairro Nossa Senhora da Salete, em Criciúma, com destino ao bairro Esplanada, em Içara. A cerca de cinco a sete quilômetros do destino, os ocupantes anunciaram o roubo: segundo o relato da vítima à Polícia Militar, os assaltantes estavam com uma pistola e uma faca, agrediram o condutor e o atingiram com um golpe de faca na perna. Depois de um período sob o poder dos criminosos, ele foi deixado às margens da BR-101, em frente a uma empresa, em Maracajá, e o grupo fugiu com o Renault Kwid branco dele.",
 "Por volta do meio-dia, guarnições do 29º Batalhão de Polícia Militar localizaram o Kwid abandonado nos fundos de uma empresa na Rodovia Mário Guedin, no bairro Poço Oito, em Içara. Testemunhas disseram ter visto três homens saindo do local em direção à Via Rápida; foram feitas buscas, mas os suspeitos não foram encontrados. O carro foi recuperado e encaminhado à Polícia Civil.",
 "O segundo crime foi às 23h10 de domingo, também em Maracajá. Um motorista de aplicativo de 37 anos fazia uma corrida de Criciúma para Araranguá quando, nas proximidades de um restaurante, um dos passageiros alegou estar passando mal e pediu que ele parasse. Assim que o veículo parou, um dos ocupantes anunciou o assalto e atingiu o motorista com uma facada na região do abdômen. A vítima conseguiu sair do carro, correr até o estabelecimento e pedir ajuda; os criminosos fugiram com o automóvel pela BR-101, no sentido sul. O motorista recebeu os primeiros atendimentos da equipe de socorro da concessionária da rodovia e foi encaminhado ao Hospital Regional de Araranguá. O estado de saúde dele e o segundo veículo ainda não foram divulgados oficialmente.",
 "Serviço — em emergência, ligue 190 para a Polícia Militar. Denúncias podem ser feitas à Polícia Civil pelo 181, com sigilo garantido. O Portal LivreSom atualizará esta matéria quando a polícia divulgar o estado de saúde das vítimas, a recuperação do segundo carro ou a identificação de suspeitos — até lá, ninguém é apontado como autor dos crimes.",
 "Por Maikon Cristian — Portal LivreSom, com informações atribuídas à Polícia Militar. Narração: repórter do Portal LivreSom.",
]
capa_1200x800("/tmp/ed1800/media-generation-foto-jornal-stica-realista-hor-0-e770771d-1786-4400-a316-335d9ef1163c.webp", slug, 0.5)
art = {
 "slug": slug, "data": "2026-12-28", "hora": "18:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_tipo": "ilustrativa", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Polícia · Maracajá · 28/12, 18:00", "data_cat": "", "data_city": "",
 **autor, "audio": slug + ".mp3",
 "titulo": "Maracajá: dois motoristas de aplicativo são esfaqueados em assaltos durante corridas",
 "subtitulo": "Crimes foram neste domingo (27), em corridas saídas de Criciúma; um carro foi recuperado pela PM em Içara e o motorista atingido no abdômen foi levado ao Hospital Regional de Araranguá",
 "resumo": "Dois motoristas de aplicativo foram assaltados e esfaqueados em Maracajá neste domingo (27); um veículo foi recuperado em Içara e os casos estão sob investigação",
 "cidade": "Maracajá", "cidade_key": "maracaja", "cidades_keys": ["maracaja", "criciuma", "ararangua"],
 "categoria": "Polícia", "categoria_key": "policia",
 "imagem_credito": "Imagem ilustrativa",
 "img_alt": "Viatura policial com luzes vermelhas e azuis ligadas no acostamento de rodovia duplicada à noite, com cones de sinalização e policial de costas observando a pista",
 "fonte_nome": "Polícia Militar, via Portal Conexão Sul e Revista Única (28/12/2026)",
 "fontes": [
  {"titulo": "Portal Conexão Sul — motoristas de aplicativo esfaqueados e carros roubados em corridas em Maracajá, 28/12/2026",
   "slug_curto": "MARACAJA2026-01"},
  {"titulo": "Revista Única — dois motoristas de aplicativo vítimas de assaltos em menos de 24 horas no Sul de SC, 28/12/2026",
   "slug_curto": "MARACAJA2026-02"},
 ],
 "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo).replace("BR-101", "BR cento e um"), VOZ_POLICIA)
dados.insert(1, art)
print("topo:", [(d["ordem"], d["slug"]) for d in dados[:5]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")

pagina = gp.render_artigo(art_p, dados)
ancora = "<p>Atualização — 28/12/2026, às 18h00"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🚔 PRF em SC — Natal fechado, Ano Novo reforçado", [
   ("84 acidentes · 128 feridos · 3 mortes", "Balanço da PRF/SC da Operação Natal, de quinta (24) a domingo (27)"),
   ("98 sinistros · 149 feridos", "Balanço nacional preliminar da PRF para SC — números ainda em consolidação"),
   ("Operação Ano Novo: 31/12 a 03/01", "Da meia-noite de quinta (31) às 23h59 de domingo (3), com reforço na BR-101"),
   ("☎️ Emergência na rodovia: 191", "Planeje a viagem, revise o veículo e não dirija após beber"),
 ]) + ancora, 1)
travas(pagina, SLUG_P)
assert "PRF2026-01" in pagina and "às 18h00" in pagina
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-28T18:00:00-03:00"', pagina, count=1)
(BASE / "noticias" / f"{SLUG_P}.html").write_text(pagina, encoding="utf-8")
print("pagina prf", len(pagina))

pagina = gp.render_artigo(art, dados)
ancora = "<p>Dois motoristas de aplicativo foram assaltados"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🚔 Maracajá — dois assaltos a motoristas de aplicativo", [
   ("Domingo (27), madrugada", "Motorista de 42 anos ferido na perna e deixado às margens da BR-101; Kwid recuperado ao meio-dia em Içara"),
   ("Domingo (27), 23h10", "Motorista de 37 anos esfaqueado no abdômen perto de restaurante; levado ao Hospital Regional de Araranguá"),
   ("Investigação em andamento", "Suspeitos não localizados até a divulgação; segundo carro ainda não recuperado oficialmente"),
   ("☎️ Emergência: 190", "Denúncia à Polícia Civil pelo 181, com sigilo garantido"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina maracaja", len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
sm = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + SLUG_P + r"\.html</loc>\s*<lastmod>)[^<]+",
            r"\g<1>2026-12-28", sm, count=1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T18:00:00-03:00</news:publication_date>\n"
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
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for a in [art_p, art]:
    mp3 = BASE / "audios" / a["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[a["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{a['audio']}"}
    print("home-audio", a["slug"], ha[a["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
