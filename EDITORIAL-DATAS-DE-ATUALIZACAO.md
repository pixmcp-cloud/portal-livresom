# Datas de atualização editorial

Para correções e acréscimos relevantes em matérias, registre a data real no corpo, por exemplo **Atualização — 20/12/2026 às 15:00:** ou **Nota de correção — 20/12/2026:**. Use dia, mês e ano. Registre a hora de Brasília quando existir; não converta data sem hora em meia-noite.

- Mantenha a publicação original (`datePublished` e, se a página estiver na janela normal, `news:publication_date`). Correção não é nova publicação nem motivo para voltar ao sitemap de notícias.
- Alinhe `dateModified` da matéria com a atualização real e `lastmod` da mesma URL em `sitemap.xml`. Um `lastmod` só com data deve usar o dia correspondente em Brasília.
- Antes de publicar, rode `python3 tools/verify_portal.py` no fluxo existente. A verificação independe dos outros diagnósticos e uma divergência nova falha com a URL e o campo específico. Também se pode rodar apenas `python3 tools/editorial_update_dates.py`.
- Notas em cards relacionados não valem como atualizações do artigo. A checagem atual cobre notas datadas no corpo editorial; não tenta inferir a data de uma edição sem marcador.
- `python3 tools/editorial_update_dates.py --full` inclui a dívida legada. O inventário não muda o acervo nem autoriza esconder regressão. Uma edição no texto de matéria inventariada deve corrigir os campos antes de publicar; não acrescente exceções para novas falhas. A checagem não altera capa, feed, conteúdo, XML nem solicita indexação.
