#!/usr/bin/env python3
"""Edição das 20h de 20/12/2026: SAER Sul nova (521) + Jet Waves desfecho (520) + Minotto diplomação (523), mesmas URLs."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_POLICIA = "avocado_v2:vdc_5723_pt_br_2324b424"   # Stalwart Gong
VOZ_ESPORTE = "avocado_v2:vdc_13210_pt_br"           # Bantering Waterfall
VOZ_POLITICA = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"  # Irked Stewpot

def audio(slug, titulo, corpo, voz, sufixo=""):
    nome = slug + sufixo + ".mp3"; mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return nome
    bruto = mp3.with_name(".bruto-" + nome)
    texto = titulo + ". " + " ".join(corpo).replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz divergente: " + x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size); return nome

SAER = "saer-sul-445-missoes-178-resgatadas-retrospectiva-2026-policia-civil"
JET = "torres-jet-waves-sul-americano-praia-dos-molhes-19-20-dezembro"
DIP = "ze-milton-tiago-zilli-diplomacao-64-eleitos-sc-florianopolis"

raw = sorted((BASE / "capas-raw-20h-20261220").glob("*.webp"))[0]
im = Image.open(raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
dst = BASE / "images" / (SAER + ".webp")
for q in (84, 78, 72, 66, 60, 54, 48):
    im.save(dst, "WEBP", quality=q, method=6)
    if dst.stat().st_size <= 120000: break
print("capa", dst.name, dst.stat().st_size)

saer_corpo = [
 "O helicóptero do SAER Sul, o Serviço Aeropolicial da Polícia Civil de Santa Catarina, fechou a retrospectiva de 2026 com 445 missões realizadas e 178 pessoas resgatadas. O balanço foi divulgado pela própria unidade neste domingo (20) e reúne o trabalho das equipes policiais e aeromédicas ao longo do ano no sul do estado.",
 "Do total de missões, 249 foram aeromédicas e 62 de apoio policial. A unidade atendeu 64 municípios e 26 órgãos, com mais de 394 horas de voo, segundo o balanço do SAER Sul.",
 "O número confirma a aceleração do serviço na reta final do ano: até novembro, a Polícia Civil contabilizava 407 missões do SAER em 2026, sendo 227 atendimentos aeromédicos, 138 ocorrências policiais e 42 missões de apoio a outros órgãos, conforme balanço oficial da instituição divulgado na sexta-feira (18).",
 "Entre os investimentos do ano, a Polícia Civil destacou a construção da sede própria da unidade no Aeroporto Diomício Freitas, em Forquilhinha, no sul do estado, com R$ 2,5 milhões. A parceria com a Secretaria de Estado da Saúde garantiu R$ 8,6 milhões em repasses desde 2024 para custear as atividades aeromédicas, sendo R$ 5 milhões somente em 2026.",
 "Serviço — onde: o SAER Sul atende o sul de Santa Catarina, incluindo os municípios da AMESC, com base na região de Criciúma e nova sede no Aeroporto Diomício Freitas, em Forquilhinha. Quando: balanço das missões de 2026 divulgado neste domingo, 20 de dezembro. Como o morador acessa: o acionamento é feito pelos órgãos de emergência e de saúde — em emergência, ligue 190 (Polícia Militar), 192 (SAMU) ou 193 (Bombeiros).",
 "Por Maikon Cristian — Portal LivreSom, com informações do SAER Sul e da Polícia Civil de Santa Catarina. Narração: repórter do Portal LivreSom.",
]

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == SAER for d in dados), "duplicidade SAER"

saer = {
 "slug": SAER,
 "titulo": "SAER Sul fecha 2026 com 445 missões e 178 pessoas resgatadas no sul de SC",
 "subtitulo": "Balanço divulgado neste domingo pela unidade aeropolicial da Polícia Civil soma 249 missões aeromédicas, 64 municípios atendidos e mais de 394 horas de voo",
 "resumo": "O SAER Sul divulgou neste domingo (20) a retrospectiva de 2026: 445 missões, 178 pessoas resgatadas, 64 municípios atendidos e mais de 394 horas de voo no sul de SC",
 "cidade": "Criciúma", "cidade_key": "criciuma",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-20", "hora": "20:00", "ordem": 329,
 "img_alt": "Helicóptero de resgate aeromédico içando maca com socorrista sobre cidade do sul catarinense ao entardecer",
 "fonte_nome": "SAER Sul e Polícia Civil de Santa Catarina",
 "label": "Polícia · Criciúma · 20/12, 20:00",
 "corpo": saer_corpo,
 "imagem": SAER + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "audio": audio(SAER, "SAER Sul fecha 2026 com 445 missões e 178 pessoas resgatadas no sul de Santa Catarina", saer_corpo, VOZ_POLICIA),
}

jet = next(d for d in dados if d["slug"] == JET)
jet_update = ("Atualização — 20/12/2026 hr20:00: Bruno Jacob é o campeão da categoria Stand Up Pro da quinta etapa do Campeonato Sul-Americano de Jet Waves, encerrada neste domingo (20) na Praia dos Molhes, em Torres. No pódio da categoria principal, Matheus Pereira ficou em segundo e Pino Peralta, em terceiro. No Sit Down, o título ficou com Arthur Medina, seguido de Jorge Pereira e Elcio Apolinário. No Stand Up Amador, venceu Pino Peralta, com Matheus Pereira em segundo e Danilo Fantini em terceiro, segundo o perfil Torres Eu Amo Eu Cuido, que acompanhou as disputas na Praia dos Molhes. A etapa reuniu pilotos brasileiros e competidores de Argentina, Uruguai e França no fim de semana, com entrada gratuita e organização da Associação Riograndense de Jet Ski.")
if not jet["corpo"][0].startswith("Atualização — 20/12/2026 hr20:00"):
    jet["corpo"] = [jet_update] + jet["corpo"]
jet["label"] = "Esporte · Torres · 12/12, 15:00 · atualizado 20/12, 20:00"
jet["audio"] = audio(JET, "Torres: Bruno Jacob vence o Stand Up Pro do Sul-Americano de Jet Waves na Praia dos Molhes", jet["corpo"], VOZ_ESPORTE, sufixo="-v3")

dip = next(d for d in dados if d["slug"] == DIP)
dip_update = ("Atualização — 20/12/2026 hr20:00: entre os 40 deputados estaduais diplomados pelo TRE-SC na sexta-feira (18), no Centro Integrado de Cultura, em Florianópolis, está o deputado regional Rodrigo Minotto, do PDT, reeleito com 27.918 votos, segundo dados do TSE. Minotto aparece na lista oficial de diplomados do Tribunal Regional Eleitoral de Santa Catarina e toma posse para o mandato de 2027 a 2031 no dia 1º de fevereiro de 2027, na Assembleia Legislativa. O deputado já destinou emendas para municípios da região, como Praia Grande, e segue como uma das vozes do sul catarinense na ALESC ao lado de Zé Milton e Tiago Zilli.")
if not dip["corpo"][0].startswith("Atualização — 20/12/2026 hr20:00"):
    dip["corpo"] = [dip_update] + dip["corpo"]
dip["label"] = "Política · Sombrio · 18/12, 19:55 · atualizado 20/12, 20:00"
dip["audio"] = audio(DIP, dip["titulo"], dip["corpo"], VOZ_POLITICA, sufixo="-v3")

dados = [dados[0], saer] + [d for d in dados[1:] if d["slug"] != SAER]
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

CSS = """<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>"""
def grupo(tit, cards):
    return f'<h2 class="pl-servico-titulo">{H.escape(tit)}</h2><div class="pl-servico-cards">' + "".join(
        f'<div class="pl-servico-card"><b>{H.escape(b)}</b><span>{H.escape(s)}</span></div>' for b, s in cards) + "</div>"

cards_saer = CSS + grupo("🚁 SAER Sul — retrospectiva 2026", [
 ("445 missões", "Total realizado ao longo de 2026, até o balanço deste domingo (20)"),
 ("178 resgatadas", "Pessoas resgatadas pelas equipes policiais e aeromédicas"),
 ("249 aeromédicas", "Missões de atendimento aeromédico no ano"),
 ("62 de apoio policial", "Missões de apoio a operações policiais"),
 ("64 municípios", "Cidades atendidas no sul de Santa Catarina, incluindo a AMESC"),
 ("394+ horas de voo", "Mais de 394 horas de voo e 26 órgãos atendidos")])
cards_jet = CSS + grupo("🏆 Jet Waves em Torres — pódios da 5ª etapa", [
 ("Stand Up Pro", "🥇 Bruno Jacob · 🥈 Matheus Pereira · 🥉 Pino Peralta"),
 ("Sit Down", "🥇 Arthur Medina · 🥈 Jorge Pereira · 🥉 Elcio Apolinário"),
 ("Stand Up Amador", "🥇 Pino Peralta · 🥈 Matheus Pereira · 🥉 Danilo Fantini"),
 ("Praia dos Molhes", "Etapa encerrada neste domingo (20), com entrada gratuita")])

for art, cards in ((saer, cards_saer), (jet, cards_jet), (dip, "")):
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1, art["slug"]
    if cards:
        idx = pagina.find("</p>", pagina.find(art["corpo"][0][:40])); assert idx > 0, art["slug"]
        pagina = pagina[:idx+4] + cards + pagina[idx+4:]
    (BASE / "noticias" / (art["slug"] + ".html")).write_text(pagina, encoding="utf-8")
    print("pagina ok", art["slug"], len(pagina))
print("OK")
