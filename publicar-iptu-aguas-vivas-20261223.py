#!/usr/bin/env python3
"""Publica IPTU 2027 Gaivota (notícia seca, sem percentuais — ordem Maikon
23/12/2026) e águas-vivas (Franco) em 23/12/2026."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ML = Path.home() / "workspace/user/media_library"

def audio(mp3nome, voz, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:160]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0b3d5c,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(8,80,110,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=120000):
    if destino.exists(): return
    for q in (80, 74, 68, 62, 56, 50, 44, 38):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa(slug, src_path, foco_y=0.5):
    src = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    w, h = src.size; alvo = int(w * 9 / 16)
    topo = max(0, min(h - alvo, int((h - alvo) * foco_y))) if h > alvo else 0
    im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675)) if h >= alvo else \
        src.crop((0, 0, int(h * 16 / 9), h)).resize((1200, 675))
    salvar_webp(im, BASE / "images" / f"{slug}-20261223.webp")
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists():
        im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
    print("og", slug, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)

# ---------- MATÉRIA 1: IPTU ----------
S1 = "balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"
assert not any(d["slug"] == S1 for d in dados)
capa(S1, Path("/tmp/gaivota-passarela-noite.webp"), foco_y=0.75)
corpo1 = [
 "A Prefeitura de Balneário Gaivota definiu o calendário fiscal do IPTU 2027. A cobrança começa em 1º de janeiro de 2027 pelo site oficial do município, e o atendimento presencial no setor de Tributos abre em 4 de janeiro.",
 "Quem pagar em cota única terá desconto, com condições previstas na Lei nº 1.158/2021 e prazos escalonados nos primeiros meses do ano. Também há opção de parcelamento, conforme o valor do imposto. Os percentuais e prazos completos estão no calendário fiscal publicado pela Prefeitura, estabelecido pelo Decreto nº 094/2026, de 7 de dezembro de 2026.",
 "A guia pode ser paga nas agências credenciadas indicadas no próprio boleto, incluindo a agência lotérica do município. O atendimento presencial é na Prefeitura, na Avenida Guanabara, 452, bairro Turimar. Informações pelos telefones (48) 3583-1408 e (48) 3583-1443.",
 "Redação Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art1 = {
 "slug": S1, "data": "2026-12-23", "hora": "11:50",
 "titulo": "Balneário Gaivota define calendário do IPTU 2027; cobrança começa em 1º de janeiro, com desconto na cota única",
 "subtitulo": "Guia sai pelo site oficial da Prefeitura a partir de 1º de janeiro e o atendimento presencial no setor de Tributos abre no dia 4; cota única terá desconto, com prazos escalonados",
 "resumo": "IPTU 2027 de Balneário Gaivota: cobrança começa em 1º de janeiro pelo site da Prefeitura, atendimento presencial a partir do dia 4 e desconto para pagamento em cota única",
 "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "imagem": S1 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Passarela Central de Balneário Gaivota ao entardecer, com a gaivota gigante iluminada. Foto: Balneário Imóveis/Divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Passarela Central de Balneário Gaivota iluminada ao entardecer, com a escultura da gaivota gigante e letreiro de boas-vindas",
 "fonte_nome": "Prefeitura de Balneário Gaivota (Decreto nº 094/2026, Calendário Fiscal 2027)",
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Serviço · Balneário Gaivota · 23/12, 11:50",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S1 + ".mp3", "corpo": corpo1, "ordem": ordem_max + 1,
}
audio(art1["audio"], "avocado_v2:vdc_5723_pt_br_2324b424",
      art1["titulo"] + ". " + " ".join(corpo1).replace("(48) 3583-1408", "48, 3583, 1408").replace("(48) 3583-1443", "48, 3583, 1443"))

# ---------- MATÉRIA 2: ÁGUAS-VIVAS ----------
S2 = "balneario-gaivota-calor-alerta-aguas-vivas-praias-bombeiros-orientacao"
assert not any(d["slug"] == S2 for d in dados)
capa(S2, ML / "image/cc/ccf1f987c88efce06e52b11fda139f3747a1a1820789cecdd50411406bf1a8de.jpg", foco_y=0.55)
corpo2 = [
 "Com a chegada do verão e as altas temperaturas registradas no Extremo Sul catarinense, aumenta a preocupação de moradores e turistas com a possível presença de águas-vivas nas praias de Balneário Gaivota e região.",
 "Embora o calor seja associado à maior movimentação desses animais no litoral, especialistas explicam que a temperatura, isoladamente, não determina o aparecimento das águas-vivas. As correntes marítimas e a direção dos ventos exercem influência importante no deslocamento desses organismos até a faixa de areia.",
 "Em Santa Catarina, uma das espécies mais comuns é a chamada água-viva-relógio (Olindias sambaquiensis), praticamente transparente e, por isso, difícil de identificar dentro da água. Ela costuma permanecer na zona de arrebentação e pode ser transportada em direção à praia pelo vento sul. Quando esse vento persiste por um ou dois dias, aumenta a possibilidade de contato com os banhistas.",
 "Outra espécie que merece atenção é a caravela-portuguesa (Physalia physalis). Menos frequente, mas potencialmente mais perigosa, pode ser identificada pelo flutuador de coloração azul intensa. Sua chegada ao litoral catarinense está associada principalmente aos ventos de leste, e sua ocorrência é mais comum nos meses de dezembro e janeiro.",
 "Há previsão para Balneário Gaivota? Até o momento, não há indicação de um alerta específico de chegada de águas-vivas para Balneário Gaivota. Portanto, não é possível afirmar que o calor registrado na região represente, por si só, uma previsão de ocorrência desses animais.",
 "A orientação é que os banhistas acompanhem as condições do mar, observem as bandeiras nos postos de guarda-vidas e consultem os avisos do Corpo de Bombeiros Militar de Santa Catarina (CBMSC).",
 "O que fazer em caso de contato? Ao perceber a presença de águas-vivas ou sentir ardência durante o banho, a recomendação é sair imediatamente do mar e procurar um posto de guarda-vidas. Em caso de contato com a pele: não esfregue a região atingida; não utilize água doce nem urina; lave o local com água do mar; e procure um posto de guarda-vidas para receber orientação e, quando indicado, aplicação de vinagre.",
 "A presença de águas-vivas é indicada pela bandeira lilás nos postos de salvamento. O aplicativo CBMSC Cidadão também permite consultar informações sobre as condições das praias e a sinalização.",
 "A recomendação é simples: aproveitar o verão, mas sem descuidar da segurança. Em caso de dúvida, procure sempre os guarda-vidas antes de entrar no mar.",
 "Por Franco Vasconcellos e Souza — Portal LivreSom, com informações do Corpo de Bombeiros Militar de Santa Catarina (CBMSC). Narração: repórter do Portal LivreSom."]
art2 = {
 "slug": S2, "data": "2026-12-23", "hora": "11:55",
 "titulo": "Calor intenso acende alerta para possível presença de águas-vivas nas praias de Balneário Gaivota",
 "subtitulo": "Correntes marítimas e direção dos ventos influenciam a chegada dos animais à costa; Bombeiros orientam banhistas a observar a sinalização antes de entrar no mar",
 "resumo": "Sem alerta específico para Balneário Gaivota até o momento, Bombeiros orientam banhistas sobre águas-vivas, bandeira lilás e o que fazer em caso de contato",
 "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Saúde", "categoria_key": "saude",
 "imagem": S2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Águas-vivas na faixa de areia em praia do litoral sul catarinense. Foto: Divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Águas-vivas translúcidas sobre a areia molhada da praia, com o mar ao fundo em dia de sol",
 "fonte_nome": "Franco Vasconcellos e Souza; Corpo de Bombeiros Militar de Santa Catarina (CBMSC)",
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Saúde · Balneário Gaivota · 23/12, 11:55",
 "autor": "Franco Vasconcellos e Souza", "autor_url": "/franco.html",
 "autor_foto": "/franco-vasconcellos-colunista-20261215-480.webp",
 "audio": S2 + ".mp3", "corpo": corpo2, "ordem": ordem_max + 2,
}
audio(art2["audio"], "avocado_v2:qvd_03311", art2["titulo"] + ". " + " ".join(corpo2))

dados[1:1] = [art2, art1]  # mais recente primeiro, após Alpha fixada

cards1 = cards("🧾 IPTU 2027 — o essencial", [
 ("💻 1º de janeiro", "Cobrança começa pelo site oficial da Prefeitura"),
 ("🏛️ 4 de janeiro", "Atendimento presencial abre no setor de Tributos"),
 ("🎟️ Cota única", "Terá desconto, com prazos escalonados nos primeiros meses"),
 ("📍 Onde resolver", "Av. Guanabara, 452, Turimar · (48) 3583-1408 / 3583-1443"),
])
cards2 = cards("🪼 Águas-vivas — o essencial", [
 ("⚠️ Alerta pra Gaivota?", "Nenhum alerta específico até o momento, segundo os Bombeiros"),
 ("🪼 Espécies", "Água-viva-relógio (transparente) e caravela-portuguesa (azul)"),
 ("🚩 Bandeira lilás", "Indica presença de águas-vivas no posto de salvamento"),
 ("🆘 Em caso de contato", "Sair do mar, não esfregar, lavar com água do mar e procurar o guarda-vidas"),
])
for art, t_cards, ancora in ((art1, cards1, "<p>A Prefeitura de Balneário Gaivota definiu"),
                            (art2, cards2, "<p>Com a chegada do verão")):
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
    travas(pagina)
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

# sitemaps
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art in (art1, art2):
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>")
    if u not in sn:
        entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
         "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
         "      </news:publication>\n"
         f"      <news:publication_date>2026-12-23T{art['hora']}:00-03:00</news:publication_date>\n"
         f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
         f"      <news:keywords>Balneário Gaivota, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
        idx = sn.find("  <url>"); assert idx > 0
        sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
