# Assinatura iOS de distribuição — o que falta e como fecha

> Estado em 2026-11-29: **compilação, empacotamento e assinatura ad-hoc já provados** em macOS na
> nuvem. Falta apenas a **assinatura de distribuição**, que depende de credencial da conta Apple do
> proprietário.

## O que já está provado (sem conta Apple)

| Etapa | Evidência |
|---|---|
| Toolchain Linux (xtool) compila o xtool | `docs/evidence/ios/resultado-20261129.json` |
| Compila para iOS (dispositivo e simulador) | run 46310711087 · `resultado-macos-ci-20261129.json` |
| Empacota `.app`, assina **ad-hoc** e gera `.ipa` | run 46318001900 · `resultado-pacote-20261129.json` |

## O que o proprietário precisa fazer (uma vez)

O workflow `ios-sign-distribution.yml` espera **cinco secrets** no repositório, configurados em
*Settings → Secrets and variables → Actions*. Os valores **nunca** devem ser colados no chat: o
GitHub é o cofre.

| Secret | O que é | Como obter |
|---|---|---|
| `BUILD_CERTIFICATE_BASE64` | certificado **Apple Distribution** em `.p12`, base64 | Keychain Access → exportar o certificado (com chave privada) → `base64 -i cert.p12 \| pbcopy` |
| `P12_PASSWORD` | senha definida na exportação | você escolhe ao exportar |
| `KEYCHAIN_PASSWORD` | senha qualquer do keychain temporário do runner | invente algo e guarde |
| `PROVISIONING_PROFILE_BASE64` | `.mobileprovision` de distribuição do bundle id | Apple Developer → Profiles → Distribution → baixar → `base64 -i perfil.mobileprovision \| pbcopy` |
| `APPLE_TEAM_ID` | Team ID (10 caracteres) | Apple Developer → Membership |

Pré-requisitos no portal: o **bundle id** precisa existir (padrão do workflow:
`com.dz23.fixture.iosproof`) e o perfil precisa cobrir esse id.

## Como disparar

```bash
gh workflow run ios-sign-distribution.yml -f bundle_id=com.dz23.fixture.iosproof -f metodo=ad-hoc
gh run watch
```

Saída: artefato `ios-signed-distribution` com `.ipa`, `codesign-dist.txt`, `entitlements.plist` e hash.
O workflow **falha de propósito** se: algum secret faltar, o `.p12` não tiver identidade válida, a
autoridade da assinatura não for Apple, ou o `TeamIdentifier` não bater com `APPLE_TEAM_ID`.

## O que continua fora do escopo deste workflow

- **Upload para a App Store**: exige App Store Connect API key (`.p8` + Key ID + Issuer ID) e um app
  criado no App Store Connect. É passo separado, com revisão da Apple.
- **Instalação em iPhone físico**: com `.ipa` ad-hoc assinado e o UDID do aparelho incluído no perfil,
  instala por Apple Configurator / `ideviceinstaller`. Sem UDID no perfil, não instala.

## O que eu **não** aceito

- Senha do Apple ID e código de 2FA. Não peço, não uso e não armazeno. O caminho é certificado +
  perfil (ou App Store Connect API key), entregues pelo cofre do GitHub.
