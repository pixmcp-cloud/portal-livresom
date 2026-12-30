#!/usr/bin/env python3
"""Edição 12h 30/12/2026 — executa o coletor 11:21, sem revarrer.
1016 Réveillon Gaivota (atualizar mesma URL reveillon-gaivota-tres-dias),
1017 Morro Grande recesso 31/12 — mesmo fato já publicado em 21/12
(ponto facultativo 24 e 31, Decreto 120/2026): ATUALIZAR a mesma URL
morro-grande-prefeitura-ponto-facultativo-24-31-dezembro com o retorno
em 04/01, nunca duplicar (ANTI-DUPLICIDADE)."""
import html as H, json, re, subprocess, shutil
from pathlib import Path
BASE = Path(__file__).resolve().parent
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#COR);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista, cor="9a3412"):
    return CSS.replace("COR", cor) + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>' + '<br>'.join(l) + '</span></div>' for t, l in lista) + '</div>'
def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:500]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]; bruto.unlink(); print("audio", nome, mp3.stat().st_size)
def dur(mp3):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print(mp3.name, [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()), 3)
def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

# Sincroniza a página do Réveillon com a main oficial (local estava velho,
# sem o leitor compacto); cópia remota conferida por blob antes de editar.
shutil.copyfile("/tmp/reveillon-remote.html", BASE / "noticias/reveillon-gaivota-tres-dias.html")

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 646, len(dados)
VOZ_PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"

def atualizar(slug, upd, subtitulo, resumo, bloco, fonte, audio_texto, posicao):
    item = next(d for d in dados if d["slug"] == slug)
    assert upd[:40] not in " ".join(item["corpo"]), slug
    item["corpo"] = [upd] + item["corpo"]
    item["subtitulo"] = subtitulo
    item["resumo"] = resumo
    if "atualizado às" in item["label"]:
        item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 12:00 de 30/12", item["label"])
    else:
        item["label"] = item["label"] + " · atualizado às 12:00 de 30/12"
    audio_antigo = item.get("audio") or (slug + ".mp3")
    item["audio"] = slug + "-v2.mp3"
    if fonte[0] not in {x["slug_curto"] for x in item.get("fontes", [])}:
        item.setdefault("fontes", []).append({"titulo": fonte[1], "slug_curto": fonte[0]})
    audio(item["audio"], audio_texto, VOZ_PADRAO)
    p = BASE / "noticias" / (slug + ".html"); h = p.read_text(encoding="utf-8")
    assert upd[:40] not in h, slug
    h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T12:00:00-03:00"', h, count=1)
    assert audio_antigo in h, (slug, audio_antigo)
    h = h.replace("/audios/" + audio_antigo, "/audios/" + item["audio"])
    ancora = '<div class="artigo-corpo">'; assert ancora in h
    h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{H.escape(upd)}</p>", 1)
    li = (f'<li><span class="pl-fonte-titulo">{fonte[1]}</span><br>'
          f'<a href="https://fonte.livresom.com/{fonte[0]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte[0]}</a></li>')
    if "</ul></section>" in h and "pl-fontes" in h:
        h = h.replace("</ul></section>", li + "</ul></section>", 1)
    else:
        secao = ('<section class="pl-fontes" aria-label="Fontes"><h2 class="pl-fontes-titulo">Fontes</h2>'
                 f'<ul class="pl-fontes-lista">{li}</ul></section>')
        marca = '<p class="source fonte-box">'; assert marca in h
        h = h.replace(marca, secao + "\n    " + marca, 1)
    travas(h); p.write_text(h, encoding="utf-8")
    dados.remove(item); dados.insert(posicao, item)
    print("atualizada", slug, item["label"])
    return item

# ---------- 1016: Réveillon Gaivota (PRIORIDADE) ----------
UPD_G = ("Atualização — 30/12/2026 hr12:00: a Prefeitura de Balneário Gaivota divulgou nesta quarta-feira (30) a programação "
 "oficial do Réveillon 2027, na quinta-feira (31), na Terceira Avenida. A festa começa às 21h com o DJ Marlon Borges; às 22h "
 "sobe ao palco o show Novos Garotos; à meia-noite acontece a queima de fogos sem estampidos; e às 00h10 começa o show de "
 "Elton & Éverton. É na Terceira Avenida, a mesma via da festa dos 31 anos do município, que o morador e o visitante devem "
 "chegar cedo pelo movimento da virada. A divulgação oficial desta quarta não informa cobrança de entrada.")
bloco_g = cards("🎆 Réveillon 2027 em Balneário Gaivota — quinta-feira (31), Terceira Avenida", [
 ("🎧 21h", ["DJ Marlon Borges", "Abertura da festa"]),
 ("🎶 22h", ["Show Novos Garotos"]),
 ("🎆 00h", ["Queima de fogos", "Sem estampidos"]),
 ("🎤 00h10", ["Show Elton & Éverton"]),
 ("📍 Onde", ["Terceira Avenida", "Balneário Gaivota", "Chegar cedo pelo movimento"])], cor="b45309")
item_g = atualizar(
 "reveillon-gaivota-tres-dias", UPD_G,
 "Programação oficial divulgada nesta quarta-feira (30): DJ Marlon Borges às 21h, Novos Garotos às 22h, fogos sem estampidos à meia-noite e Elton & Éverton às 00h10, na Terceira Avenida",
 "Réveillon em Balneário Gaivota na quinta (31) será na Terceira Avenida: DJ às 21h, Novos Garotos às 22h, fogos sem estampidos à meia-noite e Elton & Éverton às 00h10",
 bloco_g,
 ("GAIVOTA2026-16", "Prefeitura de Balneário Gaivota — programação oficial do Réveillon 2027 na Terceira Avenida, 30/12/2026",
  "https://www.instagram.com/p/Dhk1tLcPpyj/"),
 "Atualização do Portal LivreSom. Réveillon em Balneário Gaivota: veja os horários dos shows e dos fogos sem estampidos na Terceira Avenida. "
 "A Prefeitura divulgou nesta quarta-feira, dia trinta, a programação oficial do Réveillon dois mil e vinte e sete, na quinta-feira, dia trinta e um, na Terceira Avenida. "
 "A festa começa às vinte e uma horas com o DJ Marlon Borges. Às vinte e duas horas, show Novos Garotos. À meia-noite, queima de fogos sem estampidos. E às zero hora e dez, show de Elton e Éverton. "
 "Chegue cedo pelo movimento da virada. A divulgação oficial desta quarta não informa cobrança de entrada. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 1)

# ---------- 1017: Morro Grande (mesmo fato de 21/12, atualizar) ----------
UPD_M = ("Atualização — 30/12/2026 hr12:00: a Prefeitura de Morro Grande confirmou nesta quarta-feira (30) que não haverá "
 "expediente na quinta-feira (31), em recesso de Ano Novo — o ponto facultativo já estava no Decreto nº 120/2026, publicado "
 "nesta matéria em 21 de dezembro. A novidade do aviso é a data da volta: as atividades retornam ao normal na segunda-feira, "
 "4 de janeiro de 2027. Quem precisa resolver algo presencialmente na Prefeitura deve ir hoje (30) ou deixar para a segunda (4). "
 "O aviso desta quarta não detalha esquema de plantão de serviços essenciais; o Portal LivreSom atualizará esta matéria se a "
 "Prefeitura divulgar esse esquema.")
bloco_m = cards("🏛️ Prefeitura de Morro Grande — recesso de Ano Novo", [
 ("📅 Quinta-feira (31)", ["Sem expediente", "Recesso de Ano Novo", "Ponto facultativo já previsto", "no Decreto nº 120/2026"]),
 ("🔙 Segunda-feira (4)", ["Atividades voltam ao normal", "4 de janeiro de 2027"]),
 ("📍 Onde", ["Prefeitura de Morro Grande", "Centro do município"]),
 ("✅ Como se programar", ["Resolver hoje (30)", "ou a partir de segunda (4)"])], cor="046a38")
item_m = atualizar(
 "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro", UPD_M,
 "Prefeitura confirmou nesta quarta-feira (30) o recesso de quinta-feira (31), já previsto no Decreto nº 120/2026, e avisou que as atividades voltam ao normal na segunda-feira, 4 de janeiro",
 "Morro Grande: Prefeitura fecha na quinta (31), em recesso de Ano Novo, e reabre na segunda-feira (4 de janeiro), segundo aviso oficial desta quarta (30)",
 bloco_m,
 ("MORRO2026-02", "Prefeitura de Morro Grande — sem expediente na quinta-feira (31), retorno na segunda-feira (04/01), 30/12/2026",
  "https://www.instagram.com/p/DhkzvzdBb9w/"),
 "Atualização do Portal LivreSom. Morro Grande: Prefeitura fecha na quinta-feira, dia trinta e um, e reabre na segunda-feira, dia quatro de janeiro. Veja o recesso. "
 "A Prefeitura confirmou nesta quarta-feira, dia trinta, que não haverá expediente na quinta-feira, em recesso de Ano Novo. O ponto facultativo já estava previsto em decreto publicado nesta matéria em vinte e um de dezembro. "
 "A novidade do aviso é a data da volta: as atividades retornam ao normal na segunda-feira, quatro de janeiro de dois mil e vinte e sete. Quem precisa resolver algo presencialmente deve ir hoje ou deixar para a segunda-feira. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Morro Grande. Narração: repórter do Portal LivreSom.",
 2)

assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert dados[1]["slug"] == "reveillon-gaivota-tres-dias"
assert dados[2]["slug"] == "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro"
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), "alpha1", dados[0]["slug"])

for slug_curto, titulo, url, slug in [
 ("GAIVOTA2026-16", "Prefeitura de Balneário Gaivota — programação oficial do Réveillon 2027 na Terceira Avenida, 30/12/2026",
  "https://www.instagram.com/p/Dhk1tLcPpyj/", "reveillon-gaivota-tres-dias"),
 ("MORRO2026-02", "Prefeitura de Morro Grande — sem expediente na quinta-feira (31), retorno na segunda-feira (04/01), 30/12/2026",
  "https://www.instagram.com/p/DhkzvzdBb9w/", "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro")]:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", slug_curto, titulo, url, slug],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", slug_curto, r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for item in (item_g, item_m):
    ha[item["slug"]] = {"seconds": dur(BASE / "audios" / item["audio"]), "src": f"/audios/{item['audio']}"}
    print("home-audio", item["slug"], ha[item["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
for slug in ("reveillon-gaivota-tres-dias", "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro"):
    sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug + r'\.html</loc>\s*<lastmod>)[^<]+',
                r'\g<1>2026-12-30', sm)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("sitemap ok (news sem matéria nova; poda de 48h no pipeline)")
print("OK edicao 12h")
