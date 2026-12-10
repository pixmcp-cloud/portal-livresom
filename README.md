# Portal LivreSom — base oficial reconciliada

O GitHub é a origem oficial de publicação. A versão homologada na Hostinger foi incorporada em 10/12/2026, preservando os 40 registros anteriores e recuperando Salvetti (41 registros, 43 elementos na home, 17 filtros por cidade).

## Regra permanente para Muse e demais agentes

Antes de editar, sincronizar com a branch main atual e conferir a versão publicada. Não reconstruir o portal a partir de uma base antiga. Preservar identidade, cabeçalho, rodapé, menu, CSS, logotipos, favicon, filtros, páginas e mídias existentes. Alterar somente notícias e metadados editoriais. Não apagar URLs antigas. A reportagem Salvetti tem fotos, vídeo e crédito ao jornalista Jorge Pimentel; manter os dois endereços.

Antes de publicar, executar `python tools/verify_portal.py` na raiz. Se falhar, bloquear publicação. Não alterar o manifesto para contornar a validação. Comparar o diff e testar desktop, celular e compartilhamento. Publicar apenas os arquivos necessários; preservar histórico e backups. Após publicação, validar o site e registrar o commit. O manifesto é referência mínima: notícias adicionadas posteriormente também devem permanecer preservadas.

Se houver um gerador ou automação fora deste repositório, incorporar esta versão a seus templates e executar o verificador sobre a saída antes de publicar. O script não intercepta publicações externas por si só.

## Checkpoint

Base anterior: ab578a8. Correções provenientes da restauração homologada V2, em 10/12/2026. Mantidos os registros anteriores sem alteração e as imagens já versionadas; adicionados arquivos oficiais e a reportagem recuperada. Sitemaps incluem a URL canônica Salvetti. Nenhum novo repositório ou reescrita de histórico.
