#!/usr/bin/env python3
"""Edição das 12h de segunda, 21/12/2026 — Sombrio (558) + Praia Grande (560) novas; tempo (559), Natal Torres (561) e Camerata (563) atualizadas."""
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
    im = Image.open(src).convert("RGB")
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

# ---------- SOMBRIO (nova, item 558) ----------
SOM = "sombrio-6300-cnpjs-ativos-movimentacao-economica-1184-bilhao-balanco-2026"
assert SOM not in {d["slug"] for d in dados}
capa(SOM, Path.home() / "workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-9c641389-cb49-4f2c-af41-1b989af33e1b.webp")
CORPO_SOM = [
 "Sombrio tem aproximadamente 6.300 CNPJs ativos, 60% deles microempreendedores individuais, e a movimentação econômica do município passou de R$ 1,024 bilhão em 2024 para R$ 1,184 bilhão em 2025, crescimento de 15,57%. Os números foram apresentados nesta segunda-feira (21) no balanço de 2026 da Secretaria Municipal de Indústria, Comércio e Turismo, comandada pelo secretário Vitorio Gamba.",
 "Entre as ações do ano, a secretaria destacou o mapeamento das potencialidades econômicas de Sombrio em parceria com a Unesc e a resolução dos trâmites documentais para a ampliação da área industrial do município. Na qualificação profissional, foram realizadas quatro turmas de solda elétrica, duas de manipulação de alimentos e duas de turismo rural, estas com a Assistência Social e o Senar, além da formatura de 24 alunas em costura industrial, em parceria com o IFSC.",
 "O balanço também apresentou o projeto Inclusão Produtiva, que vai qualificar 200 pessoas, sustentado pela premiação de R$ 1 milhão recebida pela área social do município. Os dados foram divulgados na mesma manhã em que a Prefeitura fez a coletiva e a transmissão ao vivo do balanço da gestão 2026, com a prefeita Gislaine Cunha e os secretários municipais.",
 "Serviço — onde: Sombrio, Secretaria Municipal de Indústria, Comércio e Turismo. Quando: balanço de 2026 divulgado nesta segunda-feira, 21 de dezembro de 2026. Como afeta o morador: cursos de qualificação profissional, área industrial em ampliação e projeto de inclusão produtiva para 200 pessoas. O Portal LivreSom atualizará esta matéria assim que a Prefeitura divulgar os demais números apresentados na coletiva.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom.",
]
art_som = {
 "slug": SOM,
 "titulo": "Sombrio fecha 2026 com cerca de 6.300 CNPJs ativos e movimentação econômica de R$ 1,184 bilhão",
 "subtitulo": "Balanço da Indústria, Comércio e Turismo aponta crescimento de 15,57% na movimentação econômica, área industrial em ampliação e cursos de qualificação",
 "resumo": "Sombrio tem cerca de 6.300 CNPJs ativos e movimentação econômica de R$ 1,184 bilhão em 2025, segundo o balanço de 2026 da Prefeitura divulgado nesta segunda (21)",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Economia", "categoria_key": "economia",
 "data": "2026-12-21", "hora": "12:00",
 "imagem": SOM + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Rua comercial movimentada de cidade do sul do Brasil, com lojas abertas, pedestres e prédio público ao fundo em manhã ensolarada",
 "fonte_nome": "Prefeitura de Sombrio, Secretaria Municipal de Indústria, Comércio e Turismo (balanço de 2026, 21/12/2026)",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": ordem_max + 2,
 "label": "Economia · Sombrio · 21/12, 12:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SOM + ".mp3", "corpo": CORPO_SOM,
}
audio(SOM + ".mp3", PADRAO, art_som["titulo"] + ". " + " ".join(CORPO_SOM))

# ---------- PRAIA GRANDE (nova, item 560) ----------
PRA = "praia-grande-motorhomes-balneario-bira-lei-2728-pernoite-regras"
assert PRA not in {d["slug"] for d in dados}
capa(PRA, Path.home() / "workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-7dce93ca-02d3-4dd6-ad45-97ec848aa06b.webp")
CORPO_PRA = [
 "⏳ Validade deste serviço: Lei Municipal nº 2.728/2026 em vigor desde 16/12/2026; preço público de R$ 50 por diária a partir de março de 2027 (Prefeitura de Praia Grande). Depois disso, confira a atualização mais recente.",
 "Quem viaja de motorhome já pode estacionar e pernoitar no Balneário Bira, em Praia Grande. A Lei Municipal nº 2.728, sancionada pelo prefeito Elisandro Pereira Machado, o Fanica, em 16 de dezembro, autoriza a permanência de motorhomes e veículos adaptados no local. O Decreto nº 060/2026 revogou o decreto anterior, que proibia motorhomes e barracas na área.",
 "A capacidade máxima é de 20 motorhomes, em área demarcada e sinalizada, com cadastro prévio. Cada veículo pode ficar até sete noites consecutivas, com intervalo mínimo de sete dias para uma nova autorização — moradia permanente não é permitida. A partir de março de 2027, será cobrado preço público de R$ 50 por diária e por veículo, com isenção para moradores de Praia Grande mediante comprovação de residência. Pedestres, áreas de lazer, churrasqueiras e o estacionamento de veículos comuns, das 7h às 19h, seguem gratuitos.",
 "Entre as regras de convivência estão estrutura sanitária própria com destinação correta de efluentes, silêncio das 22h às 8h e a proibição de barracas, de fogueiras fora dos locais autorizados e de som externo que prejudique o sossego. O secretário municipal de Turismo é Henrique Maciel.",
 "Serviço — onde: Balneário Bira, em Praia Grande. Quando: pernoite autorizado desde 16 de dezembro de 2026; cobrança de R$ 50 por diária a partir de março de 2027. Quanto custa: R$ 50 por diária e por veículo a partir de março de 2027, com isenção para moradores de Praia Grande; acesso de pedestres e estacionamento comum gratuitos das 7h às 19h. Como o visitante acessa: com cadastro prévio na Secretaria Municipal de Turismo — o Portal LivreSom atualizará esta matéria assim que a Prefeitura confirmar como o cadastro será feito.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Lei Municipal nº 2.728/2026 e do Decreto nº 060/2026, publicados no Diário Oficial dos Municípios de Santa Catarina, e do Jarbas Vieira. Narração: repórter do Portal LivreSom.",
]
art_pra = {
 "slug": PRA,
 "titulo": "Praia Grande autoriza pernoite de motorhomes no Balneário Bira; veja regras, vagas e preço",
 "subtitulo": "Lei nº 2.728/2026 permite até 20 motorhomes por até sete noites; a partir de março de 2027, diária de R$ 50, com isenção para moradores",
 "resumo": "Balneário Bira, em Praia Grande, está autorizado a receber motorhomes para estacionamento e pernoite pela Lei nº 2.728/2026; veja vagas, regras e preço",
 "cidade": "Praia Grande", "cidade_key": "praia-grande", "cidades_keys": ["praia-grande"],
 "categoria": "Turismo", "categoria_key": "turismo",
 "data": "2026-12-21", "hora": "12:00",
 "imagem": PRA + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Motorhomes estacionados em área gramada à beira de rio de águas claras, com famílias em área de lazer e morros verdes ao fundo",
 "fonte_nome": "Lei Municipal nº 2.728/2026 e Decreto nº 060/2026, Diário Oficial dos Municípios/SC; Jarbas Vieira",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": ordem_max + 1,
 "label": "Turismo · Praia Grande · 21/12, 12:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": PRA + ".mp3", "corpo": CORPO_PRA,
}
audio(PRA + ".mp3", PADRAO, art_pra["titulo"] + ". " + " ".join(CORPO_PRA[1:]))

dados = [dados[0], art_som, art_pra] + dados[1:]

def publicar_nova(art, cards, marcador):
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1
    assert marcador in pagina
    pagina = pagina.replace(f"<p>{marcador}", cards + f"<p>{marcador}", 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261221.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261221-og.jpg")
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

cards_som = (CARDS_CSS + '<h2 class="pl-servico-titulo">📊 Sombrio em números — balanço 2026</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🏢 6.300 CNPJs</b><span>Empresas ativas em Sombrio, 60% microempreendedores individuais</span></div>'
 '<div class="pl-servico-card"><b>💰 R$ 1,184 bilhão</b><span>Movimentação econômica em 2025, alta de 15,57% sobre 2024</span></div>'
 '<div class="pl-servico-card"><b>🏭 Área industrial</b><span>Trâmites resolvidos para a ampliação</span></div>'
 '<div class="pl-servico-card"><b>🎓 Qualificação</b><span>Solda elétrica, manipulação de alimentos, turismo rural e costura industrial</span></div>'
 '<div class="pl-servico-card"><b>🤝 Inclusão Produtiva</b><span>Projeto para qualificar 200 pessoas, com premiação social de R$ 1 milhão</span></div>'
 '</div>')
publicar_nova(art_som, cards_som, "Entre as ações do ano")

cards_pra = (CARDS_CSS + '<h2 class="pl-servico-titulo">🚐 Motorhomes no Balneário Bira — o que muda</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>📍 Balneário Bira</b><span>Área demarcada e sinalizada, com cadastro prévio</span></div>'
 '<div class="pl-servico-card"><b>🚐 20 vagas</b><span>Capacidade máxima de motorhomes, até 7 noites seguidas</span></div>'
 '<div class="pl-servico-card"><b>💰 R$ 50/diária</b><span>A partir de março de 2027; morador de Praia Grande é isento</span></div>'
 '<div class="pl-servico-card"><b>🌙 Silêncio</b><span>Das 22h às 8h; sem barracas nem fogueiras fora dos locais autorizados</span></div>'
 '<div class="pl-servico-card"><b>🆓 Gratuito</b><span>Pedestres, lazer, churrasqueiras e carros comuns das 7h às 19h</span></div>'
 '</div>')
publicar_nova(art_pra, cards_pra, "A capacidade máxima é de 20 motorhomes")

# sitemaps das novas
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, kw in [(art_som, "Sombrio, Economia"), (art_pra, "Praia Grande, Turismo")]:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-21T12:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{kw}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")

# ---------- atualizações na mesma URL ----------
def atualizar(slug, novo_titulo, novo_sub, novo_resumo, upd, cards, ancora, mp3_novo, mp3_antigo, voz, fonte=None):
    pag = (BASE / "noticias" / f"{slug}.html").read_text(encoding="utf-8")
    assert "Atualização — 21/12/2026 hr12:00" not in pag
    assert ancora in pag, slug
    pag = pag.replace(ancora, cards + f"<p>{upd}</p>\n        " + ancora, 1)
    pag = pag.replace("/audios/" + mp3_antigo, "/audios/" + mp3_novo)
    assert pag.count('name="portal:audio"') == 1
    for r in dados:
        if r["slug"] == slug:
            velho = r["titulo"]
            pag = pag.replace(H.escape(velho), H.escape(novo_titulo)).replace(velho, novo_titulo)
            r["titulo"] = novo_titulo; r["subtitulo"] = novo_sub; r["resumo"] = novo_resumo
            r["audio"] = mp3_novo
            if fonte: r["fonte_nome"] = fonte
            r["fonte_url"] = ""
            corpo = r.get("corpo") or []
            if corpo and corpo[0].startswith("⏳"):
                r["corpo"] = [corpo[0], upd] + corpo[1:]
            else:
                r["corpo"] = [upd] + corpo
    (BASE / "noticias" / f"{slug}.html").write_text(pag, encoding="utf-8")
    audio(mp3_novo, voz, novo_titulo + ". " + upd + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
    print("atualizada", slug)

TEMPO = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
upd_tempo = ("Atualização — 21/12/2026 hr12:00: o INMET colocou Sombrio, Balneário Gaivota e todos os municípios da AMESC em aviso laranja, "
 "o nível de perigo, de tempestade para esta terça-feira (22), válido até as 23h59. O aviso, publicado no domingo (20) às 21h, cobre 831 municípios "
 "de Santa Catarina, Rio Grande do Sul, Paraná e Mato Grosso do Sul — na lista nominal estão Araranguá, Balneário Arroio do Silva, Balneário Gaivota, "
 "Criciúma, Ermo, Jacinto Machado, Maracajá, Meleiro, Morro Grande, Passo de Torres, Praia Grande, Santa Rosa do Sul, São João do Sul, Sombrio, "
 "Timbé do Sul, Turvo e Torres, no Rio Grande do Sul. Os riscos potenciais são chuva de 30 a 60 milímetros por hora, ou 50 a 100 milímetros no dia, "
 "ventos intensos de 60 a 100 quilômetros por hora e queda de granizo, com risco de corte de energia elétrica, queda de árvores e alagamentos. "
 "Para a semana do Natal, a MetSul Meteorologia, na previsão semanal divulgada nesta segunda-feira (21) pela meteorologista Estael Sias, indica "
 "pancadas típicas de verão todas as tardes em Santa Catarina, com calor intenso no Sul do Brasil e temporais mais fortes no Rio Grande do Sul a "
 "partir de quarta-feira (23). A Defesa Civil de Santa Catarina segue prevendo máximas de até 35 graus no Litoral Sul na terça e acima de 35 graus "
 "na quarta e na quinta-feira. Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: aviso laranja do INMET válido na terça-feira, "
 "22 de dezembro de 2026, até as 23h59. Como se proteger: em rajadas de vento, não se abrigue debaixo de árvores nem estacione perto de torres de "
 "transmissão e placas; desligue aparelhos elétricos em caso de descargas frequentes. Em emergência, ligue 199, da Defesa Civil, ou 193, do Corpo "
 "de Bombeiros; para receber alertas por SMS, envie o CEP para 40199. O Portal LivreSom atualizará esta matéria com o novo boletim da Defesa Civil "
 "na manhã de terça-feira.")
cards_tempo = (CARDS_CSS + '<h2 class="pl-servico-titulo">🟠 Aviso laranja do INMET — terça-feira (22)</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🟠 Perigo</b><span>Aviso laranja de tempestade válido terça (22), até as 23h59</span></div>'
 '<div class="pl-servico-card"><b>🌧️ 30 a 60 mm/h</b><span>Chuva forte, podendo chegar a 50 a 100 mm no dia</span></div>'
 '<div class="pl-servico-card"><b>💨 60 a 100 km/h</b><span>Ventos intensos e possibilidade de granizo</span></div>'
 '<div class="pl-servico-card"><b>📍 Toda a AMESC</b><span>Os 17 municípios do recorte estão na lista do aviso</span></div>'
 '<div class="pl-servico-card"><b>📞 Emergência</b><span>199 Defesa Civil · 193 Bombeiros · alertas por SMS no 40199</span></div>'
 '</div>')
atualizar(TEMPO,
 "INMET coloca Sombrio, Balneário Gaivota e toda a AMESC em aviso laranja de tempestade nesta terça (22)",
 "Aviso de perigo vale até as 23h59 de terça, com chuva de 30 a 60 mm/h, ventos de 60 a 100 km/h e granizo; semana do Natal segue com calor acima de 35°C",
 "INMET emitiu aviso laranja de tempestade para terça-feira (22) cobrindo Sombrio, Balneário Gaivota e todos os municípios da AMESC, até as 23h59",
 upd_tempo, cards_tempo, "<p>Atualização — 21/12/2026 hr10:00",
 TEMPO + "-v13.mp3", TEMPO + "-v12.mp3", CLIMA,
 fonte="INMET, aviso de tempestade (perigo) de 20/12/2026; Defesa Civil de SC; MetSul Meteorologia")

TOR = "natal-torres-papai-noel-bairros-fim-de-semana-praia-paraiso-itapeva-vila-sao-joao"
upd_tor = ("Atualização — 21/12/2026 hr12:00: a Prefeitura de Torres divulgou a programação gratuita da reta final do Natal de Torres, de segunda (21) "
 "a quarta-feira (23), sempre a partir das 19h. Nesta segunda (21), na Orla Gastronômica, na Praça das Águas Dançantes, tem Coral Municipal de Capão "
 "da Canoa às 19h30, violino e piano com Rafael Fonseca às 20h e Gardelito às 21h. Na terça-feira (22), próximo à Guti-Guti, na Avenida José "
 "Bonifácio, o Papai Noel recebe as famílias às 19h, seguido de canto lírico com Marina Corso às 19h30, Banda Araise às 20h, dança com Simone "
 "Arruda Dutra às 20h45 e Gustah e Banda às 21h15. Na quarta-feira (23), na Praça Getúlio Vargas, a programação tem missa com o Padre Leonir às "
 "19h, Estúdio de Dança Juliane Borges às 20h, Vitrola Véia às 20h30 e Samba da Mini às 21h30. Serviço — onde: segunda na Orla Gastronômica, terça "
 "próximo à Guti-Guti, na Avenida José Bonifácio, e quarta na Praça Getúlio Vargas, em Torres. Quando: 21, 22 e 23 de dezembro de 2026, a partir "
 "das 19h. Quanto custa: gratuito, segundo a Prefeitura. Como participar: basta comparecer aos locais.")
cards_tor = (CARDS_CSS + '<h2 class="pl-servico-titulo">🎄 Natal de Torres — reta final gratuita</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🎶 Segunda (21) · 19h</b><span>Orla Gastronômica — Coral de Capão da Canoa, Rafael Fonseca e Gardelito</span></div>'
 '<div class="pl-servico-card"><b>🎅 Terça (22) · 19h</b><span>Próximo à Guti-Guti, Av. José Bonifácio — Papai Noel, Marina Corso, Banda Araise e Gustah e Banda</span></div>'
 '<div class="pl-servico-card"><b>⛪ Quarta (23) · 19h</b><span>Praça Getúlio Vargas — missa do Padre Leonir, dança, Vitrola Véia e Samba da Mini</span></div>'
 '<div class="pl-servico-card"><b>🆓 Gratuito</b><span>Programação aberta ao público, segundo a Prefeitura de Torres</span></div>'
 '</div>')
atualizar(TOR,
 "Natal de Torres: programação gratuita de segunda (21) a quarta (23) tem música, Papai Noel e missa; veja horários e locais",
 "Reta final do Natal de Torres passa pela Orla Gastronômica, pela Avenida José Bonifácio e pela Praça Getúlio Vargas, sempre a partir das 19h",
 "Prefeitura de Torres divulgou a programação gratuita do Natal de Torres de segunda (21) a quarta (23), com música, Papai Noel e missa, a partir das 19h",
 upd_tor, cards_tor, "<p>O Natal de Torres saiu do Centro",
 TOR + "-v2.mp3", TOR + ".mp3", PADRAO, fonte="Prefeitura de Torres (programação do Natal de Torres, 21/12/2026)")

CAM = "camerata-di-venezia-passo-de-torres-sabado-19-dezembro"
upd_cam = ("Atualização — 21/12/2026 hr12:00: o Papai Noel e a Mamãe Noel marcaram a noite de sábado (19) do Natal Iluminado de Passo de Torres, "
 "em programação com as crianças e as famílias do município. A parte musical da noite teve a Orquestra Juvenil de Violinos e Flautas da Escola Vila "
 "Nova e a Camerata di Venezia, com repertório de música clássica, trilhas de cinema e canções natalinas. As imagens e o balanço da noite foram "
 "divulgados pela Prefeitura de Passo de Torres nesta segunda-feira (21). A apresentação da Camerata, no Centro Municipal de Cultura, teve entrada "
 "gratuita, como anunciado na programação oficial do Natal Iluminado.")
cards_cam = (CARDS_CSS + '<h2 class="pl-servico-titulo">🎄 Natal Iluminado de Passo de Torres — sábado (19)</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🎅 Papai e Mamãe Noel</b><span>Programação com as crianças e as famílias</span></div>'
 '<div class="pl-servico-card"><b>🎻 Camerata di Venezia</b><span>Música clássica, trilhas de cinema e canções natalinas</span></div>'
 '<div class="pl-servico-card"><b>🎼 Escola Vila Nova</b><span>Orquestra Juvenil de Violinos e Flautas na mesma noite</span></div>'
 '<div class="pl-servico-card"><b>📍 Centro de Cultura</b><span>Apresentação com entrada gratuita</span></div>'
 '</div>')
atualizar(CAM,
 "Passo de Torres: Papai Noel e Camerata di Venezia marcam o Natal Iluminado de sábado (19)",
 "Noite teve Papai Noel e Mamãe Noel com as famílias, Orquestra Juvenil da Escola Vila Nova e a Camerata di Venezia, segundo a Prefeitura",
 "Prefeitura de Passo de Torres divulgou o desfecho da noite de sábado (19) do Natal Iluminado, com Papai Noel, Mamãe Noel e a Camerata di Venezia",
 upd_cam, cards_cam, "<p>Atualização — 18/12/2026 hr17:00",
 CAM + "-v4.mp3", CAM + "-v3.mp3", PADRAO, fonte="Prefeitura de Passo de Torres (Natal Iluminado, 21/12/2026)")

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
