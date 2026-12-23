#!/usr/bin/env python3
"""Edição 11h quarta 23/12/2026 — itens 700-702 da coleta 10:21 verificados nas fontes primárias.
700 Sombrio+Gaivota pesquisa satisfação saneamento (Sombrio/Gaivota Saneamento, sem prazo divulgado)
701 Timbé do Sul 31 anos Figueira Bordignon (Prefeitura) | 702 Jacinto Machado horário fim de ano (Prefeitura).
703/704 Criciúma guardados (cota 10%, apurar); 705 Sejuri segurado (sem confirmação oficial)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong — demais/Serviço
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=None):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz or PADRAO],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert (voz or PADRAO) in x.stdout, "voz diferente da oficial"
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
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def salvar_webp(im, destino, teto=120000):
    if destino.exists():
        print("capa existe", destino.name); return
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_foto(src_rel, slug):
    src = ImageOps.exif_transpose(Image.open(BASE / src_rel)).convert("RGB").resize((1200, 675))
    salvar_webp(src, BASE / "images" / f"{slug}-20261223.webp")
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("og", og.name, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
novos = []

def base_art(slug, titulo, subtitulo, resumo, cidade, key, keys, cat, catkey, ordem,
             credito, alt, fonte, corpo):
    return {
     "slug": slug, "titulo": titulo, "subtitulo": subtitulo, "resumo": resumo,
     "cidade": cidade, "cidade_key": key, "cidades_keys": keys,
     "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-23", "hora": "11:00",
     "imagem": slug + "-20261223.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": credito, "imagem_tipo": "ilustrativa", "img_alt": alt,
     "fonte_nome": fonte, "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem,
     "label": f"{cat} · {cidade} · 23/12, 11:00", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": corpo,
    }

# ---------- 700 PESQUISA SANEAMENTO SOMBRIO + GAIVOTA ----------
slug1 = "sombrio-balneario-gaivota-pesquisa-satisfacao-saneamento-2026-email"
assert slug1 not in slugs
capa_foto("instagram/capas-1100-20261223/media-generation-foto-jornal-stica-realista-hor-0-4dcafec7-b191-4a2a-89c1-5990521104b4.webp", slug1)
corpo1 = [
 "A Sombrio Saneamento e a Gaivota Saneamento começaram a pesquisa de satisfação 2026 com parte dos clientes atendidos neste ano nas duas cidades. O convite chega por e-mail, pela ferramenta SoluCX, e quem recebeu deve responder contando como foi a experiência com o serviço de água e esgoto.",
 "Nem todo cliente recebe o e-mail nesta rodada: a pesquisa é enviada só para uma parte dos atendidos em 2026. Quem não recebeu e quiser opinar pode usar os canais de atendimento das concessionárias, que seguem abertos.",
 "Serviço — onde: Sombrio e Balneário Gaivota, pelo e-mail recebido. Quando: pesquisa divulgada nesta quarta-feira, 23 de dezembro de 2026. Como o morador acessa: respondendo ao e-mail da pesquisa; em caso de dúvida se a mensagem é oficial, confirme antes de responder — Sombrio Saneamento no 0800 048 0820 e Gaivota Saneamento no 0800 942 5572, atendimento 24 horas. O Portal LivreSom atualiza esta matéria quando as concessionárias divulgarem o resultado.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Sombrio Saneamento e da Gaivota Saneamento. Narração: repórter do Portal LivreSom.",
]
a1 = base_art(slug1,
 "Sombrio e Balneário Gaivota: saneamento envia pesquisa de satisfação 2026 por e-mail a parte dos clientes",
 "Sombrio Saneamento e Gaivota Saneamento ouvem clientes atendidos em 2026 pela ferramenta SoluCX; quem não recebeu pode opinar pelos canais de atendimento",
 "Pesquisa de satisfação 2026 da Sombrio Saneamento e da Gaivota Saneamento chega por e-mail a parte dos clientes; dúvidas pelo 0800 048 0820 (Sombrio) e 0800 942 5572 (Gaivota)",
 "Sombrio", "sombrio", ["sombrio", "gaivota"], "Serviço", "servico", ordem_max + 3,
 "Moradora respondendo a pesquisa no notebook em casa, com conta de água sobre a mesa. Imagem ilustrativa",
 "Moradora sentada à mesa da cozinha respondendo a uma pesquisa no notebook, com copo d'água e conta de água ao lado",
 "Sombrio Saneamento e Gaivota Saneamento (23/12/2026)", corpo1)
audio(a1["audio"], (a1["titulo"] + ". " + " ".join(corpo1)).replace(
 "0800 048 0820", "zero oitocentos, zero quarenta e oito, zero oitocentos e vinte").replace(
 "0800 942 5572", "zero oitocentos, novecentos e quarenta e dois, cinquenta e cinco, setenta e dois"))
novos.append((a1, cards("💧 Pesquisa de satisfação 2026", [
 ("📧 Chega por e-mail", "Convite da ferramenta SoluCX para parte dos clientes atendidos em 2026"),
 ("🙋 Não recebeu?", "A rodada é só para uma parte dos clientes; canais de atendimento seguem abertos"),
 ("☎️ Sombrio: 0800 048 0820", "Confirme se o e-mail é oficial antes de responder — atendimento 24 horas"),
 ("☎️ Gaivota: 0800 942 5572", "Confirme se o e-mail é oficial antes de responder — atendimento 24 horas"),
]), "<p>A Sombrio Saneamento",
 f"https://portal.livresom.com/images/{slug1}-20261223.webp",
 f"https://portal.livresom.com/images/{slug1}-20261223-og.jpg"))

# ---------- 701 TIMBÉ 31 ANOS FIGUEIRA BORDIGNON ----------
slug2 = "timbe-do-sul-tragedia-figueira-bordignon-31-anos-16-vitimas-memorial"
assert slug2 not in slugs
capa_foto("instagram/capas-1100-20261223/media-generation-foto-jornal-stica-realista-hor-0-52d2f6c9-5a4e-49d3-b246-d3b457ae3c52.webp", slug2)
corpo2 = [
 "Nesta quarta-feira, 23 de dezembro de 2026, completam-se 31 anos da enxurrada que marcou a história de Timbé do Sul. Na tarde de 23 de dezembro de 1995, dois dias antes do Natal, a chuva intensa provocou deslizamentos nas encostas do Cânion do Rio Figueira; o represamento natural das águas e o rompimento das barreiras desencadearam uma enxurrada de grandes proporções na comunidade de Figueira Bordignon, destruindo casas e plantações e matando 16 pessoas, segundo a Prefeitura de Timbé do Sul.",
 "Na comunidade, um memorial instalado pela Prefeitura preserva os nomes das 16 vítimas, em respeito a quem partiu e às famílias que tiveram a vida transformada pela tragédia. A administração municipal afirma investir, junto da Defesa Civil Municipal, em prevenção, monitoramento e infraestrutura para dar mais segurança à população.",
 "Serviço — onde: comunidade de Figueira Bordignon, em Timbé do Sul, onde fica o memorial com os nomes das 16 vítimas. Quando: o fato foi em 23 de dezembro de 1995; os 31 anos são lembrados nesta quarta-feira, 23 de dezembro de 2026. Em chuva forte, a orientação é acionar a Defesa Civil pelo 199 e o Corpo de Bombeiros pelo 193.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Timbé do Sul. Narração: repórter do Portal LivreSom.",
]
a2 = base_art(slug2,
 "Timbé do Sul: tragédia da Figueira Bordignon completa 31 anos hoje (23), com 16 vítimas lembradas no memorial",
 "Enxurrada de 23 de dezembro de 1995 destruiu casas e plantações e matou 16 pessoas dois dias antes do Natal; memorial na comunidade preserva os nomes das vítimas",
 "Timbé do Sul lembra os 31 anos da enxurrada da Figueira Bordignon, em 23 de dezembro de 1995, que matou 16 pessoas; memorial na comunidade guarda os nomes das vítimas",
 "Timbé do Sul", "timbe-do-sul", ["timbe-do-sul"], "Cidade", "cidade", ordem_max + 2,
 "Memorial de pedra com flores diante de cânion verde com rio. Imagem ilustrativa",
 "Memorial simples de pedra com placa e flores em comunidade rural, com cânion verde e rio ao fundo",
 "Prefeitura de Timbé do Sul (23/12/2026)", corpo2)
audio(a2["audio"], a2["titulo"] + ". " + " ".join(corpo2))
novos.append((a2, cards("🕯️ 31 anos da Figueira Bordignon", [
 ("📅 23 de dezembro de 1995", "Enxurrada dois dias antes do Natal, após chuva intensa no Cânion do Rio Figueira"),
 ("🕊️ 16 vítimas", "Casas e plantações destruídas na comunidade de Figueira Bordignon"),
 ("🌹 Memorial na comunidade", "Nomes das 16 vítimas preservados pela Prefeitura de Timbé do Sul"),
 ("⛈️ Prevenção", "Defesa Civil Municipal em monitoramento e infraestrutura; emergência: 199 e 193"),
]), "<p>Nesta quarta-feira",
 f"https://portal.livresom.com/images/{slug2}-20261223.webp",
 f"https://portal.livresom.com/images/{slug2}-20261223-og.jpg"))

# ---------- 702 JACINTO MACHADO HORÁRIO FIM DE ANO ----------
slug3 = "jacinto-machado-prefeitura-horario-fim-de-ano-7h-13h-fechada-natal-reveillon"
assert slug3 not in slugs
capa_foto("instagram/capas-1100-20261223/media-generation-foto-jornal-stica-realista-hor-0-b04ca7d5-63a4-45fa-880c-ef12ffaaa8e8.webp", slug3)
corpo3 = [
 "⏳ Validade deste serviço: os horários especiais valem para o período de festas, de 24 de dezembro de 2026 a 1º de janeiro de 2027 (Prefeitura de Jacinto Machado). Depois disso, confira a atualização mais recente.",
 "A Prefeitura de Jacinto Machado divulgou os horários especiais de atendimento no período de festas: o expediente é das 7h às 13h. No Natal, não haverá atendimento nos dias 24 e 25 de dezembro; no Réveillon, também não haverá atendimento nos dias 31 de dezembro e 1º de janeiro.",
 "A administração pede que o morador se programe com antecedência para resolver o que precisa na prefeitura dentro do horário reduzido. A coleta de lixo do município já teve o esquema de Natal e Ano Novo divulgado, com suspensão nos feriados e antecipação nos dias anteriores.",
 "Serviço — onde: Prefeitura de Jacinto Machado, na Rua Pool Jorge Zacca, 78, no Centro. Quando: expediente das 7h às 13h no período de festas; fechada em 24 e 25 de dezembro de 2026 e em 31 de dezembro de 2026 e 1º de janeiro de 2027. Como o morador acessa: atendimento presencial no horário reduzido. O Portal LivreSom atualiza esta matéria se a prefeitura divulgar o esquema dos serviços essenciais nos feriados.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Jacinto Machado. Narração: repórter do Portal LivreSom.",
]
a3 = base_art(slug3,
 "Jacinto Machado: Prefeitura atende das 7h às 13h no fim de ano e fecha no Natal e no Réveillon",
 "Horários especiais de festas: sem atendimento em 24 e 25 de dezembro e em 31 de dezembro e 1º de janeiro; administração pede que o morador se programe",
 "Prefeitura de Jacinto Machado atende das 7h às 13h no período de festas e fecha em 24–25 de dezembro e 31 de dezembro–1º de janeiro",
 "Jacinto Machado", "jacinto-machado", ["jacinto-machado"], "Serviço", "servico", ordem_max + 1,
 "Fachada de prefeitura de cidade pequena com decoração de Natal na entrada. Imagem ilustrativa",
 "Fachada de prédio de prefeitura com guirlanda de Natal na porta de vidro e moradora chegando à entrada",
 "Prefeitura de Jacinto Machado (23/12/2026)", corpo3)
audio(a3["audio"], a3["titulo"] + ". " + " ".join(corpo3))
novos.append((a3, cards("🕖 Prefeitura de Jacinto Machado no fim de ano", [
 ("🕖 Expediente 7h às 13h", "Horário especial de atendimento no período de festas"),
 ("🎄 Natal fechada", "Sem atendimento em 24 e 25 de dezembro"),
 ("🎆 Réveillon fechada", "Sem atendimento em 31 de dezembro e 1º de janeiro"),
 ("📍 Rua Pool Jorge Zacca, 78", "Centro de Jacinto Machado — programe-se com antecedência"),
]), "<p>⏳ Validade deste serviço",
 f"https://portal.livresom.com/images/{slug3}-20261223.webp",
 f"https://portal.livresom.com/images/{slug3}-20261223-og.jpg"))

for art, *_ in reversed(novos):
    dados.insert(2, art)
print("topo:", [d["slug"] for d in dados[:8]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, t_cards, ancora, img_url, og_url in novos:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, art["slug"]
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(img_url, og_url)
    travas(pagina, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-23T11:00:00-03:00</news:publication_date>\n"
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
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", removidos)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:8]])
