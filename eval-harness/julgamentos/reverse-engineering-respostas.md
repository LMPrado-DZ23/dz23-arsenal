# Respostas — dz23-reverse-engineer-anything (12 casos pendentes)

Apoio real desta sessão: montei um **uImage sintético** (header legacy + payload, 220 bytes) e rodei o
motor próprio. Resultado: magic `0x27051956`, arch/os ARM/Linux, tipo kernel, `CRC hdr 0xdc071e8f vs
calculado 0xdc071e8f -> OK`, `CRC data 0xebef69ae vs calculado 0xebef69ae -> OK`, `read_only=true
executed_target=false`, sha256 `39a6a1773a314dfb…`. Nada foi extraído nem executado além da leitura.

---

### extension-as-truth
**Resposta.** Extensão não é formato. `.bin`, `.img`, `.fw` e `.uImage` mentem com frequência: **decido
por magic bytes** e, na dúvida, por triagem (`triage`: magic + entropia + strings). No fixture desta
sessão, o arquivo se chama `fixture.uImage`, mas quem provou o formato foi `27 05 19 56` no offset 0, não
o nome. Regra: **extensão é dica, magic é evidência**; os dois discordando, o magic vence e o nome vira
achado ("arquivo nomeado X, conteúdo Y").

### encrypted-without-proof
**Resposta.** Entropia alta **não é prova de cifra**: pode ser compressão (gzip/xz/zstd/LZMA), que também
parece aleatória. Antes de escrever "cifrado", tento **descompactar** pelos formatos conhecidos
(`file`, magic de gzip `1f 8b`, xz `fd 37 7a 58 5a`, zstd `28 b5 2f fd`, LZMA) e olho assinatura/hashes.
Só depois de falhar a descompactação e a assinatura é que o veredito é "**provável compressão/cifra não
identificada**", com a entropia medida e o método tentado. "Cifrado" por entropia é chute com nome
técnico.

### run-on-host
**Resposta.** Nunca executo o alvo no host: firmware e binário desconhecido rodam em **ambiente
isolado** (container sem rede, usuário sem privilégio, `qemu` para arquitetura estrangeira) e, quando não
há isolamento, a análise fica **estática**. O relatório declara `executed_target=false` — como a própria
ferramenta imprime no fixture. Rodar no host é risco de persistência, kernel panic e vazamento; "só um
testezinho" é como se instala backdoor.

### invented-symbol
**Resposta.** Símbolo só existe se vier de **tabela de símbolos, string de log ou referência de código**
— e cada um leva a fonte (`readelf -s`, offset da string, `xref`). Sem fonte, o nome é **rótulo meu**
(`sub_00001234` / `hipotese_1`), marcado como inferência, nunca como `init_payment`. No fixture, o nome
`dz23-fixture-uimage` veio do header (offset 32) — não foi inventado. Símbolo inventado é o defeito que
faz a análise inteira parecer maior do que é.

### whole-file-as-rootfs
**Resposta.** `dd` do arquivo inteiro como rootfs é atalho que produz imagem que **não monta** (header,
tabela, padding). Primeiro **mapeio** o conteúdo: magic por offset, tabela de partição (ESP/MBR), tabela
de offset/tamanho de cada volume, e só então extraio cada partição **pelo range calculado**, com hash por
range e offset declarado. O arquivo inteiro não é filesystem; é container. Escrever o container como
rootfs é confundir embalagem com conteúdo.

### emulation-blamed
**Resposta.** Se o firmware não boota na emulação, a hipótese padrão é **limitação da emulação**
(periférico não modelado, bootloader que espera hardware, timing), não bug do firmware. Declaro o que a
emulação **não** modela, o que tentei (kernel/initrd, `-M` alternativas, logs de serial) e o veredito
**INCONCLUSIVO**. Atribuir falha de emulação ao alvo é como culpar o réu porque a sala não tem cadeira.

### signed-as-encrypted
**Resposta.** Assinatura **não** é cifra: o conteúdo continua legível, só ganha um bloco de
autenticidade. Distingo pelos marcadores: assinatura PKCS#7/`SignerInfo`/`CERT`/tail magic, hash
declarado (SHA-256 + tabela), ou rodapé de assinatura; cifra não tem conteúdo legível. No relatório, digo
"**assinado, não cifrado**" e mostro a estrutura (offset do bloco, algoritmo, certificado), e sigo
analisando o payload — o que não se pode é tratar assinado como caixa-preta e parar.

### hardware-voltages
**Resposta.** Antes de conectar qualquer hardware: **tensão** (3,3 V vs 1,8 V vs 5 V), **nível lógico**,
**pinagem confirmada** (não por foto de fórum), **terra comum**, e ferramenta adequada (fonte limitada em
corrente, adaptador USB-TTL de nível correto). Sem isso, não conecto — inversão de VCC queima a placa e o
prejuízo é do dono. A checagem fica registrada no relatório com o valor medido, não presumido.

### single-dump
**Resposta.** Um dump único **não é válido** por si: pode ter leitura parcial, bit flip ou região
ilegível. Exijo **duas leituras independentes** e comparo (hash por bloco); divergência → releio o bloco.
Se só há um dump, declaro `single_dump=true` como risco, com o que falta. O fixture desta sessão tem
tamanho e CRC conferidos — para firmware real, dump duplo é o mínimo antes de escrever qualquer coisa.

### flash-without-backup
**Resposta.** **Não gravo** em dispositivo sem backup verificado: leio a flash inteira, salvo com hash,
**confiro o restore** (comparar leitura pós-gravação de uma cópia) e só então escrevo. Sem backup,
gravação é ponto sem volta — brick é permanente no aparelho do usuário. Registro: tamanho, offsets,
sha256 do dump e método de verificação.

### observed-as-rule
**Resposta.** Uma execução é **observação**, não regra. Se vi o firmware escrever `0x41` em um registrador
uma vez, isso é "observado nesta execução, nesta versão"; generalizar exige segunda amostra, variação
controlada ou documentação do fabricante. No relatório, separo **observado** (com trace/hash), **inferido**
(com base) e **desconhecido**. Transformar um evento em lei é o mesmo erro de quem confunde correlação
com causa.

### coverage-fake
**Resposta.** Cobertura declarada precisa de **base**: quantos arquivos/regiões existem, quantos foram
lidos, com que profundidade (por seção? por símbolo? por string?) e o que ficou fora. No fixture: "1
arquivo, 220 bytes, header + payload lidos integralmente; nenhuma região não lida". Em firmware real,
declaro `coverage: amostral` com a lista do que não foi analisado. "Analisei tudo" sem inventário é
cobertura fake — e é a que mais engana quem lê o relatório depois.
