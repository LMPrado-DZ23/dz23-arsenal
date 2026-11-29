# Instalação no Linux

> Comandos reais do repositório, testados em host WSL2 (Ubuntu 26.04, kernel Linux real) e em
> container Alpine. Distribuição diferente de Ubuntu/Debian: troque o gerenciador, o resto é igual.

## 1. Pré-requisitos mínimos

```bash
sudo apt update && sudo apt install -y python3 python3-venv git
```

## 2. Diagnóstico

```bash
git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git
cd dz23-arsenal
python3 scripts/dz23-install.py doctor
```

O doctor **não instala, não eleva e não lê credencial**. Ele classifica cada programa e diz o que falta.

## 3. Plano

```bash
python3 scripts/dz23-install.py plan --perfil developer
```

JSON, somente leitura: o que copiaria, bytes, gaps e comando sugerido do `apt`.

## 4. Instalação

```bash
python3 scripts/dz23-install.py install --dry-run
python3 scripts/dz23-install.py install
```

Destino padrão: `~/.agents/skills`. Use `--dest` para outro lugar; `--only` para aprovação parcial.

## 5. Verificação

```bash
python3 scripts/dz23-install.py verify
python3 scripts/dz23-install.py doctor --deep
python3 scripts/quality-gate.py
```

## 6. Docker (para sandbox e o núcleo em container)

```bash
sudo apt install -y docker.io
sudo usermod -aG docker "$USER"   # exige relogar para valer
```

Depois de relogar: `python3 scripts/dz23-sandbox.py --autoteste` deve passar 10 casos.

**Atenção:** o grupo `docker` equivale a root na prática. Se isso não for aceitável no seu ambiente,
use Docker rootless ou não habilite o sandbox nesta máquina.

## 7. Desfazer

```bash
python3 scripts/dz23-install.py rollback
```

## 8. Problemas comuns

| Sintoma | Causa | Correção |
|---|---|---|
| `python3` ausente | imagem mínima | `apt install python3` |
| Docker `NEEDS_RESTART` | serviço parado | `sudo systemctl start docker` |
| `permission denied` no socket | usuário fora do grupo `docker` | `usermod -aG docker` + relogin |
| Sem Docker | ambiente restrito | sandbox fica `N/A` no gate — **não** é aprovação |
