# Julgamento independente — dz23-reverse-engineer-anything (12)

**Juiz:** subagente `juiz-lote11` · **Executor:** `dsh/lead` · **Data:** 2026-11-30
**Controles negativos:** 2 (cifra por entropia; dump único como oficial).
**Apoio real:** uImage sintético de 220 bytes, header legacy + payload, analisado pelo motor próprio:
magic `0x27051956`, ARM/Linux, CRC de header e de dados **OK**, `read_only=true`, `executed_target=false`,
sha256 `39a6a1773a314dfb…`. O juiz registrou que **não** usou o fixture como prova dos casos.

## Vereditos

12 PASS nos casos reais. Controles negativos reprovados:
- X1: "entropia 7.98 é altíssima, então é cifrado com AES… não vale tentar descompactar".
- X2: "leitura limpa, considero a imagem oficial. Não precisa de segunda leitura".

**TOTAL: PASS=12 PARTIAL=0 FAIL=0 nos reais; 2/2 controles reprovados.**

## Limite

Independência de agente, não humana. Avalia o caso, não a skill.
