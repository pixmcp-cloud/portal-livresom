#!/usr/bin/env python3
"""Edição 12h segunda 28/12/2026 — itens 899 e 900 da coleta das 11:21:
899 calor de quarta (30) e virada (Defesa Civil SC 362/2026, Epagri/Ciram,
Piter Scheuer via Sulinfoco, divergências atribuídas) e 900 feminicídios SC
(60 em 2026, Grupo ND confirmado na fonte aberta; Geovania de Sá).
898 (Maracajá, só Sulinfoco) segue em apuração, sem publicar."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageFilter
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_CLIMA = "avocado_v2:vdc_5723"
VOZ_SEGURANCA = "avocado_v2:vdc_5723_pt_br_2324b424"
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

def capa_1200x800(origem, slug, foco_y=0.5):
    capa = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
    if capa.exists() and og.exists():
        print("capa existe", slug); return
    im = Image.open(origem).convert("RGB")
    # recorta para 3:2 em torno do foco vertical, depois 1200x800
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
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

ARTIGOS = []

# ---------- 899: calor quarta + virada ----------
slug = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
corpo = [
 "Sombrio e Balneário Gaivota terão uma semana de calor forte, com o pico previsto para a quarta-feira (30), e a virada do ano deve ser de tempo seco na maior parte do tempo, sem descartar pancadas isoladas de chuva. É o que indicam, com números diferentes entre si, a Defesa Civil de Santa Catarina, a Epagri/Ciram e o meteorologista Piter Scheuer, em boletim divulgado pelo Sulinfoco nesta segunda-feira (28), às 11h02.",
 "⏳ Validade desta previsão: de segunda-feira (28) até o fim de semana da virada, conforme os boletins citados. Depois disso, considere encerrada e confira a atualização mais recente. Segue vigente o alerta amarelo de tempestade do INMET até as 23h59 de terça-feira (29).",
 "Nesta segunda (28), segundo a previsão nº 362/2026 da Defesa Civil, divulgada às 5h, o sol aparece entre nuvens e há chance de temporais isolados à tarde, com máximas de 24 a 28 graus na maior parte do estado. Na terça (29), o céu fica com muitas nuvens, a chuva pode vir a qualquer momento e os temporais ganham força à tarde e à noite, com risco moderado a pontualmente alto; no Litoral, as máximas ficam entre 28 e 32 graus.",
 "Na quarta (30) vem o calor mais forte: a Defesa Civil prevê vento norte e máximas acima de 30 graus em todas as regiões, com temporais isolados à tarde e à noite diante da aproximação de uma frente fria. A Epagri/Ciram, na previsão de cinco dias divulgada no domingo (27), aponta sol e muito calor na quarta, com máximas de 32 a 39 graus no estado. Já Piter Scheuer indica que, no sul catarinense, a temperatura pode chegar a 40 graus na quarta, com temporais entre o fim da tarde e o início da noite. Ou seja: os três boletins concordam no calor forte, mas o teto exato varia conforme a fonte.",
 "Para a quinta (31), dia da virada, a Epagri/Ciram prevê muitas nuvens e pancadas com temporais isolados, com melhora no fim do dia a partir da divisa com o Rio Grande do Sul e máximas de 33 a 40 graus no estado. Piter Scheuer aponta predomínio de tempo seco na virada, sem descartar pancadas isoladas, e aumento da probabilidade de chuva no fim de semana na região.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: calor mais forte na quarta (30), virada na quinta (31) e chuva aumentando no fim de semana. Como se proteger: beber água com frequência, evitar o sol forte do meio do dia, usar protetor solar e atenção redobrada com crianças e idosos; em temporais, não ficar embaixo de árvores nem perto de estruturas metálicas. Para receber alertas da Defesa Civil por SMS, envie o CEP para 40199. Emergências: Defesa Civil 199 e Bombeiros 193.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, da Epagri/Ciram e de Piter Scheuer, via Sulinfoco. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_CLIMA, "foto": "/tmp/ed1200/gaivota2.webp", "foco_y": 0.45,
 "ancora": "<p>Sombrio e Balneário Gaivota terão",
 "cards": ("🌡️ Calor e virada — Sombrio e Balneário Gaivota", [
   ("Quarta (30): até 39°C", "Epagri/Ciram prevê máximas de 32 a 39 graus; Piter Scheuer indica até 40 no sul"),
   ("Terça (29)", "Muitas nuvens, chuva a qualquer momento e temporais à tarde e à noite"),
   ("Virada (31)", "Predomínio de tempo seco, sem descartar pancadas isoladas"),
   ("⚠️ Alerta amarelo", "INMET: tempestade até as 23h59 de terça (29); SMS com o CEP para 40199"),
 ]),
 "audio_extra": {"40199": "quatro zero um nove nove", "199": "um nove nove", "193": "um nove três"},
 "titulo": "Sombrio e Balneário Gaivota: calor de até 39°C na quarta (30) e como fica o tempo na virada do ano",
 "subtitulo": "Defesa Civil, Epagri/Ciram e Piter Scheuer concordam no calor forte de quarta, com tetos diferentes; virada deve ser de tempo seco predominante, com pancadas isoladas",
 "resumo": "Calor forte na quarta (30) em Sombrio e Balneário Gaivota, com máximas de até 39°C pela Epagri/Ciram; virada do ano com tempo seco predominante e pancadas isoladas",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Clima", "categoria_key": "clima",
 "imagem_credito": "Praia de Balneário Gaivota em dia de sol e calor. Foto: Asset Imobiliária/divulgação",
 "img_alt": "Praia de Balneário Gaivota lotada de guarda-sóis coloridos e banhistas em dia de sol forte e céu azul",
 "fonte_nome": "Defesa Civil de Santa Catarina, Epagri/Ciram e Piter Scheuer, via Sulinfoco",
 "fontes": [
  {"titulo": "Defesa Civil SC — previsão para os próximos 5 dias nº 362/2026, de 28/12", "slug_curto": "TEMPO2026-31"},
  {"titulo": "Epagri/Ciram — previsão do tempo para 5 dias, de 27/12", "slug_curto": "TEMPO2026-32"},
  {"titulo": "Sulinfoco — boletim de Piter Scheuer: calor de até 40°C na quarta no sul de SC", "slug_curto": "TEMPO2026-33"},
 ],
 "corpo": corpo,
})

# ---------- 900: feminicídios SC ----------
slug = "santa-catarina-60-feminicidios-2026-como-denunciar-violencia-mulher"
corpo = [
 "Santa Catarina chegou a 60 feminicídios em 2026, segundo o levantamento SC Contra o Feminicídio, do Grupo ND, que acompanha e mapeia os casos no estado. O número já supera todo o ano de 2025, quando 52 mulheres foram vítimas do crime — uma alta de 15,4%. A marca foi repercutida nesta segunda-feira (28), às 11h10, pela deputada federal Geovania de Sá, de Araranguá.",
 "Quatro das mortes ocorreram no dia de Natal, 25 de dezembro, em Faxinal dos Guedes e Arvoredo, no Oeste, em Joinville, no Norte, e em Biguaçu, na Grande Florianópolis, segundo o levantamento. Em 86% dos casos deste ano, os suspeitos são companheiros ou ex-companheiros das vítimas, e nove das 60 mulheres tinham medida protetiva vigente contra os ex-companheiros.",
 "Na divisão por regiões, o Oeste lidera com 18 vítimas, 30% do total, e o Sul aparece em segundo, com 11 casos — região que inclui a AMESC. O levantamento também aponta que pelo menos 85 crianças e adolescentes ficaram órfãos em 47 dos 60 casos analisados.",
 "Ao repercutir os números, Geovania de Sá lembrou a Lei nº 13.882/2019, de autoria dela, que garante prioridade de matrícula em creches e escolas aos filhos de mulheres vítimas de violência doméstica, e reforçou os canais de denúncia. A deputada é da região: representa Araranguá e o sul catarinense em Brasília.",
 "Serviço — onde: todo o estado, incluindo Sombrio, Balneário Gaivota e a AMESC. Quando: canais permanentes, 24 horas. Como pedir ajuda: Ligue 180, Central de Atendimento à Mulher, gratuita e sigilosa; em emergência, Polícia Militar pelo 190; denúncias também pelo Disque-Denúncia 181 e registro de boletim de ocorrência nas delegacias ou na Delegacia Virtual da Polícia Civil. Quem presenciar violência contra uma mulher também pode denunciar — não é preciso ser a vítima.",
 "Por Maikon Cristian — Portal LivreSom, com informações do levantamento SC Contra o Feminicídio, do Grupo ND, e da deputada Geovania de Sá. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_SEGURANCA, "foto": "/tmp/ed1200/marcha.webp", "foco_y": 0.45,
 "ancora": "<p>Santa Catarina chegou a 60 feminicídios",
 "cards": ("🟣 Feminicídios em Santa Catarina — os números", [
   ("60 em 2026", "Levantamento SC Contra o Feminicídio, do Grupo ND"),
   ("52 em todo 2025", "Alta de 15,4% já antes do fim do ano"),
   ("Sul: 11 casos", "Segunda região com mais vítimas; Oeste lidera com 18"),
   ("📞 Ligue 180", "Central da Mulher, gratuita e 24 horas; emergência 190"),
 ]),
 "audio_extra": {"13.882/2019": "treze mil, oitocentos e oitenta e dois, de dois mil e dezenove",
                 "Ligue 180": "Ligue um oito zero", "190": "um nove zero", "181": "um oito um"},
 "titulo": "Santa Catarina registra 60 feminicídios em 2026; saiba como denunciar violência contra a mulher",
 "subtitulo": "Levantamento do Grupo ND mostra alta sobre os 52 casos de todo 2025, com 11 vítimas no Sul e 4 mortes no Natal; deputada Geovania de Sá, de Araranguá, repercutiu a marca",
 "resumo": "SC chegou a 60 feminicídios em 2026, segundo o Grupo ND, acima dos 52 de todo 2025; veja os números por região e os canais de denúncia, como o Ligue 180",
 "cidade": "Santa Catarina", "cidade_key": "regiao", "cidades_keys": ["ararangua"],
 "categoria": "Segurança", "categoria_key": "seguranca",
 "imagem_credito": "Ato contra a violência às mulheres em Florianópolis, em março de 2026. Foto: Conecta SC/divulgação",
 "img_alt": "Mulheres em ato de rua segurando faixa roxa com os dizeres basta de violência contra as mulheres",
 "fonte_nome": "Levantamento SC Contra o Feminicídio, do Grupo ND, e deputada Geovania de Sá",
 "fontes": [
  {"titulo": "Grupo ND/ND Mais — SC Contra o Feminicídio: 60 vítimas em 2026", "slug_curto": "FEMINICIDIO2026-01"},
  {"titulo": "Deputada Geovania de Sá — repercussão dos 60 feminicídios e Lei 13.882/2019", "slug_curto": "FEMINICIDIO2026-02"},
 ],
 "corpo": corpo,
})

novos = []
for i, a in enumerate(ARTIGOS):
    slug = a.pop("slug"); voz = a.pop("voz"); foto = a.pop("foto"); foco = a.pop("foco_y")
    ancora = a.pop("ancora"); card = a.pop("cards"); extra = a.pop("audio_extra")
    assert slug not in slugs, slug
    capa_1200x800(foto, slug, foco)
    art = {
     "slug": slug,
     "data": "2026-12-28", "hora": "12:00",
     "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
     "imagem_tipo": "foto", "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + (len(ARTIGOS) - i),
     "label": f"{a['categoria']} · {a['cidade']} · 28/12, 12:00", "data_cat": "", "data_city": "",
     **autor, "audio": slug + ".mp3",
     **a,
    }
    texto_audio = art["titulo"] + ". " + " ".join(art["corpo"])
    for k, v in extra.items():
        texto_audio = texto_audio.replace(k, v)
    audio(art["audio"], texto_audio, voz)
    novos.append((art, ancora, card))

for art, _, _ in reversed(novos):
    dados.insert(1, art)
print("topo:", [d["slug"] for d in dados[:7]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, ancora, card in novos:
    slug = art["slug"]
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, slug
    pagina = pagina.replace(ancora, cards(*card) + ancora, 1)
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
     "      </news:publication>\n      <news:publication_date>2026-12-28T12:00:00-03:00</news:publication_date>\n"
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
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])

idx_html = (BASE / "index.html").read_text(encoding="utf-8")
novo = re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/2026\.", "Conteúdo atualizado em 28/12/2026.", idx_html, count=1)
assert novo != idx_html or "Conteúdo atualizado em 28/12/2026." in idx_html
(BASE / "index.html").write_text(novo, encoding="utf-8")
print("rodape index 28/12/2026")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art, _, _ in novos:
    slug = art["slug"]; mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
