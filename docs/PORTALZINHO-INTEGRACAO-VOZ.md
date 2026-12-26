# Portalzinho — voz direta (QA)
O MediaRecorder guarda somente os chunks da sessão em memória. Clique para gravar, o gráfico mede o áudio real, e ao parar a gravação (inclusive limite de 60 segundos), o blob original é encaminhado uma única vez ao adaptador. Não há player, URL temporária, persistência ou upload de arquivo por outra via.

## Contrato do adaptador da Muse
Disponibilizar **antes do primeiro clique** `window.PortalzinhoMuse.sendVoice = async ({audio, mimeType, signal}) => { ... }`.
- `audio`: Blob original, sem transcodificação ou base64. `mimeType`: tipo retornado pelo navegador (WebM Opus, MP4 ou Ogg Opus).
- `signal`: AbortSignal propagado para a requisição, para fechar o painel sem aguardar.
- A implementação deve conectar a rota real do Portal, por backend autorizado; não embutir chaves no frontend. Preferir POST multipart/form-data e HTTPS.
- Retornar `{accepted: true, text: "Resposta real com informação confirmada"}` somente quando o servidor confirmar o recebimento. Em caso de falha, rejeitar a promessa ou retornar `{accepted: false}`.
- A aplicação apresenta envio confirmado apenas quando `accepted === true`. Sem adaptador, mostra claramente que capturou, mas não transmitiu.
- Não há resposta de áudio nem transcrição simulada no QA.

Teste local: `node tests/voice-direct.test.mjs`. GLB V7b preservado byte a byte.

## Conta e histórico (QA 26/12/2026)
- Banner público; perguntas exigem sessão PHP autenticada existente (`ls_current`) e X-LS-CSRF.
- GET /portalzinho-api.php?action=history retorna apenas histórico da conta atual, data/hora, contador/limite e token CSRF, sem cache; HTTP 401 sem login.
- POST com texto/voz valida a sessão e CSRF antes de qualquer chamada à Muse. Mantém o limite existente de 10 perguntas, agora por conta (dia de São Paulo), com reserva atômica. HTTP 429 para limite.
- Arquivos privados, fora de public_html, em `livresom-login-qa-20261216/portalzinho-history`, nome hash do sub; arquivo e lock 0600, diretório 0700. Histórico de 30 dias, até 300 registros, removidos os antigos quando a conta acessa o recurso. Não guarda e-mail, nome, IP ou gravações.
- A voz da API Muse atualmente não devolve transcrição separada; neste caso registra "Pergunta por voz" + resposta. Não mudar nem repetir chamadas pagas para preencher esse campo.
- O navegador não persiste histórico/CSRF em localStorage, apaga dados do dialog ao fechar e reconsulta a sessão. A política de privacidade inclui o novo tratamento.
- Publicação depende de revisão pela Muse do proxy e teste com sessão real de QA. O armazenamento privado e a conta real não são acessados nos testes isolados.

- Perguntas explicitamente comparativas sobre o Portalzinho/portais recebem os bordões aprovados localmente; o retorno inclui fixedPhrase=melhor_portal ou concorrencia. Notícias que mencionem concorrentes não são desviadas para bordão, e todo pedido continua exigindo sessão/cota/histórico.
