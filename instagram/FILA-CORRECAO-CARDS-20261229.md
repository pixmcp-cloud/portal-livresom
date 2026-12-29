# Fila de correção de cards — 29/12/2026 (reclamação do Maikon 14:45/14:47)

## Causa
Geradores ad-hoc `gerar-cards.py` copiados por pauta com `card(..., foto=False)`:
cards 2/3 saíam com metade superior de cor chapada vazia, texto embaixo e
emoji no título virando quadrado (fonte DejaVu sem emoji).
TRAVA aplicada 29/12: `assert foto` (TRAVA-CARD-SEM-FOTO) em 12 gerar-cards.py;
card sem foto real ocupando >=55% da altura = BLOQUEADO. Sem emoji dentro da imagem.
Cards premium do `gerar-post.py` (rodadas) e colunas/financeiro/shows: OK na auditoria.

## Corrigidos prontos, aguardando republicação (conector 429 Daily Limit em 29/12 ~15h)
1. CERSUL — antigo https://www.instagram.com/p/Dhik1peDwlR/ (arquivar; ID não resolvido
   pelo conector, post via site ainda fora do índice; archive com ID decodificado
   retornou "This media was deleted")
   Novo pronto: cersul-sorteio-20261229/card-01-capa-v2-limpo.jpg, card-02-v2-limpo.jpg,
   card-03-v2-limpo.jpg, story-v2-limpo.jpg, legenda-v2.txt (@cersul.internet)
   Story antigo com blur gigante: arquivar antes de publicar o story-v2 (não duplicar).
2. Meleiro transmissão de cargo — antigo no @portallivresom (legenda "MELEIRO prefeito
   Anderson Scarduelli Nino..."), arquivar; ID idem fora do índice do conector.
   Novo pronto: meleiro-transmissao-20261229/card-0{1,2,3}*-v2-limpo.jpg, story-v2-limpo.jpg,
   legenda-v2.txt (@prefeiturameleiro). Imagem: convite oficial Prefeitura/divulgação
   inteiro (foto real de prefeito/prefeitura não localizada em fonte oficial utilizável).

## Auditoria 28–29/12 — ruins publicados (arquivar + republicar corrigido, nesta ordem)
29/12: Palio/ônibus p/DhiZJrsncOI (card 3 serviço chapado; 1/2 blur) ·
Timbé p/DhiI6L6G3a8 · Sombrio 73 p/DhiFNVaG7EY · Bombeiros Nova Veneza p/DhiFDZbm3aw ·
Cooperja p/Dhh_WPLCex- (cards 2/3 metade vazia em todos)
28/12: Santa Rosa p/Dhg0F3rkYR2 · Arena GWP p/DhgrfvYEcOh · Coleta Gaivota p/DhgrVQ2kZhT
Pastas com mesmo defeito sem confirmação de publicação nessa arte (conferir antes):
materias-1217-20261228 (CDL/Gaivota/Timbé, emoji quadrado), gaivota-ordens-20261228,
praiao-cacamba-20261228, turvo-faltas-20261228 (versões premium saíram nas rodadas).
Bons (não mexer): Colunas p/DhiYu1sRQRy, Torres tirzepatida p/DhiBtbTifzL,
rodadas 28/12 (gerar-post.py), Financeiro 28/12, Shows 28/12, Bom Dia Reel 29/12.

## Pendências
- Arquivar antigos + publicar corrigidos SÓ @portallivresom quando o limite liberar
  (ou pelo site/Business Suite), sem duplicar, conferindo perfil (403 pode ser falso).
- Comentário fixado exato em cada republicação (app): 
  https://portal.livresom.com essas e outras noticias no Portal LivreSom

## Atualização 29/12 ~15h20 — todos os corrigidos prontos, rota SITE pendente de navegador
- Meleiro v3 (sem frase cortada; convite inteiro/título/data, fundo claro):
  meleiro-transmissao-20261229/card-01-capa-v3-limpo.jpg, card-02-v3-limpo.jpg,
  card-03-v3-limpo.jpg, legenda-v3.txt (@prefeiturameleiro). NÃO usar v2.
- 8 da auditoria refeitos premium v2 (foto/arte principal, sem metade vazia,
  sem emoji na imagem, metadados limpos, conferidos em contact sheet):
  Palio/ônibus edicao-0900-20261229/*-v2-limpo.jpg + legenda-v2.txt (rodada 12h);
  Timbé timbe-verao-20261229/*-v2-limpo.jpg; Sombrio 73 sombrio-73-20261229/*-v2-limpo.jpg;
  Bombeiros bombeiros-nova-veneza-20261229/*-v2-limpo.jpg;
  Cooperja cooperja-pomar-20261229/*-v2-limpo.jpg;
  Santa Rosa santa-rosa-prestacao-20261228/*-v2-limpo.jpg;
  Arena gaivota-arena-verao-20261228/*-v2-limpo.jpg;
  Coleta gaivota-coleta-20261228/*-v2-limpo.jpg. Legenda-v2.txt em cada pasta.
  Gerador: instagram/gerar-correcao-premium-20261229.py;
  prova visual: instagram/contact-correcao-premium-20261229.jpg.
- CERSUL v2 segue pronto (cards+story+legenda-v2).
- PENDENTE (navegador logado, conta SOMENTE @portallivresom maior): arquivar
  antigos e republicar corrigidos um por vez conferindo perfil, ordem:
  CERSUL Dhik1peDwlR (+story ruim antes do story-v2 com link), Meleiro,
  Palio DhiZJrsncOI, Timbé DhiI6L6G3a8, Sombrio DhiFNVaG7EY,
  Bombeiros DhiFDZbm3aw, Cooperja Dhh_WPLCex-, Santa Rosa Dhg0F3rkYR2,
  Arena DhgrfvYEcOh, Coleta DhgrVQ2kZhT. Se a conta barrar por limite/spam,
  parar e registrar onde parou. Comentário fixado home exato em cada um se der.

## CONCLUSÃO 29/12 — correção publicada (só @portallivresom maior, pelo site)
- Maikon flagrou CERSUL com metade verde vazia/emoji quadrado e Meleiro com
  metade azul vazia. Auditoria de 85 cards achou 8 outros ruins. Causa:
  geradores com `foto=False`; trava TRAVA-CARD-SEM-FOTO aplicada.
- Republicados só no @portallivresom (conta maior) pelo site, com comentário
  da home postado em cada um; fixar pendente pelo app (web sem opção):
  1. CERSUL https://www.instagram.com/p/DhissoVB-nF/ (antigo Dhik1peDwlR ausente)
  2. Meleiro https://www.instagram.com/p/Dhis9XehgUc/ (antigo ausente)
  3. Palio/ônibus https://www.instagram.com/p/DhitSm2BBLU/
  4. Timbé https://www.instagram.com/p/Dhith9nhBIc/
  5. Sombrio 73 https://www.instagram.com/p/DhityNPh_AD/
  6. Bombeiros https://www.instagram.com/p/DhiuBh0BkKM/
  7. Cooperja https://www.instagram.com/p/DhiuSxeB9Zk/
  8. Santa Rosa https://www.instagram.com/p/DhiuhQfhCw3/
  9. Arena https://www.instagram.com/p/DhiuwJXBqg-/
  10. Coleta https://www.instagram.com/p/Dhiu-6lBUvz/
  (os 8 antigos da auditoria excluídos pelo web, sem opção de arquivar)
- Story CERSUL em execução separada — desfecho não registrado aqui.
