#!/usr/bin/env python3
"""Edição 15h segunda 28/12/2026 — coleta 14:21 itens 911-914.
912 ESF Rio Verde Torres (novo), 913 BR-101 atualização mesma URL.
911 Vando Lipert e 914 Criciúma moto: sem confirmação oficial, segurados."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SAUDE = "avocado_v2:qvd_03311"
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
assert len(dados) == 599, len(dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

# ---------- 913: atualização BR-101 (mesma URL) ----------
SLUG_B = "br-101-sul-2-2-milhoes-veiculos-natal-ano-novo-melhores-horarios"
art_b = next(d for d in dados if d["slug"] == SLUG_B)
assert "BR1012026-04" not in str(art_b.get("fontes"))
atualizacao = ("Atualização — 28/12/2026, às 15h00: a Motiva Costeira fechou a operação de Natal da BR-101 Sul "
 "sem vítimas fatais no trecho entre Paulo Lopes e Passo de Torres. Entre 23 e 27 de dezembro, foram 887.076 "
 "passagens de veículos pelas praças de pedágio e 348 atendimentos das equipes da concessionária, que atuaram "
 "24 horas por dia com inspeção de tráfego, socorro mecânico, guincho e atendimento médico. O dia de maior "
 "movimento foi o domingo (27), com 207.009 veículos, seguido pela quarta-feira (23), com 201.535, e pelo "
 "sábado (26), com 195.789 passagens, segundo o balanço divulgado nesta segunda-feira (28) pela concessionária. "
 "Para o Ano Novo, a Motiva Costeira espera mais de 1 milhão de veículos no trecho entre 30 de dezembro e "
 "4 de janeiro, com maior movimentação em 31 de dezembro, 1º e 3 de janeiro — só no dia 3, a expectativa é de "
 "cerca de 221 mil veículos nas praças de pedágio. A recomendação é viajar antes das 7h ou após as 20h e, no "
 "dia 31, preferencialmente antes das 12h. Nas praças, as tags de cobrança automática têm pistas exclusivas e "
 "evitam a parada; também há totens de autoatendimento, e cartões de débito e crédito são aceitos nas cabines "
 "manuais e nos totens, enquanto o dinheiro é aceito apenas nas cabines manuais. O auxílio gratuito 24 horas "
 "segue pelo telefone 0800 255 5550. Ao ver viaturas, guinchos, ambulâncias ou profissionais no acostamento, "
 "reduza a velocidade, redobre a atenção à sinalização e, quando possível e seguro, mude de faixa — é o "
 "Movimento Afaste-se, reforçado pela concessionária.")
art_b["corpo"].insert(1, atualizacao)
art_b["fontes"] = [{"titulo": "Motiva Costeira — operação de Natal sem vítimas fatais e orientações para o Ano Novo na BR-101 Sul, 28/12/2026",
                    "slug_curto": "BR1012026-04"}]
art_b["audio"] = SLUG_B + "-v2.mp3"
texto_b = ("Atualização da BR-101 Sul. " + atualizacao
 .replace("887.076", "oitocentas e oitenta e sete mil e setenta e seis")
 .replace("207.009", "duzentos e sete mil e nove")
 .replace("201.535", "duzentos e um mil, quinhentos e trinta e cinco")
 .replace("195.789", "cento e noventa e cinco mil, setecentos e oitenta e nove")
 .replace("221 mil", "duzentos e vinte e um mil")
 .replace("0800 255 5550", "zero oitocentos, duzentos e cinquenta e cinco, cinquenta e cinco cinquenta")
 + " Narração: repórter do Portal LivreSom.")
audio(art_b["audio"], texto_b, VOZ_TRANSITO)

# ---------- 912: ESF Rio Verde Torres (novo) ----------
slug = "torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento"
assert slug not in slugs
corpo = [
 "⏳ Validade deste aviso: suspensão dos atendimentos do ESF Rio Verde, em Torres, até 3 de janeiro de 2027 (Secretaria Municipal de Saúde de Torres). Depois dessa data, considere encerrado e confira a atualização mais recente.",
 "Os atendimentos do ESF Rio Verde, em Torres, estão temporariamente suspensos até o dia 3 de janeiro. O aviso foi publicado nesta segunda-feira (28) pela Secretaria Municipal de Saúde de Torres: o temporal da véspera de Natal, em 24 de dezembro, obrigou a desativar o posto para manutenção, visando à segurança de pacientes e profissionais. A manutenção já está em andamento, segundo a Secretaria.",
 "Quem mora no território do Rio Verde não fica sem atendimento: durante a suspensão, a orientação é buscar o ESF Alberto João Miguel, na Vila São João, onde os pacientes serão acolhidos normalmente, informou a Secretaria Municipal de Saúde. O atendimento é gratuito, pelo SUS.",
 "Serviço — onde: ESF Alberto João Miguel, Rua Padre Réus, 1375, Vila São João, Torres. Quando: enquanto durar a suspensão do ESF Rio Verde, até 3 de janeiro de 2027. Horários regulares da unidade, segundo a Prefeitura de Torres: segunda, terça e quinta, das 8h às 12h e das 13h às 17h; quarta, das 8h às 12h e das 15h às 20h; e sexta, das 8h às 16h. Telefone: (51) 3626-9150, ramais 445 e 446. O Portal LivreSom atualizará esta matéria assim que a Secretaria confirmar a data de reabertura do ESF Rio Verde.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Secretaria Municipal de Saúde e da Prefeitura de Torres. Narração: repórter do Portal LivreSom.",
]
capa_1200x800("/tmp/ed1500/media-generation-foto-jornal-stica-realista-for-0-2c61d7b9-7f90-4c6e-bdc7-7974b6f4e736.webp", slug, 0.45)
art = {
 "slug": slug, "data": "2026-12-28", "hora": "15:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_tipo": "ilustrativa", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Saúde · Torres · 28/12, 15:00", "data_cat": "", "data_city": "",
 **autor, "audio": slug + ".mp3",
 "titulo": "Torres: ESF Rio Verde suspende atendimentos até 3 de janeiro; veja onde buscar atendimento",
 "subtitulo": "Temporal da véspera de Natal obrigou a desativar o posto para manutenção; moradores devem procurar o ESF Alberto João Miguel, na Vila São João, segundo a Secretaria de Saúde",
 "resumo": "ESF Rio Verde, em Torres, está com atendimentos suspensos até 3 de janeiro após o temporal de 24/12; atendimento foi transferido para o ESF Alberto João Miguel, na Vila São João",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Saúde", "categoria_key": "saude",
 "imagem_credito": "Imagem ilustrativa",
 "img_alt": "Fachada de unidade de saúde da família com placa ESF, rampa de acesso e pacientes aguardando na entrada em dia de sol",
 "fonte_nome": "Secretaria Municipal de Saúde e Prefeitura de Torres",
 "fontes": [
  {"titulo": "Secretaria Municipal de Saúde de Torres — ESF Rio Verde com atendimentos suspensos até 3 de janeiro, 28/12/2026", "slug_curto": "TORRES2026-07"},
  {"titulo": "Prefeitura de Torres — unidades de atendimento em saúde, endereços e horários dos ESFs", "slug_curto": "TORRES2026-08"},
 ],
 "corpo": corpo,
}
texto_audio = art["titulo"] + ". " + " ".join(corpo[1:])
texto_audio = (texto_audio.replace("(ESF)", "(E S F)").replace("ESF", "E S F")
 .replace("(51) 3626-9150", "cinquenta e um, três seis dois seis, nove um cinco zero")
 .replace("ramais 445 e 446", "ramais quatro quatro cinco e quatro quatro seis")
 .replace("1375", "mil trezentos e setenta e cinco"))
audio(art["audio"], texto_audio, VOZ_SAUDE)
dados.insert(1, art)
print("topo:", [(d["ordem"], d["slug"]) for d in dados[:5]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")

# página BR-101 atualizada
pagina = gp.render_artigo(art_b, dados)
ancora = "<p>Quem vai pegar a estrada"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🛣️ BR-101 Sul — balanço de Natal e Ano Novo", [
   ("887.076 passagens", "Entre 23 e 27/12 nas praças de pedágio; 348 atendimentos"),
   ("Sem vítimas fatais", "No trecho Paulo Lopes–Passo de Torres durante a operação de Natal"),
   ("Domingo (27): 207.009", "Dia de maior movimento; quarta (23) teve 201.535 e sábado (26), 195.789"),
   ("Ano Novo: +1 milhão", "De 30/12 a 04/01; picos em 31/12, 01/01 e 03/01, com cerca de 221 mil só no dia 3"),
   ("⏰ Melhores horários", "Antes das 7h ou após as 20h; no dia 31, antes das 12h. Auxílio 24h: 0800 255 5550"),
 ]) + ancora, 1)
travas(pagina, SLUG_B)
assert "BR1012026-04" in pagina and "às 15h00" in pagina
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-28T15:00:00-03:00"', pagina, count=1)
(BASE / "noticias" / f"{SLUG_B}.html").write_text(pagina, encoding="utf-8")
print("pagina br101", len(pagina))

# página ESF nova
pagina = gp.render_artigo(art, dados)
ancora = "<p>Os atendimentos do ESF Rio Verde"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🏥 ESF Rio Verde suspenso — onde buscar atendimento", [
   ("Até 3 de janeiro", "Suspensão temporária após o temporal de 24/12; manutenção em andamento"),
   ("ESF Alberto João Miguel", "Vila São João, Rua Padre Réus, 1375 — acolhimento normal dos pacientes do Rio Verde"),
   ("Horários regulares", "Seg, ter e qui 8h–12h e 13h–17h; qua 8h–12h e 15h–20h; sex 8h–16h"),
   ("☎️ (51) 3626-9150", "Ramais 445 e 446. Atendimento gratuito pelo SUS"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina esf", len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T15:00:00-03:00</news:publication_date>\n"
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
for a in [art_b, art]:
    mp3 = BASE / "audios" / a["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[a["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{a['audio']}"}
    print("home-audio", a["slug"], ha[a["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
