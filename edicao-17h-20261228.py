#!/usr/bin/env python3
"""Edição 17h segunda 28/12/2026 — coleta 16:21 itens 921-924.
921 Araranguá PCSC (novo), 922 Torres edital ambulantes (atualização mesma URL).
923 Interpraias e 924 Afasc: apurar/meta, segurados para 18h/21h."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Polícia e demais
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=VOZ):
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
assert len(dados) == 601, len(dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

# ---------- 922: atualização Torres ambulantes (mesma URL) ----------
SLUG_T = "torres-justica-edital-ambulantes-orla-63-vagas-sem-cnpj-liminar"
art_t = next(d for d in dados if d["slug"] == SLUG_T)
assert "TORRES2026-09" not in str(art_t.get("fontes"))
atualizacao = ("Atualização — 28/12/2026, às 17h00: o edital saiu. A Prefeitura de Torres publicou nesta "
 "segunda-feira (28) o Edital de Chamamento Público nº 012/2026, com as 63 vagas remanescentes dos editais "
 "nº 06 e nº 07/2026 para o comércio ambulante itinerante na faixa de areia, cumprindo a determinação da "
 "Ação Civil Pública e aceitando pessoas físicas e jurídicas. São 56 vagas para o comércio em geral, com "
 "limite de uma vaga por pessoa ou empresa, e 7 vagas para empresas fabricantes de sorvetes e picolés. "
 "As autorizações valem de 6 de fevereiro a 30 de abril de 2027. As inscrições são exclusivamente online, "
 "pelo sistema 1Doc ou pelo aplicativo 1Doc Atendimento, direcionadas à Secretaria Municipal de Trabalho, "
 "Indústria e Comércio, das 13h desta terça-feira (29) até as 17h59 do dia 13 de janeiro de 2027; quem "
 "tiver dificuldade com o formato digital pode buscar auxílio presencial na secretaria, no 4º andar do "
 "Centro Administrativo, na Rua José Antônio Picoral, nº 79, no Centro. Para validar a participação, é "
 "preciso anexar toda a documentação exigida e quitar a taxa de expediente municipal de R$ 78,77 até o "
 "último dia do prazo. A análise documental será nos dias 14 e 15 de janeiro, com a lista de habilitados "
 "em 15 de janeiro; recursos até as 17h do dia 18, com resposta no mesmo dia; e, se houver mais candidatos "
 "habilitados que vagas em um mesmo grupo, o sorteio público será no dia 19 de janeiro, às 14h, com "
 "transmissão ao vivo pelo canal oficial da Prefeitura no YouTube. Os classificados pagam a taxa do alvará "
 "nos dias 20, 21 e 22 de janeiro — titulares enquadrados como MEI são dispensados das taxas municipais de "
 "alvará e licença —, o alvará sanitário e os documentos de funcionários do grupo de sorvetes e picolés "
 "devem ser entregues até 29 de janeiro, e a retirada dos alvarás será entre 3 e 5 de fevereiro. O edital "
 "completo, com as categorias e atividades contempladas, está no site oficial da Prefeitura, na aba de "
 "Editais. Dúvidas pelo telefone (51) 3626-9150, ramal 238, segunda-feira das 8h às 11h30 e das 13h às "
 "19h, e de terça a sexta-feira das 13h às 19h, segundo a Prefeitura de Torres.")
art_t["corpo"][0] = ("⏳ Validade deste serviço: inscrições para as 63 vagas de comércio ambulante na faixa de "
 "areia de Torres das 13h de 29/12/2026 às 17h59 de 13/01/2027, pelo sistema 1Doc (Prefeitura de Torres). "
 "Depois dessa data, considere encerrado e confira a atualização mais recente.")
art_t["corpo"].insert(1, atualizacao)
art_t["titulo"] = "Torres: 63 vagas para comércio ambulante na praia; veja como se inscrever a partir de terça (29)"
art_t["subtitulo"] = ("Edital nº 012/2026 saiu nesta segunda (28) e aceita pessoa física e jurídica; são 56 vagas "
 "para o comércio em geral e 7 para sorvetes e picolés, com atuação de 6 de fevereiro a 30 de abril de 2027")
art_t["resumo"] = ("Prefeitura de Torres abriu 63 vagas remanescentes para ambulantes na faixa de areia; inscrições "
 "online pelo 1Doc de 29/12 às 13h até 13/01 às 17h59, taxa de expediente de R$ 78,77")
art_t["fontes"] = list(art_t.get("fontes") or []) + [
 {"titulo": "Prefeitura de Torres — Edital de Chamamento Público nº 012/2026, 63 vagas remanescentes para comércio ambulante na faixa de areia, 28/12/2026",
  "slug_curto": "TORRES2026-09"}]
art_t["audio"] = SLUG_T + "-v2.mp3"
texto_t = ("Atualização de Torres. " + atualizacao
 .replace("012/2026", "zero doze de dois mil e vinte e seis")
 .replace("06 e nº 07/2026", "zero seis e zero sete de dois mil e vinte e seis")
 .replace("1Doc", "um Doc")
 .replace("R$ 78,77", "setenta e oito reais e setenta e sete centavos")
 .replace("(51) 3626-9150", "cinquenta e um, três seis dois seis, nove um cinco zero")
 .replace("ramal 238", "ramal duzentos e trinta e oito")
 .replace("nº 79", "número setenta e nove")
 + " Narração: repórter do Portal LivreSom.")
audio(art_t["audio"], texto_t)

# ---------- 921: Araranguá cocaína (novo) ----------
slug = "ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio"
assert slug not in slugs
corpo = [
 "A Polícia Civil de Araranguá apreendeu mais de 400 gramas de cocaína que estavam enterradas em um terreno baldio do município. A apreensão foi na manhã do dia de Natal, 25 de dezembro, e só foi divulgada nesta segunda-feira (28) pela Polícia Civil.",
 "Segundo a Polícia Civil, agentes da Central de Plantão Policial, com coordenação do delegado Jorge Ghiraldo, localizaram a droga fracionada em diversas porções, enterrada em área de vegetação próxima a árvores, no terreno baldio. O bairro e o horário exato da apreensão não foram informados na divulgação oficial.",
 "As investigações prosseguem para identificar os responsáveis pelo material apreendido, informou a Polícia Civil de Araranguá. Nenhum suspeito foi identificado na divulgação até o momento.",
 "Serviço — denúncias sobre tráfico de drogas podem ser feitas à Polícia Civil pelo telefone 181, com sigilo garantido. Em emergência, ligue 190. O Portal LivreSom atualizará esta matéria se a Polícia Civil divulgar o bairro da apreensão ou a identificação de responsáveis.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Civil de Araranguá. Narração: repórter do Portal LivreSom.",
]
capa_1200x800("/tmp/ed1700/media-generation-foto-jornal-stica-realista-hor-0-605c846f-5bc1-445c-a085-19d372228524.webp", slug, 0.5)
art = {
 "slug": slug, "data": "2026-12-28", "hora": "17:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_tipo": "ilustrativa", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Polícia · Araranguá · 28/12, 17:00", "data_cat": "", "data_city": "",
 **autor, "audio": slug + ".mp3",
 "titulo": "Araranguá: Polícia Civil apreende mais de 400 gramas de cocaína enterrada em terreno baldio",
 "subtitulo": "Droga fracionada em porções estava enterrada em área de vegetação e foi apreendida na manhã de Natal (25); investigação busca os responsáveis, segundo a Polícia Civil",
 "resumo": "Polícia Civil de Araranguá apreendeu mais de 400 gramas de cocaína enterrada em terreno baldio na manhã de 25/12; caso foi divulgado nesta segunda (28)",
 "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
 "categoria": "Polícia", "categoria_key": "policia",
 "imagem_credito": "Imagem ilustrativa",
 "img_alt": "Terreno baldio com vegetação e terra escavada isolado por fita amarela, com dois agentes de polícia observando a área",
 "fonte_nome": "Polícia Civil de Araranguá",
 "fontes": [
  {"titulo": "Polícia Civil de Araranguá — apreensão de mais de 400 gramas de cocaína enterrada em terreno baldio, manhã de 25/12/2026",
   "slug_curto": "ARARANGUA2026-02"},
 ],
 "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
print("topo:", [(d["ordem"], d["slug"]) for d in dados[:5]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")

# página Torres atualizada
pagina = gp.render_artigo(art_t, dados)
ancora = "<p>Atualização — 28/12/2026, às 17h00"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🏖️ Torres — 63 vagas de ambulante na faixa de areia", [
   ("63 vagas", "56 para o comércio em geral (1 por pessoa/empresa) e 7 para fabricantes de sorvetes e picolés"),
   ("Inscrições: 29/12 a 13/01", "Das 13h de terça (29) às 17h59 de 13/01/2027, só online pelo sistema 1Doc"),
   ("Taxa de R$ 78,77", "Expediente municipal até o último dia; MEI dispensado das taxas de alvará e licença"),
   ("Atuação: 06/02 a 30/04/2027", "Sorteio público em 19/01 às 14h, se houver mais habilitados que vagas"),
   ("☎️ (51) 3626-9150, ramal 238", "Secretaria de Trabalho, Indústria e Comércio; auxílio presencial no Centro Administrativo, Rua José Antônio Picoral, 79"),
 ]) + ancora, 1)
travas(pagina, SLUG_T)
assert "TORRES2026-09" in pagina and "às 17h00" in pagina
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-28T17:00:00-03:00"', pagina, count=1)
(BASE / "noticias" / f"{SLUG_T}.html").write_text(pagina, encoding="utf-8")
print("pagina torres", len(pagina))

# página Araranguá nova
pagina = gp.render_artigo(art, dados)
ancora = "<p>A Polícia Civil de Araranguá apreendeu"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🚔 Araranguá — apreensão em terreno baldio", [
   ("Mais de 400 gramas", "Cocaína fracionada em diversas porções, enterrada em área de vegetação"),
   ("Manhã de Natal (25/12)", "Apreensão da Central de Plantão Policial, divulgada nesta segunda (28)"),
   ("Investigação em andamento", "Polícia Civil busca identificar os responsáveis; bairro não divulgado"),
   ("☎️ Denúncia: 181", "Sigilo garantido. Emergência: 190"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina ararangua", len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
# lastmod da matéria atualizada de Torres
sm = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + SLUG_T + r"\.html</loc>\s*<lastmod>)[^<]+",
            r"\g<1>2026-12-28", sm, count=1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T17:00:00-03:00</news:publication_date>\n"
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
for a in [art_t, art]:
    mp3 = BASE / "audios" / a["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[a["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{a['audio']}"}
    print("home-audio", a["slug"], ha[a["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
