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
