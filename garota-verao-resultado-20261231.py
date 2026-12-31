#!/usr/bin/env python3
"""Atualização Garota Verão 31/12/2026 — resultado, mesma URL. Foto de vestido, sem vídeo."""
import importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageFilter
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7a1030);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    print(mp3.name,[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()),3)

slug="balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art=next(d for d in dados if d["slug"]==slug)
dados.remove(art)
# capa: foto de vestido inteira, fundo desfocado, sem corte do corpo
orig=Image.open(Path.home()/"workspace/user/files/1002036374_5_rhg7.jpg").convert("RGB")
bg=orig.resize((1200,1500)).crop((0,412,1200,1087)).filter(ImageFilter.GaussianBlur(28))
fg=orig.resize((540,675))
bg.paste(fg,(330,0))
capa="garota-verao-2026-vencedora-estefany-20261231.webp"; og="garota-verao-2026-vencedora-estefany-20261231-og.jpg"
bg.save(BASE/"images"/capa,quality=72)
bg.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

novos=[
 "Atualização — 31/12/2026 hr09:37: Balneário Gaivota conheceu na noite de quarta-feira (30) a Garota Verão 93 FM 2026. A faixa ficou com Estefany da Silva Cozza Idalencio, de 17 anos, representante de Passo de Torres, que também levou o título de Miss Popularidade na escolha realizada no palco principal da Beira-Mar, dentro da programação de verão do município.",
 "A segunda colocação foi de Luciane Camile Carmazem, de Araranguá e moradora de Sombrio. O terceiro lugar ficou com Maria Vitória da Rosa Melo, natural de Florianópolis e moradora de Balneário Gaivota. O prêmio de melhor torcida foi para a torcida de Tainara Borges Tonetto, de Turvo.",
 "Promovido pela Rádio 93 FM, o concurso reuniu candidatas de diferentes municípios da região, torcidas e familiares na orla gaivotense e já faz parte do calendário de verão da cidade. Com o resultado, Estefany passa a representar o Garota Verão 93 FM 2026 ao longo da temporada.",
]
art.update({
 "imagem":capa,"img_w":1200,"img_h":675,"imagem_tipo":"foto",
 "imagem_credito":"Foto: @specknews",
 "img_alt":"Estefany da Silva Cozza Idalencio, vencedora do Garota Verão 93 FM 2026, de vestido preto em foto oficial do concurso",
 "titulo":"Garota Verão 93 FM 2026: Estefany, de Passo de Torres, vence a escolha na Beira-Mar de Balneário Gaivota",
 "subtitulo":"Representante de Passo de Torres também levou o título de Miss Popularidade na noite de quarta-feira (30); Luciane Carmazem ficou em segundo e Maria Vitória da Rosa Melo, em terceiro",
 "resumo":"Estefany da Silva Cozza Idalencio, de Passo de Torres, venceu o Garota Verão 93 FM 2026 na Beira-Mar de Balneário Gaivota e também foi a Miss Popularidade",
 "label":"Verão · Balneário Gaivota · 22/12, 18:00 · atualizado às 09:37 de 31/12",
 "ordem":max(d.get("ordem",0) for d in dados)+1,
 "audio":slug+"-v5.mp3",
 "fonte_nome":"Rádio 93 FM, Gaiva TV e material de @specknews",
})
art["fontes"]=art.get("fontes",[])+[{"titulo":"SpeckNews — resultado do Garota Verão 93 FM 2026 em Balneário Gaivota, 31/12/2026 (foto)","slug_curto":"GAROTAVERAO2026-03"}]
# corpo: novos no topo, histórico depois, assinatura atualizada no fim
corpo_antigo=[p for p in art["corpo"] if not p.startswith("Por Maikon Cristian")]
art["corpo"]=novos+corpo_antigo+["Por Maikon Cristian — Portal LivreSom, com informações da Rádio 93 FM e foto de @specknews. Narração: repórter do Portal LivreSom."]
audio(art["audio"],
 "Garota Verão noventa e três FM dois mil e vinte e seis. Balneário Gaivota conheceu na noite de quarta-feira, trinta de dezembro, a vencedora da escolha realizada no palco principal da Beira-Mar. "
 "A faixa ficou com Estefany da Silva Cozza Idalencio, de dezessete anos, representante de Passo de Torres, que também levou o título de Miss Popularidade. "
 "A segunda colocação foi de Luciane Camile Carmazem, de Araranguá e moradora de Sombrio. O terceiro lugar ficou com Maria Vitória da Rosa Melo, natural de Florianópolis e moradora de Balneário Gaivota. O prêmio de melhor torcida foi para a torcida de Tainara Borges Tonetto, de Turvo. "
 "Promovido pela Rádio noventa e três FM, o concurso já faz parte do calendário de verão da cidade. Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
bloco=cards("👑 Classificação final — Garota Verão 93 FM 2026",[
 ("🥇 1º lugar",["Estefany da Silva Cozza Idalencio","Passo de Torres · também Miss Popularidade"]),
 ("🥈 2º lugar",["Luciane Camile Carmazem","Araranguá, moradora de Sombrio"]),
 ("🥉 3º lugar",["Maria Vitória da Rosa Melo","Florianópolis, moradora de Balneário Gaivota"]),
 ("📣 Melhor torcida",["Tainara Borges Tonetto","Turvo"])])
ancora="<p>"+novos[0][:40];assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Escrito por"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("pagina/catalogo",len(pagina),len(dados),[d["slug"] for d in dados[:3]])
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","GAROTAVERAO2026-03",
 "SpeckNews — resultado do Garota Verão 93 FM 2026 em Balneário Gaivota, 31/12/2026 (foto)",
 "https://www.instagram.com/specknews/",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout.strip(),r.stderr.strip());assert r.returncode==0
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug])
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
sm=re.sub(r"(<loc>"+re.escape(u)+r"</loc>\s*<lastmod>)[^<]+",r"\g<1>2026-12-31",sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap lastmod ok")
