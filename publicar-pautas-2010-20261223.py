#!/usr/bin/env python3
"""Publica 23/12/2026 20h10: Maracajá ponto facultativo/plantões + Arroio credenciamento de artistas.
Fontes: atos oficiais DOM/SC 9174401 (Decreto 204/2026) e 9174008 (processo 106/2026)."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ATT = Path.home() / "workspace/muse-mail/attachments"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais editorias)

def audio(mp3nome, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:120]); assert x.returncode == 0 and bruto.exists(), x.stderr[:300]
    assert VOZ in x.stdout
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#064e3b,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,78,59,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens: c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(p):
    for m in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div",
              "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
        assert m not in p, m
    assert "/portal-leitor-compacto.css?v=4" in p and p.count('name="portal:audio"') == 1

def capa(slug, origem):
    src = ImageOps.exif_transpose(Image.open(origem)).convert("RGB")
    w, h = src.size; alvo = int(w * 9 / 16)
    topo = max(0, min(h - alvo, int((h - alvo) * 0.4))) if h > alvo else 0
    im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675))
    dest = BASE / "images" / f"{slug}-20261223.webp"
    if not dest.exists():
        for q in (80, 74, 68, 62, 56, 50, 44, 38):
            im.save(dest, "WEBP", quality=q, method=6)
            if dest.stat().st_size <= 140000: break
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists(): im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
    print("capa", slug, dest.stat().st_size, "og", og.stat().st_size)

def fonte_curta(assunto, titulo, url, slug):
    reg = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
    for k, v in reg.get("links", {}).items():
        if v.get("materia") == slug: return k
    sc = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", assunto],
                        capture_output=True, text=True).stdout.strip()
    r = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", sc, titulo, url, slug],
                       capture_output=True, text=True)
    print(r.stdout, r.stderr); assert r.returncode == 0
    return sc

S1 = "maracaja-ponto-facultativo-24-31-dezembro-ambulancia-24h-pronto-atendimento"
S2 = "balneario-arroio-silva-credenciamento-artistas-coletivos-ate-dezembro-2027"
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"].startswith("telemensagem-alpha")
assert not any(d["slug"] in (S1, S2) for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

capa(S1, ATT / "Maracaja_plantao_fim_de_ano_ilustrativa.jpg")
capa(S2, ATT / "Arroio_credenciamento_artistas_ilustrativa.jpg")
sc1 = fonte_curta("MARACAJAFIMDEANO2026", "Diário Oficial dos Municípios de SC — Decreto 204/2026 de Maracajá",
                  "https://diariomunicipal.sc.gov.br/?id=9174401&r=site%2FautopublicacaoAssinado", S1)
sc2 = fonte_curta("CREDENCIAMENTOARROIO2026", "Diário Oficial dos Municípios de SC — aviso de credenciamento de artistas do Arroio do Silva",
                  "https://diariomunicipal.sc.gov.br/?id=9174008&r=site%2FautopublicacaoAssinado", S2)
print("fontes", sc1, sc2)

corpo1 = [
 "A Prefeitura de Maracajá decretou ponto facultativo durante todo o expediente nas repartições da administração direta e indireta nas vésperas de Natal e de Ano Novo: quinta-feira, 24 de dezembro, e quinta-feira, 31 de dezembro. O atendimento normal volta na segunda-feira, 28 de dezembro, e na segunda-feira, 4 de janeiro de 2027.",
 "Na saúde, o serviço móvel de ambulância do Centro Municipal de Assistência à Saúde Dejair Rossa fica de plantão 24 horas. Já o Pronto Atendimento José Thomaz da Silveira, na Vila Beatriz, funciona no horário normal, das 16h às 22h.",
 "Também seguem em regime de plantão ou escala o Parque Ecológico Municipal Prefeito Thomaz Pedro da Rocha, a coleta seletiva e o Centro de Triagem de Resíduos Sólidos Acendino José Capela, a limpeza pública e o cemitério Ângelo da Ros. As escalas são organizadas pelas secretarias responsáveis.",
 "Na coleta seletiva, o serviço de quinta-feira, 24 de dezembro, será só pela manhã, com retorno ao normal na segunda-feira, 28.",
 "As regras estão no Decreto número 204 de 2026, publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina.",
 "Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
art1 = {
 "slug": S1, "data": "2026-12-23", "hora": "20:12",
 "titulo": "Maracajá: ponto facultativo nos dias 24 e 31; ambulância de plantão 24h e pronto atendimento das 16h às 22h",
 "subtitulo": "Decreto 204/2026 fecha as repartições nas vésperas de Natal e de Ano Novo, com retorno em 28 de dezembro e 4 de janeiro; saúde, parque, coleta, limpeza e cemitério seguem em plantão ou escala",
 "resumo": "Maracajá terá ponto facultativo em 24 e 31 de dezembro; ambulância fica de plantão 24h e o Pronto Atendimento da Vila Beatriz abre das 16h às 22h",
 "cidade": "Maracajá", "cidade_key": "maracaja", "cidades_keys": ["maracaja"],
 "categoria": "Serviço", "categoria_key": "servico",
 "imagem": S1 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa. Portal LivreSom", "imagem_tipo": "foto",
 "img_alt": "Ambulância em frente a unidade de saúde ao entardecer. Imagem ilustrativa",
 "fonte_nome": "Diário Oficial dos Municípios de SC (Decreto 204/2026)",
 "fontes": [{"titulo": "Diário Oficial dos Municípios de SC — Decreto 204/2026 de Maracajá", "slug_curto": sc1}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Serviço · Maracajá · 23/12, 20:12",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S1 + ".mp3", "corpo": corpo1, "ordem": ordem_max + 2}
cards1 = cards("🗓️ Maracajá no fim de ano — o que abre e o que fecha", [
 ("🚑 Ambulância: plantão 24h", "Serviço móvel do Centro Municipal de Assistência à Saúde Dejair Rossa"),
 ("🏥 Pronto Atendimento: 16h–22h", "José Thomaz da Silveira, na Vila Beatriz, no horário normal"),
 ("🏛️ Repartições fechadas", "Ponto facultativo em 24 e 31 de dezembro, durante todo o expediente"),
 ("↩️ Retorno normal", "Segunda-feira, 28 de dezembro, e segunda-feira, 4 de janeiro de 2027"),
 ("🌳 Parque, coleta e limpeza", "Parque Ecológico, coleta seletiva, triagem, limpeza pública e cemitério em plantão ou escala"),
 ("♻️ Coleta seletiva dia 24", "Só pela manhã; volta ao normal na segunda-feira, 28")])
extra1 = ('<p>Veja também: <a href="/noticias/maracaja-coleta-seletiva-vespera-natal-quinta-so-manha.html">'
          'coleta seletiva de quinta-feira (24) será só pela manhã em Maracajá</a>.</p>')

corpo2 = [
 "A Prefeitura de Balneário Arroio do Silva abriu credenciamento de atividades, artistas, grupos e coletivos interessados em prestar serviços artístico-culturais ao município, para contratação eventual. O período de credenciamento vai de 23 de dezembro de 2026 a 23 de dezembro de 2027, um ano inteiro de oportunidade para quem trabalha com arte e cultura na região.",
 "O aviso foi publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina. É o processo número 106 de 2026, inexigibilidade número 46 de 2026.",
 "Quem quiser participar deve consultar o edital e pedir informações ao departamento municipal responsável, pelo telefone (48) 3526-1445, pelo e-mail administracao@arroiodosilva.sc.gov.br ou no site da Prefeitura, www.arroiodosilva.sc.gov.br.",
 "Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
# narração: telefone e site em grupos, sem grafia de leitura no texto publicado
corpo2_audio = list(corpo2)
corpo2_audio[2] = ("Quem quiser participar deve consultar o edital e pedir informações ao departamento municipal "
 "responsável, pelo telefone 48, 3526, 1445, pelo e-mail administração arroba arroio do silva ponto sc ponto gov ponto br, "
 "ou no site da Prefeitura, arroio do silva ponto sc ponto gov ponto br.")
art2 = {
 "slug": S2, "data": "2026-12-23", "hora": "20:10",
 "titulo": "Balneário Arroio do Silva abre credenciamento de artistas e coletivos por um ano; veja como participar",
 "subtitulo": "Credenciamento de atividades, artistas, grupos e coletivos para serviços artístico-culturais vai de 23 de dezembro de 2026 a 23 de dezembro de 2027",
 "resumo": "Prefeitura do Arroio do Silva abriu credenciamento de artistas, grupos e coletivos para contratação eventual até 23 de dezembro de 2027",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "imagem": S2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa. Portal LivreSom", "imagem_tipo": "foto",
 "img_alt": "Banda em passagem de som em palco à beira-mar ao entardecer. Imagem ilustrativa",
 "fonte_nome": "Diário Oficial dos Municípios de SC (aviso de licitação, processo 106/2026)",
 "fontes": [{"titulo": "Diário Oficial dos Municípios de SC — aviso de credenciamento de artistas do Arroio do Silva", "slug_curto": sc2}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Cultura · Balneário Arroio do Silva · 23/12, 20:10",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S2 + ".mp3", "corpo": corpo2, "ordem": ordem_max + 1}
cards2 = cards("🎭 Credenciamento de artistas no Arroio do Silva", [
 ("🗓️ 23/12/2026 a 23/12/2027", "Um ano de período de credenciamento aberto"),
 ("🎤 Quem pode se credenciar", "Atividades, artistas, grupos e coletivos de serviços artístico-culturais"),
 ("📄 Processo 106/2026", "Inexigibilidade 46/2026, para contratação eventual"),
 ("☎️ Informações e edital", "(48) 3526-1445 · administracao@arroiodosilva.sc.gov.br · www.arroiodosilva.sc.gov.br")])

ARTS = [(art1, cards1, "<p>A Prefeitura de Maracajá decretou", extra1, corpo1),
        (art2, cards2, "<p>A Prefeitura de Balneário Arroio do Silva abriu", "", corpo2_audio)]
for art, _, _, _, fala in ARTS:
    audio(art["audio"], art["titulo"] + ". " + " ".join(fala))
dados[1:1] = [art1, art2]  # Maracajá (20:12) antes do Arroio (20:10), Alpha fixada em 1º
for art, t_cards, ancora, extra, _ in ARTS:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
    if extra:
        fim = pagina.find("</p>", pagina.find(ancora)) + 4
        pagina = pagina[:fim] + extra + pagina[fim:]
    travas(pagina)
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, _, _, _, _ in ARTS:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>", 1)
    if u not in sn:
        entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
         "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
         "      </news:publication>\n"
         f"      <news:publication_date>2026-12-23T{art['hora']}:00-03:00</news:publication_date>\n"
         f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
         f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
        idx = sn.find("  <url>"); assert idx > 0
        sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
