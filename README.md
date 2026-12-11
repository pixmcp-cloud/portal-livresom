# Portal LivreSom — base oficial reconciliada

O GitHub é a origem oficial de publicação. A versão homologada na Hostinger foi incorporada em 10/12/2026, preservando os 40 registros anteriores e recuperando Salvetti (41 registros, 43 elementos na home, 17 filtros por cidade).

## Regra permanente para Muse e demais agentes

Antes de editar, sincronizar com a branch main atual e conferir a versão publicada. Não reconstruir o portal a partir de uma base antiga. Preservar identidade, cabeçalho, rodapé, menu, CSS, logotipos, favicon, filtros, páginas e mídias existentes. Alterar somente notícias e metadados editoriais. Não apagar URLs antigas. A reportagem Salvetti tem fotos, vídeo e crédito ao jornalista Jorge Pimentel; manter os dois endereços.

Antes de publicar, executar `python tools/verify_portal.py` na raiz. Se falhar, bloquear publicação. Não alterar o manifesto para contornar a validação. Comparar o diff e testar desktop, celular e compartilhamento. Publicar apenas os arquivos necessários; preservar histórico e backups. Após publicação, validar o site e registrar o commit. O manifesto é referência mínima: notícias adicionadas posteriormente também devem permanecer preservadas.

Se houver um gerador ou automação fora deste repositório, incorporar esta versão a seus templates e executar o verificador sobre a saída antes de publicar. O script não intercepta publicações externas por si só.

## Checkpoint

Base anterior: ab578a8. Correções provenientes da restauração homologada V2, em 10/12/2026. Mantidos os registros anteriores sem alteração e as imagens já versionadas; adicionados arquivos oficiais e a reportagem recuperada. Sitemaps incluem a URL canônica Salvetti. Nenhum novo repositório ou reescrita de histórico.

## Aba Tempo — teste autorizado
Tempo abre /tempo.html. Preserve os quatro arquivos tempo.html, tempo.css, tempo.js e tempo-api.php; a verificacao protege seus hashes. Modo demonstracao sinalizado, 16 cidades, 10 animacoes, 24 horas e 7 dias simulados. A fonte real MET Norway esta preparada, mas desativada ate o titular ler e aceitar os termos em https://docs.api.met.no/doc/TermsOfService . A ativacao requer PORTAL_MET_ENABLED=1 no ambiente PHP e homologacao da consulta e cache. Nao habilite por iniciativa editorial. A pagina de teste tem noindex. O menu e as noticias existentes permanecem intactos.

## Log Mestre obrigatório
ChatGPT, Muse e demais agentes devem ler e atualizar [LOG-MESTRE-PORTAL.md](LOG-MESTRE-PORTAL.md) a cada ação, conforme seu procedimento permanente. Não apagar entradas anteriores. Incluir registro no mesmo PR/commit da mudança e acrescentar validação pública depois. Não armazenar credenciais. A obrigação é operacional e deve ser incorporada ao gerador externo do Muse.
