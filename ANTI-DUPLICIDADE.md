# ANTI-DUPLICIDADE — regra prática do Portal LivreSom

Valendo desde 12/12/2026 (autorização do Maikon). Vale para todas as rotinas que
publicam: edições diárias (00h/06h/09h/12h/15h/18h/21h), coletor horário, urgente
fora de hora, Bom dia AMESC e qualquer agente (Muse, ChatGPT ou outro).
Complementa a ORDEM-MESTRE-EDITORIAL.md (seções 5, 6 e 14) — em conflito, a
Ordem Mestre prevalece.

## Regra central

**Mesmo fato, fontes diferentes = UMA matéria.** Se o fato já foi publicado,
a nova apuração ATUALIZA a matéria original — preservando URL/slug, data
original e histórico de alterações com hora. Nunca criar matéria duplicada
para o mesmo fato só porque outra fonte (prefeitura, veículo concorrente,
assessoria, rede social) publicou depois ou com outro título.

## Checagem obrigatória ANTES de publicar

Antes de criar qualquer matéria nova, conferir nesta ordem:

1. **`noticias.json`** (versão sincronizada da main): procurar por
   - slug igual ou parecido (mesmas palavras-chave, ex.: nome da pessoa,
     obra, evento, km da rodovia);
   - título/resumo com os mesmos termos centrais (pessoa, órgão, local);
   - mesma **cidade** (`cidade`/`cidade_key`) + mesma **data** do fato
     (não só a data de publicação: fato de ontem republicado hoje continua
     sendo o mesmo fato);
   - `fonte_url` igual ou do mesmo comunicado.
2. **Arquivo de coleta** (`coletor-noticias.md` da rotina de coleta horária):
   item já marcado como publicado, pendente ou descartado não volta como
   matéria nova sem fato novo — citar o número do item no Log Mestre.
3. **Log Mestre** (`LOG-MESTRE-PORTAL.md`): edições do dia e do dia anterior,
   para não repetir o que outra rotina/agente já publicou.
4. **Instagram @portal.livresom** (`instagram/log.json`): slug já postado não
   entra de novo no carrossel como se fosse novo.

Busca prática no `noticias.json`: filtrar por 2–3 termos distintivos do fato
(nome próprio + cidade, ou órgão + assunto) sem acento/caixa, nas últimas
72 horas de `data` — e, para fato antigo que ressurge (buscas, obras,
processos), sem limite de data. Se houver candidato, abrir a matéria
existente e comparar: é o mesmo fato, com os mesmos envolvidos, local e
momento? Se sim, é atualização.

## Atualização × fato novo — critérios

É **ATUALIZAÇÃO** (editar a matéria original) quando muda só o estado do
mesmo fato:

- novo número confirmado (vítimas, desaparecidos, valor, prazo, público);
- confirmação/desmentido oficial do que antes era apuração ou alegação;
- desfecho parcial (resgate, prisão, liberação de pista, resultado de jogo
  da mesma partida anunciada);
- correção de nome, local, hora ou dado publicado;
- foto/vídeo oficial melhor do mesmo fato;
- outra fonte relatando o mesmo episódio, mesmo com detalhes a mais.

Como atualizar: manter slug/URL e data original; acrescentar bloco
"**Atualização — DD/MM/AAAA hrHH:MM:** ..." no corpo (e, se o fato mudou de
patamar, ajustar título/resumo sem apagar o histórico); registrar a fonte
nova; se o áudio ficar desatualizado de forma relevante, regravar como
`-v2.mp3` e trocar a meta `portal:audio`; registrar no Log Mestre como
atualização, com o slug. Nunca redatar a matéria para fingir novidade.

É **FATO NOVO** (matéria nova, com link para a anterior) quando:

- episódio distinto, mesmo do mesmo tema/local (outro acidente no mesmo km,
  outra sessão da Câmara, outro jogo do campeonato, nova edição do evento);
- decisão/fato posterior que muda a história (sentença após a prisão já
  noticiada, inauguração após o anúncio da obra) — matéria nova citando e
  linkando a cobertura anterior;
- fato de outra cidade/município, ainda que do mesmo órgão ou programa;
- alerta/boletim novo de série periódica (novo aviso da Defesa Civil/INMET,
  novo relatório de balneabilidade) — cada boletim é um fato, mas sem
  republicar o boletim anterior como novo.

Na dúvida entre atualização e fato novo: **atualizar** e registrar a dúvida
no Log Mestre. Duplicar é o erro pior: quebra URL, divide o leitor e suja
o arquivo.

## Casos especiais

- **Urgente fora de hora:** se o fato urgente já tem matéria, atualizar a
  existente e aplicar o selo 🔴 URGENTE nela; não criar segunda matéria.
- **Bom dia AMESC:** um por dia (`bom-dia-amesc-AAAA-MM-DD`); fato novo
  relevante depois das 06h atualiza o Bom dia do dia ou vira matéria
  própria se for fato novo pelos critérios acima — nunca um segundo
  Bom dia.
- **Matéria fixada da Telemensagem Alpha:** intocável por esta regra; não
  é modelo para duplicar nem atualizar sem ordem do Maikon.
- **Erro publicado:** corrigir na própria matéria com nota de correção e
  hora; nunca apagar a matéria nem publicar "versão certa" duplicada.
- **Fonte concorrente:** notícia de outro veículo sobre fato já publicado
  não gera matéria nova; só entra o que for fato novo confirmado, com
  crédito visível e link, dentro da matéria original.

## Registro

Toda decisão de atualizar em vez de duplicar (e todo descarte por
duplicidade) vai para o Log Mestre da edição: slug atualizado/descartado,
fonte nova e hora. Item da coleta consumido como atualização é marcado
como tal no arquivo de coleta, não como "publicado novo".
