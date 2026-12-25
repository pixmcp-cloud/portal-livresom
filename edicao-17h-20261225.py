#!/usr/bin/env python3
"""Edição 17h 25/12/2026 — Torres: 40 câmeras RS Atento + Tarifa Zero em fevereiro
+ Interpraias pausada. Atualizações nas mesmas URLs (itens 786-788 da coleta).
Fonte conferida: Jornal do Mar, publicado 25/12/2026 11h04 Brasília, citando
entrevista do prefeito Delci Dimer e de Milton Pacheco à Rádio Maristela."""
import importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_POLICIA = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Segurança)
VOZ_TRANSITO = "avocado_v2:melody"  # Dynamic Sparkler (Trânsito)
URL_FONTE = "https://jornaldomar.com.br/noticias/torres-tera-mais-40-cameras-de-seguranca-com-reconhecimento-facial-por-meio-do-programa-rs-atento"

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(t, itens):
    c = CSS + f'<h2 class="pl-servico-titulo">{t}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(p, slug):
    for m in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"):
        assert m not in p, (slug, m)
    assert p.count('name="portal:audio"') == 1, slug
    assert "inteligência artificial" not in p.lower()
    print("travas zeradas", slug)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

for slug_curto, titulo_fonte, slug in [
    ("TORRES2026-03", "Jornal do Mar — Torres terá mais 40 câmeras de segurança com reconhecimento facial pelo programa RS Atento, 25/12/2026", "torres-10-totens-reconhecimento-facial-rs-atento-seguranca-verao"),
    ("TORRES2026-04", "Jornal do Mar — entrevista do prefeito Delci Dimer à Rádio Maristela: Tarifa Zero e Interpraias, 25/12/2026", "torres-camara-aprova-tarifa-zero-onibus-subsidio-2027")]:
    subprocess.run(["python3", "tools/fonte_curta.py", "registrar", slug_curto, titulo_fonte, URL_FONTE, slug],
                   cwd=BASE, check=True)

# --- 786: câmeras ---
cam = next(d for d in dados if d["slug"] == "torres-10-totens-reconhecimento-facial-rs-atento-seguranca-verao")
assert not any("hr17:00" in p for p in cam["corpo"])
cam["titulo"] = "Torres terá mais 40 câmeras com reconhecimento facial em 10 pontos pelo programa RS Atento"
cam["subtitulo"] = ("Prefeito Delci Dimer confirmou nesta sexta (25) os equipamentos em parceria com o governo do Estado: "
                    "quatro câmeras por ponto, investimento estadual previsto de R$ 40 mil e locais ainda em avaliação")
cam["resumo"] = ("Torres receberá 40 novas câmeras de videomonitoramento com reconhecimento facial em 10 pontos pelo "
                 "programa RS Atento, confirmou o prefeito Delci Dimer nesta sexta (25); locais ainda serão avaliados")
bloco_cam = [
 "Atualização — 25/12/2026 hr17:00: Torres receberá 40 novas câmeras de videomonitoramento com reconhecimento facial, distribuídas em dez novos pontos, com quatro equipamentos em cada local, por meio de parceria com o governo do Estado dentro do programa RS Atento. O anúncio foi feito pelo prefeito Delci Dimer e pelo diretor de Gestão Integrada e Segurança Pública, Milton Pacheco, em entrevista à Rádio Maristela, segundo o Jornal do Mar. O investimento estadual previsto é de R$ 40 mil, o projeto já foi encaminhado ao município e os locais de instalação ainda serão avaliados pela administração municipal.",
 "Segundo Pacheco, em um primeiro momento as imagens estarão disponíveis para a Brigada Militar e para a Polícia Civil; em uma segunda etapa, os equipamentos serão integrados ao sistema municipal de monitoramento. Hoje, Torres conta com 110 câmeras instaladas em 58 pontos, incluindo 18 escolas e dez unidades de saúde, além de 24 equipamentos do cercamento eletrônico. Durante a temporada de verão, as câmeras da orla até o Parque da Guarita terão reconhecimento facial, recurso que permitirá acompanhar o fluxo de pessoas, ainda segundo a entrevista.",
 "Serviço — onde: dez novos pontos de Torres, ainda em avaliação pela prefeitura. Quando: projeto já encaminhado ao município, com instalação a partir da definição dos locais. Quanto: investimento estadual previsto de R$ 40 mil, sem custo direto para o morador. Como afeta quem vive e visita a cidade: mais monitoramento com reconhecimento facial para as forças de segurança na temporada. O Portal LivreSom atualizará esta matéria assim que os pontos de instalação forem divulgados."]
cam["corpo"] = bloco_cam + cam["corpo"]
cam["fontes"] = [{"titulo": "Jornal do Mar — Torres terá mais 40 câmeras de segurança com reconhecimento facial pelo programa RS Atento, 25/12/2026", "slug_curto": "TORRES2026-03"}]
cam["audio"] = cam["slug"] + "-v2.mp3"
audio(cam["audio"], cam["titulo"] + ". " + " ".join(bloco_cam) +
      " Por Máikon Cristian, Portal LivreSom, com informações do Jornal do Mar. Narração: repórter do Portal LivreSom.", VOZ_POLICIA)

# --- 787+788: Tarifa Zero + Interpraias ---
tar = next(d for d in dados if d["slug"] == "torres-camara-aprova-tarifa-zero-onibus-subsidio-2027")
assert not any("hr17:00" in p for p in tar["corpo"])
tar["titulo"] = "Tarifa Zero no ônibus de Torres deve começar no início de fevereiro de 2027, diz prefeito"
tar["subtitulo"] = ("Delci Dimer informou nesta sexta (25) que a implantação, prevista para o começo de janeiro, "
                    "ficou para o início de fevereiro após a tramitação na Câmara; obra do 2º trecho da Interpraias está pausada")
tar["resumo"] = ("Prefeito de Torres, Delci Dimer, disse nesta sexta (25) que a Tarifa Zero no transporte coletivo deve "
                 "começar no início de fevereiro de 2027, com estudo da Fundatec sobre horários e trajetos")
bloco_tar = [
 "Atualização — 25/12/2026 hr17:00: a implantação da Tarifa Zero no transporte coletivo de Torres, inicialmente prevista para o começo de janeiro, deve ocorrer no início de fevereiro de 2027. A informação foi dada pelo prefeito Delci Dimer em entrevista à Rádio Maristela, segundo o Jornal do Mar, em razão de alterações no andamento do projeto após a tramitação na Câmara de Vereadores, que aprovou o subsídio na segunda-feira (21).",
 "Um estudo da Fundatec prevê ajustes em horários e trajetos, incluindo a extensão da linha da Praia da Cal até o trevo de Itapeva, com estimativa de aumento de aproximadamente 10 mil quilômetros rodados por mês. A prefeitura também pretende utilizar bilhetagem eletrônica e rastreamento dos veículos para acompanhar a demanda, ainda segundo o prefeito.",
 "Na mesma entrevista, Dimer confirmou a interrupção temporária das obras do segundo trecho da avenida Interpraias: segundo ele, a empresa responsável informou que não conseguiria concluir a pavimentação até o fim de dezembro. A previsão é de retomada após o recesso e conclusão até fevereiro.",
 "Serviço — onde: transporte coletivo municipal de Torres, operado pela concessionária Torrescar. Quando: início previsto para o começo de fevereiro de 2027. Quanto: subsídio de até R$ 3.948.118,68 em 2027, a R$ 6,65 por quilômetro rodado, conforme o projeto aprovado pela Câmara. Como o morador acompanha: o Portal LivreSom atualizará esta matéria assim que a prefeitura confirmar a data exata de início e os novos horários e trajetos."]
tar["corpo"] = bloco_tar + tar["corpo"]
tar["fontes"] = [{"titulo": "Jornal do Mar — entrevista do prefeito Delci Dimer à Rádio Maristela: Tarifa Zero e Interpraias, 25/12/2026", "slug_curto": "TORRES2026-04"}]
tar["audio"] = tar["slug"] + "-v2.mp3"
audio(tar["audio"], tar["titulo"] + ". " + " ".join(bloco_tar) +
      " Por Máikon Cristian, Portal LivreSom, com informações do Jornal do Mar. Narração: repórter do Portal LivreSom.", VOZ_TRANSITO)

extras = {
 cam["slug"]: cards("📹 Câmeras em Torres — o que foi confirmado", [
   ("📹 40 câmeras novas", "Videomonitoramento com reconhecimento facial pelo programa RS Atento"),
   ("📍 10 pontos", "Quatro câmeras em cada local; pontos ainda em avaliação pela prefeitura"),
   ("💰 R$ 40 mil", "Investimento estadual previsto, sem custo direto para o morador"),
   ("👮 Brigada e Polícia Civil", "Imagens primeiro para as forças de segurança; depois, integração ao sistema municipal")]),
 tar["slug"]: cards("🚌 Tarifa Zero em Torres — o que muda", [
   ("📅 Início de fevereiro de 2027", "Implantação saiu do começo de janeiro, segundo o prefeito Delci Dimer"),
   ("🗺️ Estudo da Fundatec", "Ajustes de horários e trajetos, com linha da Praia da Cal até o trevo de Itapeva"),
   ("💳 Bilhetagem eletrônica", "Prefeitura pretende rastrear veículos e acompanhar a demanda"),
   ("🚧 Interpraias pausada", "2º trecho interrompido; retomada após o recesso e conclusão até fevereiro")])}

for art in (cam, tar):
    p = gp.render_artigo(art, dados)
    ancora = "<p>Atualização — 25/12/2026 hr17:00"
    assert ancora in p, art["slug"]
    p = p.replace(ancora, extras[art["slug"]] + ancora, 1)
    travas(p, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(p, encoding="utf-8")
    print("pagina", art["slug"], len(p))

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in (cam, tar):
    mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    ha[art["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", art["slug"], ha[art["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias", len(dados), "topo", [d["slug"] for d in dados[:3]])
