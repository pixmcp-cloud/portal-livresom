# Brasil e Mundo — regra permanente da área especial

Criada por ordem do Maikon em 14/12/2026, com prévia visual aprovada por ele
(fundo azul profundo, dourado, selos BRASIL/MUNDO/ECONOMIA, curadoria dura).

## O que é
Área especial do Portal LivreSom para notícias do Brasil e do mundo
**ultra importantes e muito relevantes**, fora do feed principal da AMESC.
Acesso discreto, como área especial secreta (correção do Maikon,
14/12/2026 18:54): ícone **Brasil e Mundo** dentro da grade do
menu "Mais" (junto de Polícia, Escolas, AMESC, Cidades, Horóscopo,
Vídeos e TV AMESC), no padrão visual dos demais ícones, levando
para `/brasil-e-mundo.html`. Sem botão/pílula chamativa na home. Matérias em `/brasil-e-mundo/<slug>.html`,
dados próprios em `brasil-mundo.json` (separado do `noticias.json`).

## Critério de entrada (curadoria dura)
Só entra fato que muda o país ou o mundo, por exemplo:
- decisão que muda a vida de milhões (STF, Congresso, governo federal);
- tragédia nacional ou mundial de grande escala;
- guerra ou crise internacional grave;
- economia que bate direto no bolso (juros, câmbio, tarifas, emprego);
- seleção brasileira / Copa do Mundo e fato esportivo histórico;
- fato mundial histórico.

Não entra: fofoca, crime comum de outra cidade, política miúda,
polêmica de rede social, notícia regional (essa é do feed AMESC).

## Ritmo e isolamento
- **7 matérias por hora** (ordem do Maikon, 14/12/2026 18:33):
  rodada horária com as 7 mais importantes do Brasil e do mundo,
  mistura Brasil + Mundo + Economia, mantida a curadoria dura acima.
  Mesmo fato já publicado = atualizar a matéria original com bloco
  datado e completar as 7 com fatos novos; nunca inventar para
  bater a meta — se não houver 7 fatos novos verificados, publicar
  os que houver e registrar no Log Mestre.
- **Nunca** entra no feed/home da AMESC, no `noticias.json`,
  no RSS regional (`feed.xml`), no carrossel/Reel de resumo regional
  nem na meta editorial 50/10/40.
- Divulgação própria (Instagram/Facebook/canal) só quando for realmente grande.
- Cada matéria: página própria, capa inédita foto-real/foto-realista
  (nunca desenho), áudio no padrão do Portal (sino 3s + 2s + 1,15x,
  voz exclusiva da sessão — ver abaixo —, fechamento
  "Narração: repórter do Portal LivreSom."),
  fonte creditada com link, assinatura "Por Maikon Cristian — Portal LivreSom",
  linguagem jornalística humana, fato confirmado em fonte confiável
  (2 fontes ou fonte oficial/grande veículo; número só se confirmado).
- Atualizar `brasil-mundo.json`, a página da área e o sitemap a cada entrada;
  registrar no Log Mestre; validações de identidade antes de publicar.

## Capa oficial da sessão (ordem do Maikon, 14/12/2026 18:36)
A arte premium enviada pelo Maikon (hexágono com mapa do Brasil,
"PORTAL LIVRESOM / BRASIL E MUNDO / BY: MAIKON CRISTIAN /
NOTÍCIAS • INFORMAÇÃO") é a capa oficial da sessão: cabeçalho
full-bleed de `/brasil-e-mundo.html` e OG image da área, em
`/capa-brasil-e-mundo-20261214.webp`; o hexágono em `/icone-brasil-e-mundo-20261214.webp` é a referência do ícone da sessão.
Não trocar, recortar nem substituir sem ordem expressa dele.
Ao regenerar a página da área, manter capa, abas e OG image.

## Voz exclusiva da sessão (ordem do Maikon, 14/12/2026 18:45)
Voz oficial e EXCLUSIVA do Brasil e Mundo: **Astonished Cello**
(`avocado_v2:vd2_suave_cello`), masculina muito grave e suave,
amostra 20 das 20 amostras estilo telejornal que o Maikon ouviu
("use a 20"). Toda matéria da sessão é narrada só com ela, no
padrão sino 3s + locução imediata sem silêncio (ordem 14/12/2026 20:14) + 1,15x + fechamento
"Narração: repórter do Portal LivreSom.". Nunca usar esta voz fora
da sessão (feed regional segue com as vozes-âncora por categoria)
nem outra voz dentro da sessão, sem ordem expressa dele.

## Responsivo da sessão — PC, tablet e mobile (ordem do Maikon, 14/12/2026 19:33–19:34)
A página da área e as matérias da sessão são desenhadas para os três
tamanhos, por breakpoint: PC capa larga inteira com respiro, abas em
linha e grade de matérias em 3 colunas; tablet grade em 2 colunas e
menu compacto em uma linha; mobile capa empilhada inteira, abas
tocáveis, lista em 1 coluna e acesso pelo ícone no menu Mais.
Texto/abas nunca sobre a capa oficial. Toda matéria nova da sessão
inclui o CSS de menu PC/tablet em uma linha (mesmo bloco das matérias
da estreia) e passa por auditoria visual PC + tablet + mobile antes
de publicar (regra geral na ORDEM-MESTRE-MUSE.md).

## Sem meta-linguagem na página pública (correção do Maikon, 14/12/2026 19:44)
Nenhum texto público da sessão explica método ou critério ("só o que é
ultra importante", "fora do feed", "sem fofoca/crime comum/política
miúda", "curadoria"): a página mostra capa oficial, abas e matérias,
e pronto. Matéria da sessão nasce sem bloco hero de apresentação.
Critério editorial é regra interna (este arquivo e a rotina), nunca
texto para o leitor. Vale para todo o Portal: linguagem jornalística
humana, sem comentário de IA/método em matéria, página, legenda,
áudio ou canal.

## Banner, Ouvir tudo e Anterior/Próximo (ordens do Maikon, 14/12/2026 19:48–19:49)
Banner das matérias da sessão diz só: "BRASIL E MUNDO — Só o que é
relevante." Nada além disso. Na página da área, ao lado da aba
ECONOMIA: ⏮ Anterior, ▶ Ouvir tudo (playlist dos áudios da sessão
respeitando o filtro ativo, pausar/continuar, sem autoplay) e
Próximo ⏭. Nas matérias, navegação Anterior/Próximo com título no
fim do texto. Toda matéria nova da sessão já nasce com banner e
Anterior/Próximo atualizados (vizinhos na ordem do brasil-mundo.json).
Correção (Maikon, 14/12/2026 19:50): Anterior/Próximo é navegação
por DIA na página da área (‹ Anterior / data / Próximo › junto das
abas e do Ouvir tudo; Próximo desabilitado em hoje; Anterior volta
aos dias com matérias; filtro de categoria e playlist respeitam o
dia selecionado). NÃO é navegação entre matérias — matéria não tem
botão anterior/próxima.

## Player interno único nas próximas matérias

A referência de trabalho é a [regra vigente](LOG-REGRAS-PORTAL.md#padrão-oficial--player-nas-páginas-das-notícias); não reutilizar código de edições antigas para montar o player.

O player compacto é padrão dentro da página da notícia, não na lista,
nos cards, na capa ou na rádio. Depois de conferir que o slug não existe
no catálogo nem no checkout sincronizado, aplique a função abaixo ao
HTML da **nova** matéria antes de gravá-lo. Não rode em matérias antigas,
não substitua o leitor compartilhado e não altere a voz da seção.

```python
from tools.portal_player_noticia import compact_news_player

destino = BASE / "brasil-e-mundo" / f"{a['slug']}.html"
if destino.exists():
    raise ValueError(f"Publicação nova recusada: o slug já existe ({destino.name})")
destino.write_text(compact_news_player(pagina(a, outros)), encoding="utf-8")
```

A página precisa manter a meta `portal:audio` com o MP3 próprio e o script
já existente `leitor-noticias.js` com `defer`. A função só acrescenta os
dois assets da apresentação compacta; tempo, velocidade, pausa, favorito
e leitura do aparelho continuam no leitor original. Ao corrigir notícia
antiga, preserve o player que aquela página já usa. Confira MP3, controles
e o layout da matéria em celular, tablet e PC antes de enviar.
