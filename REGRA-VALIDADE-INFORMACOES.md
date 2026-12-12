# REGRA DE VALIDADE DE INFORMAÇÕES — Portal LivreSom

Autorização do Maikon em 2026-12-12. Vale para todas as edições (00h, 06h, 09h, 12h,
15h, 18h, 21h) e para qualquer publicação fora do cronograma. Complementa a
ORDEM-MESTRE-EDITORIAL.md; em conflito, prevalece a Ordem Mestre.

## Princípio

Informação com prazo nunca pode parecer atual depois de vencida. Alerta
meteorológico, interdição de via, evento, emergência, plantão, prazo de
inscrição/adesão e serviço temporário têm validade explícita — no título ou
subtítulo, no corpo e, quando a matéria é o aviso em si, numa caixa de validade
logo abaixo da data de publicação.

## Como aplicar em cada edição

1. **Ao publicar** matéria de alerta/interdição/evento/emergência: registrar
   início e fim da validade com data (e hora, quando a fonte informar). Nunca
   inventar hora de término que a fonte não deu — nesse caso, validade é o dia
   final ("até terça-feira, 15/12/2026").
2. **Caixa de validade** na página da matéria, logo após a data:
   `⏳ Validade deste alerta: de <início> a <fim> (<fonte>). Depois disso,
   considere encerrado e confira a atualização mais recente.`
3. **A cada edição**, varrer os avisos vigentes exibidos (home do dia, agenda,
   matérias de alerta dos últimos 3 dias): o que venceu sai de destaque/agenda
   ou ganha a marca **"Alerta encerrado"** na página — nunca continua como atual,
   nunca é apagado (arquivo permanente preservado, conforme a Ordem Mestre).
4. **Agenda (agenda.html)**: só evento futuro ou em andamento, cada card com
   `data-validade-ate="AAAA-MM-DD"` e a data visível; vencido sai da agenda na
   edição seguinte ao vencimento. Plantão/farmácia/maré só com fonte oficial e
   data de validade.
5. **Urgente (`urgente: true`)**: só enquanto vigente; vencido o fato, retirar o
   selo na edição seguinte e marcar encerrado se a página for o aviso.
6. **Atualização de alerta vigente** (prorrogação, cancelamento, novo boletim):
   publicar matéria nova ou atualizar identificando a mudança, preservando data
   e histórico da original — nunca reescrever a validade em silêncio.
7. **RSS/sitemaps**: regenerar a cada edição junto com a publicação (ver Log
   Mestre): `python3 tools/gerar-feed.py --limite 50` a partir do
   `noticias.json` sincronizado da main, incluindo `feed.xml` no mesmo commit
   da edição.

## Conferência rápida (checklist da edição)

- [ ] Algum alerta/interdição/evento de edições anteriores venceu?
- [ ] Agenda só tem eventos futuros/em andamento, com validade visível?
- [ ] Matéria nova de aviso tem caixa de validade com fonte?
- [ ] `feed.xml` regenerado e incluído no commit da edição?
