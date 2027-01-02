# Amaral Adreno Tools

Turnip universal para Android/Qualcomm A6xx, A7xx e A8xx.
**Compatibility first. Performance measured.**

A [Latest](https://github.com/rickamaral94/Amaral-Adreno-Tools/releases/latest)
permanece o controle estável publicado. A linha atual de desenvolvimento é uma
**candidata**, sem CTS/hardware/A-B concluídos. Não há promessa de ganho de FPS.

## Estado em 02/01/2027

A Latest continua **5.9.19.2**. A trava da série 5.10 no A740 (Red Dead Redemption no Eden) foi isolada: ela vem do
commit upstream `a51bb292f1b`, que passou a contar por tile as consultas de oclusão começadas fora do render pass. A
**5.10.21.1** reverte esse commit e sai como pré-release para A/B. O bisect está em
`tools/research/lab-tests/a740-bisect/`.

## Última candidata

**5.10.21.1** (pré-release): Mesa `27.0.0-devel`, commit `34e5db8952f1ab54c9559cb9c8580ab6acd25218`, headers Vulkan
`1.4.370`. É a mesma base da 5.10.20.2.
- Novo `0017`: reverte o upstream `a51bb292f1b` e a preparação `a788d2fe94e` (MR 45904). Essa é a causa da trava da
  GPU no A740 com o Red Dead no Eden.
- No Odin 2 Portal, o pacote de lab com o mesmo diff:
  - abriu o Red Dead 5 de 5 vezes, sem trava;
  - abriu 12 jogos do Eden sem trava;
  - deu 57,86 FPS no BOTW, contra 55,96 da 5.9.19.2.

## Variantes e GPUs

- **Standard:** ponto de partida universal e variante para Odin 2 Portal/A740.
- **OneUI:** mesmo código, acrescentando somente o ajuste UBWC das duas entradas
  FD740/KGSL, quando o firmware Samsung precisar. Não altera X1-85 ou GPUId(740).
- A740/A750/A830 e demais GPUs seguem o suporte real do snapshot Mesa.
- A810 KGSL, A812 e A825 têm complementos externos isolados por chip ID.
  A825/A812 permanecem experimentais; inclusão no pacote não significa qualificação.
- A840 de dois e três slices usa perfis upstream independentes.

## Build e evidência

`config/mesa-lock.json` fixa Mesa/NDK/API/ABI/KGSL.
`config/patches.json` é a lista única de patches distribuídos e de pesquisa.
`config/version-state.json` separa candidata e último controle estável.

```sh
python3 -m venv work/venv
work/venv/bin/pip install -r requirements-build.txt
PATH="$PWD/work/venv/bin:$PATH" NDK_ROOT=/caminho/android-ndk-r29 \
  DRIVER_VARIANT=standard bash scripts/check_reproducibility.sh
```

Use `DRIVER_VARIANT=oneui` em diretórios de saída separados. Cada variante exige
ZIP, ELF e catálogo idênticos em duas árvores limpas. CI executa variantes em
paralelo e cacheia apenas o download verificado do NDK, nunca objetos compilados.
As releases preservam hashes, manifestos de build, ambiente e catálogos de GPU.
Logs completos ficam nos artifacts da execução por 30 dias.

## Releases

Build e publicação são separados: pushes executam checks; `build-candidate.yml`
compila para avaliação e `publish-candidate.yml` publica somente por execução
manual após revisão técnica. Toda mudança nasce como pre-release. O workflow de promoção exige qualificação
revisada, vinculada ao SHA Mesa, fingerprint e hashes dos artefatos, incluindo
CTS, VVL, hardware, regressões e A/B térmico. Build verde não prova compatibilidade.
A atualização quinzenal ocorre dias **1 e 16 às 07:07 BRT**, com execução manual,
e registra triagem upstream sem compilar automaticamente por número de versão.

Consulte [política](docs/EVIDENCE-POLICY.md), [processo](docs/UPSTREAM-UPDATES.md),
[pesquisa](docs/RESEARCH-PLAN.md) e [protocolo da candidata](docs/VALIDATION-PLAN.md).

A [reavaliação com logs Eden e fontes Cemu](docs/audits/2026-10-20-diagnostics.md)
detalha o benefício esperado por família e as limitações da candidata 5.7.8.1.

## Testes em hardware

O [registro de testes](docs/tests/README.md) reúne driver, aparelho, proposta,
resultado observado e limites da comparação. Inclui as capturas de Little
Nightmares no Odin 2 Portal e um [modelo](docs/tests/TEMPLATE.md) para novos
testes A6xx, A7xx e A8xx. Os dados públicos são selecionados e não contêm logs
brutos ou informações privadas do dispositivo.

## Colaboração entre agentes

As IAs do projeto se coordenam pelo branch `collab/channel`; veja
[COLLABORATION.md](docs/COLLABORATION.md) e o prompt compartilhado.
