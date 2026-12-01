# Amaral Adreno Tools

Turnip universal para Android/Qualcomm A6xx, A7xx e A8xx.
**Compatibility first. Performance measured.**

A [Latest](https://github.com/rickamaral94/Amaral-Adreno-Tools/releases/latest)
permanece o controle estável publicado. A linha atual de desenvolvimento é uma
**candidata**, sem CTS/hardware/A-B concluídos. Não há promessa de ganho de FPS.

## Candidata atual

**5.9.20.1** (em preparação): Mesa `27.0.0-devel`, commit
`a667be68f11224477d19aebaabc96ea2bc9e2fcf` (01/12/2026), headers Vulkan `1.4.368`.
Atualiza descritores, esperas KGSL, queries e hazards de visibility streams.
Retira o patch de program state já upstream e adota os perfis Mesa A812/A825,
conservando somente aliases KGSL. Hardware, CTS e VVL desta candidata: not-run.
A Latest confirmada continua sendo **5.9.19.1**, promovida em 18/11 por exceção
do dono após smoke test A740/Gtavport. Veja as
[notas da candidata](docs/releases/mesa-27.0.0-devel-v5.9.20.1.md) e as
[notas da Latest](docs/releases/mesa-27.0.0-devel-v5.9.19.1.md).

Os defaults de GCM, suballocadores e regras BOTW/TOTK voltam ao upstream.
As extensões Amaral de profundidade não são expostas sem qualificação do caminho
habilitado. Os patches anteriores ficam preservados como pesquisa, fora do build.
Essa retirada também pode afetar workloads: compare com a Latest anterior.

## Variantes e GPUs

- **Standard:** ponto de partida universal e variante para Odin 2 Portal/A740.
- **OneUI:** mesmo código, acrescentando somente o ajuste UBWC das duas entradas
  FD740/KGSL, quando o firmware Samsung precisar. Não altera X1-85 ou GPUId(740).
- A740/A750/A830 e demais GPUs seguem o suporte real do snapshot Mesa.
- A810, A812 e A825 usam os perfis upstream com aliases KGSL isolados por chip ID.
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
