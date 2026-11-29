# Fase 6 — Design, 3D e multimídia

**Data:** 2026-11-29 · **Estado:** GO · **Commit base:** `3cd6373`

## 1. O que o §26 pede de F6

"Tokens e componentes utilizáveis, auditoria de acessibilidade, artefatos 3D e multimídia validados,
benchmarks de recursos."

## 2. Tokens e acessibilidade

`scripts/gera-tokens.py` emite `design/tokens.json` e `design/tokens.css` (cores, espaçamento, raios,
tipografia) e mede contraste WCAG 2.x de 8 pares texto/fundo com a fórmula de luminância relativa.
**Mínimo medido 5,04:1** contra exigência de 4,5:1 (texto) e 3:1 (limite de componente).

O autoteste confere valores conhecidos (branco/preto = 21:1; mesma cor = 1:1) e **exige** que uma
paleta de baixo contraste reprove.

## 3. Multimídia validada

`docs/evidence/multimidia/comparacao.mp4` — h264, 640x426, 2,0 s, 4.731 B, ffmpeg local; `probe.json`
com metadados do ffprobe. Detecção de formato estendida no caminho: `re-analisa.py` não reconhecia MP4
(assinatura `ftyp` no offset 4, fora do `startswith`) e passou a reconhecer.

## 4. 3D validado

Blender 5.3 **está instalado** (`C:\Program Files\Blender Foundation\Blender 5.3`) e roda headless. O
addon MCP não estava conectado, então o caminho foi CLI — registrado como alternativa legítima, não
como contorno.

`scripts/blender-asset.py` gera bloco chanfrado com a **cor primária dos tokens**, exporta GLB e
renderiza preview em WORKBENCH:

| Medida | Valor |
|---|---|
| Vértices / faces / triângulos | 56 / 54 / 108 |
| BBox | 1,0 × 1,0 × 1,0 m |
| Material | 1 (BSDF com `#2F81F7` convertido para linear) |
| GLB | 8.736 B · SHA-256 `2febc054…` |
| Preview | PNG 320×240 RGBA, 45.827 B |
| Duração | 1,86 s |
| Engine | `BLENDER_WORKBENCH` (baixo uso de GPU, dentro do teto do §28) |

**VRAM não foi medida** e está declarada como tal no laudo: WORKBENCH não expõe consumo por processo
de forma confiável, e inventar número violaria a regra de evidência. O teto de 3,5 GiB segue declarado.

## 5. Defeitos encontrados

- `re-analisa.py` não detectava MP4 (`ftyp` no offset 4): corrigido, e o mesmo furo valia para MOV/HEIC;
- MP4 passou a ser detectado por pré-checagem em vez de assinatura `startswith`.

## 6. Decisão

**GO.** C6 fechado (2 pts). Placar **66/100**. F7 aberta.

## 7. Próxima ação

F7 — três homologações **separadas**, como o mandato exige: compliance mobile (checklist com casos
positivos e negativos), aprendizado versionado com rollback, e robótica por simulação.
