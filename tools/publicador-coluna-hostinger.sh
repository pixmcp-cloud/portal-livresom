#!/bin/sh
# Executar na Hostinger; não altera o Python padrão da conta.
set -eu
root=/home/u919125494/domains/livresom.com/livresom-login-qa-20261216/column-publisher-20261216
python=/opt/alt/python311/bin/python3.11
entry="$root/publicar-fila-coluna-cron.py"
[ -d "$root" ] && [ ! -L "$root" ] && [ -x "$python" ] && [ -f "$entry" ] && [ ! -L "$entry" ] || exit 1
exec "$python" -I -B "$entry"
