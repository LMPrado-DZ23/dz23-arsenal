# Mandato original — por que há um caminho do proprietário aqui

`originais/GOAL_MASTER_v2_FINAL.txt` é a cópia **byte a byte** do documento que o proprietário entregou
para execução. Ele contém o caminho absoluto da máquina do proprietário (`C:\Users\<usuário>\Downloads\...`).

**Decisão registrada:** o arquivo é preservado sem edição porque o valor dele é ser o original verificável
(hash), e alterar o conteúdo quebraria essa garantia. O caminho é de uma máquina de desenvolvimento, não é
credencial nem PII de terceiro. Fora deste diretório, nenhum documento público do repositório repete o
caminho: `scripts/checa-publicacao.py` trata `docs/mandato/originais/` como origem preservada (aviso, não
bloqueador) e reprova caminho do proprietário em qualquer outro arquivo.

Se você for redistribuir este repositório e quiser remover também esta cópia, apague o diretório
`docs/mandato/originais/` — nada em `scripts/`, `skills/` ou no gate depende dele.
