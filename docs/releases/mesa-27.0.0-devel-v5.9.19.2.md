# Turnip Amaral 27.0.0-devel v5.9.19.2

## Classificação

**Pré-release para A/B.**

## Base rastreável

- Mesa: `27.0.0-devel`
- Mesa commit: `8e0f6be8759fa657e80f6cade416970097df1c81` (o mesmo da 5.9.19.1)
- Mesa HEAD: panvk/utrace: Lazily allocate copy buffer heap
- Vulkan headers: `1.4.368`
- Backend: Turnip/Freedreno + KGSL
- ABI: Android AArch64 (`armv8-a`)
- Toolchain: Android NDK r29

## Mudanças em relação à 5.9.19.1

O Rick pediu esta candidata em 19/12/2026. Ela não muda a Mesa: só acrescenta cinco patches vindos do Turnip do
ARMSX2 ([bmdhacks/armsx2-turnip](https://github.com/bmdhacks/armsx2-turnip), tag `axfl3-011`, licença MIT do Mesa,
autoria original preservada). A triagem que escolheu esses patches está em
[`docs/research/armsx2-turnip-triagem.md`](../research/armsx2-turnip-triagem.md). Os testes de host estão em
[`tools/research/lab-tests/armsx2-port/`](../../tools/research/lab-tests/armsx2-port/README.md).

| Patch | Origem | O que muda |
| --- | --- | --- |
| `0011-tu-cs-keep-grown-bos` | `5f28b1d723b` | Um command buffer que passa de 4 MiB guarda, entre resets, os BOs que cresceu, em vez de devolvê-los e realocá-los a cada gravação. Os guardados que 128 gravações seguidas não usam são liberados. |
| `0012-tu-memavailable-budget-cache` | `8c968a19158` | O orçamento de memória (`VK_EXT_memory_budget`) relê `/proc/meminfo` no máximo a cada 100 ms. Antes, cada consulta abria o arquivo (64 a 88 µs). O DXVK e o VMA consultam a cada quadro. O conflito em `tu_device.h` foi resolvido à mão. |
| `0013-vk-dynstate-copy-skip-rs-stencil` | `bc093ad2020` | No bind de pipeline, a cópia do estado dinâmico pula os grupos de rasterização e de stencil quando os bytes já são iguais no destino. |
| `0014-vk-dynstate-copy-skip-more-groups` | `548e08fdd51` | O mesmo para os escalares de viewport, os retângulos de descarte, o FSR, os escalares de multisample e o mapa de input attachments. Aplicado com merge de 3 vias. |
| `0015-tu-early-z-safe-depth-direction-sysmem` | `008abe3382b` | Um shader que escreve `gl_FragDepth` com direção declarada segura para o compare op (ou `depth_unchanged`) passa a usar EARLY_Z_LATE_Z também sem LRZ, isto é, em sysmem. Antes usava LATE_Z: rodava o shader antes de rejeitar o fragmento. Com LRZ, nada muda. |

As cinco mudanças cortam trabalho do driver sem mudar a imagem. `0011` a `0014` afetam só a CPU. `0015` adianta a
rejeição de profundidade, e só quando o resultado é provadamente o mesmo.

## Validação

- **Host (drm-shim, FD740), série Standard 5.9.19.2:**
  - `0013` e `0014`: comparação aleatória entre a cópia antiga e a nova, compiladas com `-DNDEBUG` como no Android.
    Em 3.000.000 de iterações não houve nenhuma diferença, incluindo bits de set/dirty, NaN e -0.0. O teste detecta
    uma mutação de controle (22 diferenças em 300 mil iterações).
  - `0015`, z_mode por combinação:
    - Com LRZ: idêntico à 5.9.19.1 nos 8 casos.
    - Sem LRZ: EARLY_Z_LATE_Z só em `greater`+LESS, `less`+GREATER e `unchanged`.
    - `any` e as direções inseguras continuam em LATE_Z.
  - `0011`, gravações grandes (400 mil draws) com reset:
    - 5.9.19.1: ~1.025 page faults em cada gravação.
    - 5.9.19.2: 1 page fault depois de aquecer.
    - Depois de 186 gravações pequenas, os BOs são liberados e reaquecem sem erro.
- Série Standard e OneUI aplicam sobre `8e0f6be`. Build Android local das duas (NDK r29) ok e `validate_artifact` ok:
  - Standard: ZIP `9e5bc3ba92b0b6b87d5a1b62dc57598dd6df5af8c2b3f113719a54619395ca89`, ELF
    `b0f4028b02e9d59bf4861c297ee1d27489c181619c4106ae13fb13ce4796cf08`, build-id
    `11fb57d50d48606b5ccfc7c78c837f97ed857e12`.
  - OneUI: ZIP `a63238d83d841ac62623e704199395a46f4522bfa9bc522ca93e228e3d83be74`, ELF
    `20fad25e9dccda4193a7429da517b0b498b71dcdbf119856ff2c868db99f2430`.
  - Os hashes da build de publicação (CI, dupla build reproduzível) valem sobre estes:
    - Standard: ZIP `7ec04137121ed90a88e1d9e918589aace50947910904af4e4ee083d619b069ad`, ELF
      `a92f6ad872e0e059ae277b209bb3cedb878da43190d5b9646429b303eed5675e`.
    - OneUI: ZIP `772d5e7decbb55c602b7b8b333291a9d9ad2aa6afba51fc4a668c96499cb0251`, ELF
      `e81a37904f7ab18eced0d32e1fa637b72ff1ad3113c1d201e5c5054a20b939a3`.
- **Hardware: not-run.** Teste pedido antes de qualquer promoção:
  - **A740, Odin 2 Portal:** GTA V (Gtavport), BOTW e TOTK contra a 5.9.19.1. Observar tempo de CPU do driver,
    travamentos e defeitos de imagem, sobretudo em profundidade (`0015`) e em estados de pipeline trocados (`0013`
    e `0014`).
  - Um jogo do Eden ou do Winlator/DXVK, que consulta o orçamento de memória com frequência (`0012`).
- **Campo, 19/12, BOTW (Botwnspxci 0.7.1-amaral.27, Odin 2 Portal, A740):** volta de regressão, Standard.
  - O ELF carregado confere com a build local (sha256 `b0f4028b…`, build-id `11fb57d5…`).
  - Duas sessões, de ~3 e ~4 minutos, sem device lost, travamento nem erro de Vulkan.
  - O jogo ficou no teto de 30 FPS reais, com geração 2x, 1× e LRZ ligado.
  - Medição de 60 s, com só ~15 s de gameplay (o resto foi evento):
    - GPU de 17,5 ms por quadro real e CPU de render de 12,6 ms;
    - p99 de 42,7 ms, causado pela compilação de pipelines novos, não pelo driver.
  - Os números não se comparam com os da 5.9.19.1, porque a cena e a duração foram outras.
  - Parecer: sem regressão no BOTW. Não houve A/B de desempenho, porque o ganho esperado fica abaixo do ruído.
  - Rick conferiu a imagem: igual à da 5.9.19.1. O port adotou a 5.9.19.2 como driver de referência no Odin (Botwnspxci
    `docs/logs/TURNIP.md`, commit `e8107c3`).
- CTS e VVL: **not-run**. Os grupos que mais importam são `dEQP-VK.dynamic_state.*`, `dEQP-VK.pipeline.*` e os
  testes de `gl_FragDepth` com `depth_*`.

## Promoção por exceção do dono

Em 20/12/2026 o Rick pediu a publicação desta versão como release, depois de conferir no Odin 2 Portal (A740) que o
BOTW não regrediu nem mudou a imagem ([relato](../tests/2026-12-19-v5.9.19.2-owner-botw.md)).

A promoção usou a exceção do dono do `promotion_gate`, registrada em `evidence/qualifications/5.9.19.2.json`.

- **Dispensados, e registrados como not-run:** CTS, VVL, regressões formais, A/B de 5 rodadas e cobertura A6xx/A8xx.
- **Cumpridos:** identidade exata dos artefatos publicados, CI, dupla build reproduzível e hardware A7xx.
- **Ressalva:** o ELF testado no Odin foi a build local do mesmo código. Ele difere do publicado só nas strings de
  caminho das fontes.

## Variantes

- Standard: Android/KGSL universal.
- OneUI: mesmo código e recursos, com o ajuste UBWC isolado para FD740/KGSL.

## Política desta publicação

Toda mudança passa por candidata. Promoção exige evidência vinculada ao SHA Mesa, fingerprint e hashes Standard/OneUI.
Build reproduzível não prova compatibilidade, conformidade ou ganho de desempenho. Defaults de compiler, suballocadores
e perfis por título permanecem upstream; patches de pesquisa não são aplicados aos pacotes distribuídos.
