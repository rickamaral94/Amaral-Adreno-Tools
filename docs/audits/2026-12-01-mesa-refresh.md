# Mesa de 01/12/2026 — candidata 5.9.20.1

## Fonte e revisão

- Fonte dos binários locais: `6ffcc5c7f1c66789dbe473347fe50162a54d72d1`, tree `271810a6eb5348336242013ec116c82054bdfa50`.
- Mesa: `a667be68f11224477d19aebaabc96ea2bc9e2fcf`, confirmado por ls-remote e fetch no GitLab oficial, e SHA idêntico no espelho.
- Controle: 5.9.19.1 / Mesa `8e0f6be8759fa657e80f6cade416970097df1c81`.
- [Notas e mecanismos revisados](../releases/mesa-27.0.0-devel-v5.9.20.1.md).
- [CI do código](https://github.com/rickamaral94/Amaral-Adreno-Tools/actions/runs/46712803574): success, incluindo aplicação sobre Mesa oficial.
- `validate_project`, 34 testes de host, sintaxe shell, topologias A840 e auditoria estrutural Roadmap: pass.

## Builds locais

Standard e OneUI foram compiladas duas vezes, com fontes e outputs separados,
NDK r29/API 29/armv8-a/KGSL, sem reutilizar objetos compilados.
Os ZIPs, ELFs e catálogos de GPU foram comparados byte a byte: idênticos por variante.
O catálogo não contém chip IDs duplicados; cada alias A810/A812/A825 aponta ao
mesmo perfil que seu ID upstream.

Host: Debian 13, dependências Python fixadas por requirements-build.txt.
Bison/flex/m4/glslang extraídos do snapshot Debian 20261123T173250Z em um diretório
local, sem instalação no sistema. Ninja limitado a três jobs por variante.
O download NDK teve seu SHA-1 fixado verificado e SHA-256 registrado.
O ambiente local não é o runner Ubuntu do CI; não se afirma igualdade de binários
entre hosts diferentes.

As duas execuções de check_reproducibility chegaram às comparações e passaram.
Na finalização, ambas usavam o mesmo dist e o gerador de manifesto rejeitou os
dois ZIPs no diretório. A finalização foi repetida em diretórios separados por
variante, sem recompilar; as três comparações foram repetidas explicitamente e
verify_release_bundle verificou os manifestos, hashes, ABI e dependências Android.
Nenhum workflow de publicação ou de build remoto foi executado nesta rodada.

## Identidade dos artefatos locais

| Variante | ZIP SHA-256 | ELF SHA-256 |
| --- | --- | --- |
| standard | `f1f8d0766599d3d4cf93757aeb367734b007dee300e4e4ed03488fa7b8e9ed7f` | `890cf4f7c2da3754e742248da7ac6627727e9dd8103a839951bc91535eae961e` |
| oneui | `af27ebddcedf746f27f428c25a627a516f7c6eebb5e072d9c0d875d9822081b8` | `1339bb5d8686bd70197ce78f12c49fc30fc1ff28c0f61ddc0001aba0f48f9faf` |

Manifestos, ambiente, registros de reprodução, catálogos e logs completos acompanham
os pacotes locais. O registro de qualificação contém os hashes, sem marcar testes
não executados como pass. Se o CI recompilar com outro host, comparar os novos
hashes e atualizar o registro antes de qualquer promoção.

## Pendências reais

Hardware, CTS, VVL, regressões formais e A/B térmico: not-run.
Não há smoke test desta candidata no Odin ou em outra GPU.
A promoção permanece bloqueada pelos gates existentes; a evidência histórica
5.9.19.1 não foi reaproveitada como teste destes binários.
