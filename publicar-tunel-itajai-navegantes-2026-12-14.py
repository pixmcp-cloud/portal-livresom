#!/usr/bin/env python3
"""Matéria especial (ordem Maikon 14/12 18:20): túnel submerso Itajaí–Navegantes,
a partir do Reel da deputada Paulinha, com muitos efeitos visuais escopados."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 245, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

raw = BASE / "video/tunel-itajai-navegantes-20261214/media-generation-capa-tunel-raw-0-5dc06662-e00d-419a-87f4-a96000264c28.webp"
im = Image.open(raw).convert("RGB")
w, h = im.size
nh = int(w * 2 / 3)
top = max(0, (h - nh) // 2)
im = im.crop((0, top, w, top + nh)).resize((1200, 800))
img_nome = "tunel-submerso-itajai-navegantes-projeto-2026.webp"
for q in (82, 76, 70, 64, 58, 52):
    im.save(BASE / "images" / img_nome, "WEBP", quality=q)
    if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

slug = "tunel-submerso-itajai-navegantes-carros-debaixo-dos-navios"
titulo = "Carros por debaixo dos navios: o túnel submerso que vai ligar Itajaí a Navegantes"
sub = "Sem ponte possível entre o porto e o aeroporto, a travessia do rio Itajaí-Açu será por dentro da água: 548 metros de túnel imerso, a quase 30 metros de profundidade, com financiamento do Banco Mundial já assinado"
corpo = [
 "Santa Catarina se prepara para uma das obras mais curiosas do país: carros passando por debaixo dos navios. Entre Itajaí e Navegantes, onde hoje a travessia do rio Itajaí-Açu depende do ferry boat, o projeto é construir um túnel submerso — uma ligação por dentro da água, sem interromper a passagem dos navios gigantes de um dos maiores complexos portuários do Brasil.",
 "Uma ponte, que seria a solução mais comum, não cabe ali. Para os navios passarem, ela precisaria ter cerca de 65 metros de altura; do outro lado fica o Aeroporto de Navegantes, onde nada pode passar de 45 metros. Alta demais para os aviões, baixa demais para os navios. A saída encontrada pela engenharia foi olhar para baixo.",
 "O túnel não será escavado. Módulos gigantes de concreto, ocos e lacrados, serão rebocados flutuando até o local, afundados e encaixados numa vala preparada no fundo do rio. Serão 548 metros de extensão, a aproximadamente 30 metros de profundidade, com três células internas — uma travessia de poucos minutos, a qualquer hora, sem depender da balsa.",
 "O passo decisivo foi dado em 19 de novembro, em Florianópolis, com a assinatura do contrato do PROMOBIS, o Programa de Mobilidade Integrada Sustentável da AMFRI: US$ 120 milhões em investimentos públicos, sendo US$ 90 milhões de financiamento do Banco Mundial e US$ 30 milhões de contrapartida dos municípios e do Estado. O CIM-AMFRI se tornou o primeiro consórcio de municípios do Brasil a assinar um contrato de investimento com o Banco Mundial.",
 "Vale entender o desenho do dinheiro: dentro do programa, US$ 8 milhões vão para os estudos e a estruturação da parceria público-privada do túnel — demanda, licenciamento ambiental e modelagem técnica e financeira, em parceria com o Governo de Santa Catarina e a INVESTSC, mirando leilão na B3. A construção em si virá depois, pela concessionária vencedora, com investimento privado projetado de US$ 180 milhões. O programa ainda inclui transporte coletivo regional com ônibus elétricos e as Vias da Integração em Balneário Camboriú e Camboriú.",
 "O cronograma é de obra grande: a estruturação da PPP deve ir até o segundo semestre de 2028, quando está previsto o leilão da concessão, e a estimativa da coordenação do programa é de túnel pronto entre 2034 e 2035. É um projeto de longo prazo — mas, com o financiamento assinado, ele deixou de ser só desenho e entrou na fase de execução.",
 "A deputada federal Paulinha, que acompanha o projeto desde o início, resumiu a ideia em vídeo nas redes sociais: o que o mundo todo já faz por cima do rio, Santa Catarina vai fazer por dentro dele. Para quem vive a fila do ferry boat entre Itajaí e Navegantes, a promessa é simples de entender — e difícil de esquecer: atravessar o rio em minutos, por debaixo dos navios.",
 "Por Maikon Cristian — Portal LivreSom. Vídeo: @deputadapaulinha, no Instagram. Narração: repórter do Portal LivreSom.",
]
r = {"slug": slug, "titulo": titulo, "subtitulo": sub,
 "cidade": "Santa Catarina", "cidade_key": "regiao",
 "categoria": "Curiosidades", "categoria_key": "curiosidades",
 "data": "2026-12-14", "hora": "18:25", "resumo": sub[:160],
 "imagem": img_nome, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa",
 "imagem_tipo": "ilustrativa", "corpo": corpo,
 "fonte_nome": "Prefeitura de Navegantes / CIM-AMFRI e @deputadapaulinha (Instagram)",
 "fonte_url": "https://navegantes.sc.gov.br/2026/11/23/promobis-assinado-contrato-com-banco-mundial-para-obras-do-tunel-submerso-entre-navegantes-e-itajai/",
 "destaque": False, "secao": "grid", "ordem": 124,
 "img_alt": "Vista aérea do rio Itajaí-Açu entre o porto de Itajaí e o aeroporto de Navegantes, com ferry boat na superfície e túnel submerso com carros sob as águas",
 "cidades_keys": [],
 "label": "Curiosidades · Santa Catarina · 14/12, 18:25", "data_cat": "", "data_city": ""}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, r] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
bruto = destino.with_name(".bruto-" + destino.name)
assert not destino.exists()
x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                    "--text-stdin", "--language", "pt_BR",
                    "--voice", "avocado_v2:vd3_qvd_04433"],
                   input=(titulo + ". " + " ".join(corpo)).replace("Maikon", "Máikon"),
                   capture_output=True, text=True, timeout=600)
assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300])
y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                    str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
assert y.returncode == 0, y.stderr[:300]
bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration", "-of", "csv=p=0", str(destino)],
                           capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

html = gp.render_artigo(r, artigos)
assert html.count('name="portal:audio"') == 1

efeitos = """
<style>
.tunel-fx{--azul:#0b3d91;--ciano:#19c2e6;--ouro:#f5c542;margin:26px 0;font-family:inherit}
.tunel-hero{position:relative;border-radius:18px;overflow:hidden;box-shadow:0 18px 44px rgba(4,32,72,.35)}
.tunel-hero img{width:100%;display:block;animation:tunelZoom 14s ease-in-out infinite alternate}
@keyframes tunelZoom{from{transform:scale(1)}to{transform:scale(1.09)}}
.tunel-hero .bolhas{position:absolute;inset:0;pointer-events:none;background:
 radial-gradient(circle at 12% 88%,rgba(255,255,255,.55) 0 5px,transparent 7px),
 radial-gradient(circle at 30% 95%,rgba(255,255,255,.45) 0 4px,transparent 6px),
 radial-gradient(circle at 55% 90%,rgba(255,255,255,.5) 0 6px,transparent 8px),
 radial-gradient(circle at 74% 96%,rgba(255,255,255,.4) 0 4px,transparent 6px),
 radial-gradient(circle at 88% 87%,rgba(255,255,255,.55) 0 5px,transparent 7px);
 animation:tunelBolhas 5s linear infinite}
@keyframes tunelBolhas{from{background-position:0 60px,0 90px,0 40px,0 110px,0 70px}to{background-position:0 -260px,0 -320px,0 -240px,0 -360px,0 -300px}}
.tunel-hero .selo{position:absolute;top:14px;left:14px;background:linear-gradient(92deg,var(--azul),var(--ciano),var(--azul));background-size:200% 100%;color:#fff;font-weight:800;font-size:13px;letter-spacing:1.5px;padding:8px 14px;border-radius:99px;animation:tunelBrilho 3s linear infinite;box-shadow:0 6px 20px rgba(0,0,0,.35)}
@keyframes tunelBrilho{from{background-position:0% 0}to{background-position:200% 0}}
.tunel-marquee{overflow:hidden;background:linear-gradient(92deg,#062a63,var(--azul),#062a63);border-radius:12px;margin:18px 0;padding:10px 0}
.tunel-marquee span{display:inline-block;white-space:nowrap;color:#dff4ff;font-weight:700;font-size:14px;letter-spacing:1px;animation:tunelRola 22s linear infinite}
@keyframes tunelRola{from{transform:translateX(0)}to{transform:translateX(-50%)}}
.tunel-numeros{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin:18px 0}
.tunel-num{background:linear-gradient(160deg,#0a2f6e,#06204a);border:1px solid rgba(25,194,230,.45);border-radius:16px;padding:16px 12px;text-align:center;color:#fff;opacity:0;transform:translateY(22px);transition:all .7s ease}
.tunel-num.visto{opacity:1;transform:none}
.tunel-num b{display:block;font-size:30px;color:var(--ouro);line-height:1.1}
.tunel-num small{color:#bcd9f5;font-size:12.5px}
.tunel-passos{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0}
.tunel-passo{background:linear-gradient(165deg,rgba(25,194,230,.14),rgba(11,61,145,.10));border-left:4px solid var(--ciano);border-radius:12px;padding:14px;opacity:0;transform:translateY(22px);transition:all .7s ease}
.tunel-passo.visto{opacity:1;transform:none}
.tunel-passo b{color:var(--azul)}
.tunel-citacao{font-size:21px;line-height:1.45;font-style:italic;border-left:5px solid var(--ouro);padding:6px 0 6px 18px;margin:22px 0}
.tunel-cta{display:block;text-align:center;background:linear-gradient(92deg,var(--azul),var(--ciano));color:#fff!important;font-weight:800;font-size:17px;padding:16px;border-radius:14px;text-decoration:none;animation:tunelPulso 1.8s ease-in-out infinite;margin:20px 0}
@keyframes tunelPulso{0%,100%{box-shadow:0 0 0 0 rgba(25,194,230,.55)}50%{box-shadow:0 0 0 14px rgba(25,194,230,0)}}
@media (prefers-reduced-motion:reduce){.tunel-fx *{animation:none!important;transition:none!important}.tunel-num,.tunel-passo{opacity:1;transform:none}}
</style>
<div class="tunel-fx">
 <div class="tunel-hero"><img src="../images/IMG" alt="Túnel submerso sob o rio Itajaí-Açu, entre o porto de Itajaí e o aeroporto de Navegantes"><div class="bolhas"></div><div class="selo">🌊 OBRAS DE SC</div></div>
 <div class="tunel-marquee"><span>🚢 NAVIOS POR CIMA &nbsp;•&nbsp; 🚗 CARROS POR BAIXO &nbsp;•&nbsp; 548 METROS DE TÚNEL &nbsp;•&nbsp; QUASE 30M DE PROFUNDIDADE &nbsp;•&nbsp; ITAJAÍ ⇄ NAVEGANTES &nbsp;•&nbsp; 🚢 NAVIOS POR CIMA &nbsp;•&nbsp; 🚗 CARROS POR BAIXO &nbsp;•&nbsp; 548 METROS DE TÚNEL &nbsp;•&nbsp; QUASE 30M DE PROFUNDIDADE &nbsp;•&nbsp; ITAJAÍ ⇄ NAVEGANTES &nbsp;•&nbsp;</span></div>
 <div class="tunel-numeros">
  <div class="tunel-num"><b data-conta="548">0</b><small>metros de túnel imerso</small></div>
  <div class="tunel-num"><b data-conta="30">0</b><small>metros de profundidade</small></div>
  <div class="tunel-num"><b>US$ <span data-conta="120">0</span> mi</b><small>investimento público do PROMOBIS</small></div>
  <div class="tunel-num"><b>US$ <span data-conta="180">0</span> mi</b><small>investimento privado projetado na PPP</small></div>
 </div>
 <h2>Como se constrói um túnel dentro do rio</h2>
 <div class="tunel-passos">
  <div class="tunel-passo"><b>1. Módulos gigantes</b><br>Peças enormes de concreto, ocas e lacradas, são construídas em terra.</div>
  <div class="tunel-passo"><b>2. Rebocados flutuando</b><br>Os módulos são levados pela água até o ponto exato da travessia.</div>
  <div class="tunel-passo"><b>3. Afundados e encaixados</b><br>Cada peça desce e se encaixa numa vala preparada no fundo do rio.</div>
  <div class="tunel-passo"><b>4. Carros por baixo</b><br>Com o túnel selado e seco por dentro, os carros cruzam sob os navios.</div>
 </div>
 <p class="tunel-citacao">“O que o mundo todo já faz por cima do rio, Santa Catarina vai fazer por dentro dele.”</p>
 <h2>Assista: a deputada Paulinha explica o projeto</h2>
 <p style="text-align:center"><a class="tunel-cta" href="https://www.instagram.com/reel/DgXrlojxJf4/" target="_blank" rel="noopener">▶ Ver o vídeo do túnel submerso no Instagram</a></p>
 <p><em>Vídeo: <a href="https://www.instagram.com/reel/DgXrlojxJf4/" target="_blank" rel="noopener">@deputadapaulinha</a>, no Instagram. Dados do programa: Prefeitura de Navegantes / CIM-AMFRI.</em></p>
</div>
<script>
(function(){var els=document.querySelectorAll('.tunel-num,.tunel-passo');
function conta(el){var alvo=+el.getAttribute('data-conta'),t0=null;
 function passo(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/1400);el.textContent=Math.round(alvo*p);if(p<1)requestAnimationFrame(passo)}
 requestAnimationFrame(passo)}
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('visto');e.target.querySelectorAll('[data-conta]').forEach(conta);io.unobserve(e.target)}})},{threshold:.25});
 els.forEach(function(el){io.observe(el)})}
else{els.forEach(function(el){el.classList.add('visto');el.querySelectorAll('[data-conta]').forEach(conta)})}})();
</script>
""".replace("IMG", img_nome)
assert "</article>" in html
html = html.replace("</article>", efeitos + "</article>", 1)
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK materia tunel")
