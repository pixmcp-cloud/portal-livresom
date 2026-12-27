#!/usr/bin/env python3
"""Resumo do Dia Premium 26/12/2026 (edição atualizada pós-20h, ordem Maikon 22:35)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
slug = "resumo-do-dia-2026-12-26"
img = "resumo-do-dia-2026-12-26.webp"; og = "resumo-do-dia-2026-12-26-og.jpg"
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def salvar(im, dst, maxkb=140):
    for q in (84,78,72,66,60,54,48):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= maxkb*1000: break
    print(dst.name, dst.stat().st_size)

# Capa kit premium resumo-da-noite, data GIGANTE, arquivo novo 1200x800
webp = BASE/"images"/img
if not webp.exists():
    kit = Image.open(BASE/"instagram/capas-referencia/kit-premium/resumo-da-noite.jpg").convert("RGB")
    kit = kit.resize((1200, int(1200*kit.height/kit.width)), Image.LANCZOS)
    capa = kit.crop((0, (kit.height-800)//2, 1200, (kit.height-800)//2+800))
    d = ImageDraw.Draw(capa, "RGBA")
    d.rounded_rectangle([70,150,1130,650], radius=36, fill=(6,18,44,242), outline=(255,200,80,255), width=6)
    def center(txt, y, f, fill):
        bb = d.textbbox((0,0), txt, font=f); d.text(((1200-(bb[2]-bb[0]))/2, y), txt, font=f, fill=fill)
    center("RESUMO DO DIA", 205, ImageFont.truetype(bold,88), (255,255,255))
    center("SÁBADO", 330, ImageFont.truetype(bold,58), (255,205,90))
    center("26/12/2026", 405, ImageFont.truetype(bold,150), (255,255,255))
    center("EDIÇÃO ATUALIZADA · 22:35", 580, ImageFont.truetype(bold,44), (255,205,90))
    salvar(capa, webp)
og_path = BASE/"images"/og
if not og_path.exists():
    capa = Image.open(webp).convert("RGB")
    fundo = Image.new("RGB",(1200,630),(6,18,44))
    fundo.paste(capa.resize((945,630), Image.LANCZOS),(127,0))
    fundo.save(og_path,"JPEG",quality=86,optimize=True); print(og, og_path.stat().st_size)

corpo = [
 "O sábado (26) foi de ventania, calor extremo e falta de energia na região da AMESC. Este é o Resumo do Dia do Portal LivreSom, edição atualizada com tudo o que aconteceu em Sombrio, Balneário Gaivota e nas cidades vizinhas.",
 "Em Sombrio, a estrutura da obra de ampliação do Giassi, no Centro, desabou parcialmente com a ventania. Vídeo publicado às 12h08 mostra vigas de madeira e metal caídas sobre a parede de tijolos. Até o fechamento desta edição, nenhum órgão havia confirmado feridos ou interdição. A orientação é evitar passar perto da estrutura.",
 "Em Araranguá, o vendaval destelhou 6 casas e derrubou 3 árvores, segundo a Defesa Civil municipal, com ocorrências no Morro dos Conventos, Sanga da Areia, Sanga da Toca e Coloninha. A decoração de Natal da cidade também foi atingida, com árvores natalinas tombadas. À noite, um leitor identificado como Gustavo comprou telhas, cumeeiras e parafusos, entregou pessoalmente à família do Morro dos Conventos que perdeu a casa em incêndio há cerca de 20 dias e teve o novo imóvel destelhado, e ainda doou R$ 200, segundo o Portal Agora.",
 "A energia seguiu instável. No balanço das 21h57 do painel Informa Celesc, Balneário Gaivota subiu para 234 unidades consumidoras sem energia, sendo 180 na Praia Sulmar e 53 na Praia da Lagoinha. A Regional Criciúma somava 1.180 unidades sem luz, com Criciúma em 672, Araranguá em 124 e Sombrio em 78. Causa e previsão de retorno não foram informadas pela Celesc.",
 "Em Içara, um homem de cerca de 25 anos morreu após passar mal e desmaiar na rua Lúcia de Lucca, no Jardim Silvana, por volta das 11h30, em meio a sensação térmica próxima dos 50°C. Identidade e causa da morte ainda não foram confirmadas oficialmente.",
 "Em Balneário Gaivota, a Polícia Militar cumpriu neste sábado um mandado de prisão civil durante rondas. O homem abordado foi encaminhado ao Presídio Regional de Araranguá, segundo a PM.",
 "O calor bateu recorde no Litoral, com até 43°C, e a Defesa Civil de Santa Catarina confirmou rajadas de 87 km/h em Araranguá neste sábado. Para domingo (27), a previsão é de máximas de 30°C a 33°C e novos temporais à tarde, segundo a Defesa Civil de SC e o INMET. O Bom Dia AMESC deste sábado reuniu ainda o aviso laranja, a BR-101 Sul no dia de maior movimento do Natal e os horários de fim de ano.",
 "No financeiro, sábado sem pregão: o dólar fechou a semana cotado a R$ 5,6476, o Ibovespa em 166.987 pontos e o bitcoin em torno de US$ 49,2 mil.",
 "Serviço — emergência: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Falta de energia na concessão da Celesc: 0800 048 0196. Não se aproxime de fio caído, poste inclinado ou árvore com risco de queda.",
 "E no Brasil e Mundo: o presidente Lula anunciou Gilberto Kassab como ministro das Cidades e chegou a 20 nomes confirmados do quarto mandato, com posse marcada para 5 de janeiro. Essa e outras 27 notícias do Brasil e do Mundo você encontra na área Brasil e Mundo do Portal LivreSom.",
 "Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug,
 "titulo": "Resumo do Dia — sábado (26/12/2026): Giassi desaba em Sombrio, vendaval em Araranguá e Gaivota com 234 sem luz",
 "subtitulo": "Edição atualizada das 22h35 com todas as notícias da AMESC deste sábado: estrutura do Giassi, 6 destelhamentos em Araranguá, Celesc na Praia Sulmar, morte em Içara, mandado na Gaivota, tempo de domingo e financeiro",
 "resumo": "Todas as notícias da AMESC de sábado (26): Giassi em Sombrio, vendaval em Araranguá, 234 unidades sem luz na Gaivota, Içara, mandado civil, domingo de 30°C a 33°C com temporais, financeiro e Brasil e Mundo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio","gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-26", "hora": "22:35",
 "imagem": img, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Resumo do Dia — Portal LivreSom",
 "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Resumo do Dia do Portal LivreSom, edição atualizada de sábado, 26 de dezembro de 2026, às 22h35",
 "fonte_nome": "Defesa Civil de Araranguá e de Santa Catarina, INMET, Informa Celesc, Polícia Militar e Presidência da República",
 "fontes": [
  {"titulo": "Defesa Civil de Araranguá: balanço das ocorrências do vendaval de sábado, 26/12/2026", "slug_curto": "VENTO2026-15"},
  {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 21h57", "slug_curto": "CELESC2026-13"},
  {"titulo": "Presidência da República — Lula anuncia Gilberto Kassab ministro das Cidades, 26/12/2026", "slug_curto": "KASSAB2026-01"},
 ],
 "fonte_url": "", "destaque": False, "secao": "grid", "ordem": 0,
 "label": "📰 Resumo do Dia · 26/12, 22:35", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}

# Áudio: tema feminina curta (Content Woodland) + notícia Astonished Cello, sino 3s + 1.15x
mp3 = BASE/"audios"/art["audio"]
if not mp3.exists():
    intro = ("Sombrio: estrutura do Giassi desaba com a ventania, vendaval destelha casas em Araranguá "
             "e a Gaivota volta a ficar sem luz. Este é o Resumo do Dia do Portal LivreSom, "
             "edição atualizada de sábado, vinte e seis de dezembro.")
    texto = " ".join(corpo)
    for e,f in [("199","um nove nove"),("193","um nove três"),("0800 048 0196","zero oitocentos, zero quarenta e oito, zero um nove seis"),
                ("Maikon","Máikon"),("R$ 5,6476","cinco reais e sessenta e quatro centavos"),
                ("166.987","cento e sessenta e seis mil, novecentos e oitenta e sete"),
                ("US$ 49,2 mil","quarenta e nove mil e duzentos dólares"),("R$ 200","duzentos reais")]:
        texto = texto.replace(e,f)
    partes = []
    for nome, voz, txt in [("tema","avocado_v2:vd_c8_pt_br_e2d7c2ba510b",intro),
                           ("noticia","avocado_v2:vd2_suave_cello",texto)]:
        raw = mp3.with_name(f".bruto-{nome}-{mp3.name}")
        x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(raw),"--text-stdin",
                            "--language","pt_BR","--voice",voz],
                           input=txt, capture_output=True, text=True, timeout=900)
        print("tts", nome, x.stdout[:200]); assert x.returncode==0 and raw.exists(), x.stderr[:400]
        assert voz.split(":")[1] in x.stdout, x.stdout[:300]
        partes.append(raw)
    bruto = mp3.with_name(".bruto-"+mp3.name)
    c = subprocess.run(["ffmpeg","-y","-v","error","-i",str(partes[0]),"-i",str(partes[1]),
                        "-filter_complex","[0:a][1:a]concat=n=2:v=0:a=1[a]","-map","[a]",str(bruto)],
                       capture_output=True, text=True, timeout=300)
    assert c.returncode==0, c.stderr[:400]
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode==0, y.stderr[:400]
    for p in partes+[bruto]: p.unlink()
print("audio", art["audio"], mp3.stat().st_size)

CSS = ('<style>.pl-resumo-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-resumo-card{display:block;background:linear-gradient(145deg,#0a2a5e,#7f1d1d);border-radius:16px;padding:16px;color:#fff;text-decoration:none;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-resumo-card b{display:block;font-size:1.2rem;line-height:1.2;color:#ffd23f;margin-bottom:6px}'
 '.pl-resumo-card span{font-size:.98rem;line-height:1.35;color:#fff}.pl-resumo-card i{display:block;font-style:normal;margin-top:8px;color:#60dc78;font-weight:700}'
 '.pl-resumo-titulo{font-size:1.3rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-resumo-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CSS + f'<h2 class="pl-resumo-titulo">{titulo}</h2><div class="pl-resumo-cards">'
    for b,s,href in itens:
        c += f'<a class="pl-resumo-card" href="{href}"><b>{b}</b><span>{s}</span><i>Matéria completa →</i></a>'
    return c + '</div>'
N = "/noticias/"
bloco = (
 cards("🔴 Manchetes deste sábado (26)", [
  ("🏗️ Sombrio · 14:49 — Giassi desaba","Estrutura da obra de ampliação no Centro desabou parcialmente com a ventania; feridos não confirmados", N+"sombrio-estrutura-obra-giassi-desaba-ventania-sabado-26-dezembro.html"),
  ("🌬️ Araranguá · 20:05 — Vendaval","6 destelhamentos e 3 árvores caídas; decoração de Natal tombada e leitor doa telhas e R$ 200", N+"ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil.html"),
 ]) +
 cards("📰 Todas as notícias da AMESC — sábado (26)", [
  ("⚡ Gaivota · 21:57 — 234 sem luz","180 na Praia Sulmar e 53 na Praia da Lagoinha; Regional Criciúma com 1.180 unidades sem energia", N+"sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro.html"),
  ("🕯️ Içara · 18:45 — Homem morre na rua","Homem de cerca de 25 anos passou mal no Jardim Silvana, com sensação térmica perto dos 50°C", N+"icara-homem-25-anos-morre-apos-passar-mal-rua-jardim-silvana-sabado-26-dezembro.html"),
  ("🚔 Gaivota · 17:00 — Mandado civil","PM cumpriu mandado de prisão civil em rondas; homem foi ao Presídio Regional de Araranguá", N+"balneario-gaivota-pm-cumpre-mandado-prisao-civil-rondas-sabado-26-dezembro.html"),
  ("🌡️ Tempo · domingo (27)","Rajadas de 87 km/h em Araranguá neste sábado; domingo com 30°C a 33°C e temporais à tarde", N+"sombrio-gaivota-sabado-calor-43-graus-frente-fria-temporal-tarde-26-dezembro.html"),
  ("☀️ Bom Dia AMESC · 06:00","Pico do calor de 43°C, aviso laranja, BR-101 no maior movimento do Natal e horários de fim de ano", N+"bom-dia-amesc-2026-12-26.html"),
 ]) +
 cards("💰 Financeiro — sábado sem pregão", [
  ("💵 Dólar R$ 5,6476","Fechamento da semana, sem pregão neste sábado (26)", "#"),
  ("📈 Ibovespa 166.987 pontos","Fechamento da semana na B3", "#"),
  ("₿ Bitcoin US$ 49,2 mil","Cotação de referência deste sábado (26)", "#"),
 ]) +
 cards("☎️ Serviço — emergências", [
  ("🚨 Defesa Civil: 199","Ocorrências do vendaval e risco de queda de árvore ou poste", "tel:199"),
  ("🚒 Bombeiros: 193","Emergência em toda a região", "tel:193"),
  ("⚡ Celesc: 0800 048 0196","Falta de energia na concessão da Celesc", "tel:08000480196"),
 ]) +
 cards("🌎 Brasil e Mundo", [
  ("🏛️ Lula anuncia Kassab ministro das Cidades","20 nomes confirmados do quarto mandato, posse em 5 de janeiro — essa e outras 27 notícias", "/brasil-e-mundo.html"),
 ]))

dados = json.loads((BASE/".tmp-resumo-20261226/remote-noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina = gp.render_artigo(art, [art]+dados)
ancora = "<p>O sábado (26) foi de ventania"
assert ancora in pagina
pagina = pagina.replace(ancora, bloco+ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">',
                        '<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar",
              "&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"')==1
assert "CELESC2026-13" in pagina and og in pagina and "26/12" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
staging = BASE/".tmp-resumo-20261226"; staging.mkdir(exist_ok=True)
(staging/"registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro ok")
