# Turnip Amaral 27.0.0-devel v5.10.20.2

## Classificação

**Retirada da Latest em 01/01/2027; substituída pela 5.9.19.2.** Por decisão do Rick, a Latest voltou para a
5.9.19.2 até a trava do A740 ser corrigida. No Odin 2 Portal (A740, Android 17), o Red Dead Redemption no Eden
trava a GPU na abertura: 2 de 5 aberturas fecharam com a 5.10.20.2, contra 0 de 5 com a 5.9.19.2. O FC 27 também
caiu. A trava vem da base Mesa `8e0f6be` → `34e5db8`, não do `0016`: a 5.10.20.1 também trava. A release e os
anexos continuam publicados, para A/B. Investigação em `tools/research/lab-tests/a740-eden-hang/`.

Antes: Latest estável de 27/12/2026 a 01/01/2027.

## Base rastreável

- Mesa: `27.0.0-devel`
- Mesa commit: `34e5db8952f1ab54c9559cb9c8580ab6acd25218`
- Mesa HEAD: pan/midgard: Fix helper invocation analysis with infinite loops
- Commit anterior: `34e5db8952f1ab54c9559cb9c8580ab6acd25218` (5.10.20.1, Latest): a Mesa é a mesma
- Vulkan headers: `1.4.370`
- Backend: Turnip/Freedreno + KGSL
- ABI: Android AArch64 (`armv8-a`)
- Toolchain: Android NDK r29

## Mudanças em relação à 5.10.20.1

A Mesa é a mesma. Muda só o `0016`. Sai como pré-release para A/B, e a Latest continua a 5.10.20.1 (promovida em
27/12/2026).

**O que o teste da 5.10.20.1 mostrou.** Valhalla testou a 5.10.20.1 no Odin 2 Portal, a 680 MHz, com o BOTW no Grande Platô:

- **FPS:** 50,4 / 50,6 / 50,5 / 49,8, contra 49,3 / 49,5 / 49,2 na 5.9.19.2. O ganho vem quase todo da base.
- **Aviso AHB:** com `br`, o `0x10008e07` sumiu, mas apareceu o `0x10008e01` (`RB_RBP_CNTL`), a ~340/s.

O kernel registra só o primeiro endereço rejeitado. Tirar o `RB_CCU_CNTL` só revelou a próxima escrita do BV no bloco
global do RB.

**O que muda na 5.10.20.2.** O `0016` passa a cobrir todas as escritas que o BV executava nos registradores
não-contexto do RB (`0x8e00`–`0x8fff`):

- `RB_CCU_CNTL` (`0x8e07`);
- os magic regs do A740: `RB_RBP_CNTL` (`0x8e01`), `RB_DBG_ECO_CNTL` (`0x8e04`), `RB_CCU_DBG_ECO_CNTL` (`0x8e06`) e
  `RB_UNKNOWN_8E79`.

Elas vão dentro de `CP_COND_REG_EXEC(THREAD_MODE | BR)`, o mesmo mecanismo que o upstream já usa para
`RB_UNKNOWN_8E09`. O BV as pula no init (`SET_THREAD_BOTH`) e no seu preâmbulo de bin. O BR continua gravando os
mesmos valores. A troca de thread da 5.10.20.1 (`SET_THREAD_BR` e `SET_THREAD_BOTH`) saiu.

`TU_A7XX_CCU_CNTL`:

| Valor | O que faz |
| --- | --- |
| `br` (padrão) | as escritas não-contexto do RB só no BR |
| `both` | como o upstream e a 5.9.19.2 |
| `skip` | não grava `RB_CCU_CNTL`; o resto fica só no BR |

## Base e série (herdadas da 5.10.20.1)

### Por que a 5.10.20.1

O Rick pediu, pelo BOTW (Botwnspxci PR #3, 27/12/2026), uma versão com:

1. a base Mesa atualizada com o que é seguro para o A740;
2. a escrita de `RB_CCU_CNTL` só no pipe BR, para acabar com os avisos AHB;
3. outros cortes de tempo de GPU nas passagens 1600x900, cada um isolável;
4. compatibilidade com TOTK, Eden, Cemu e ARMSX2.

Publicação como pré-release, com a 5.9.19.2 mantida como Latest.

## Mudanças em relação à 5.9.19.2

### Série Amaral

| Patch | Situação | O que muda |
| --- | --- | --- |
| `0016-tu-a7xx-ccu-cntl-br-only` | novo | Escritas nos registradores não-contexto do RB (`0x8e00`–`0x8fff`) só no BR, por `CP_COND_REG_EXEC`. Os detalhes estão na seção acima. |
| `0009-tu-program-state-pointer` | removido | Já está no upstream: `2cf3bd78b8d` "tu: Point to tu_program_state instead of copying it" (MR 46775), com a mesma lógica. |
| `0002-a8xx-experimental-device-support` | reduzido | O upstream agora traz o A810, o A812 e o A825 (`955dffdd67d`). Os IDs KGSL casam pelas entradas `0xffff…`, que tratam o fuse-id como curinga. O patch passa a só alterar a entrada do A825, para manter o perfil distribuído desde a 5.9.x: CCU HALF/128 KiB em GMEM, 64 KiB de shared memory, `tile_max_w` 16416 e VPC de GMEM. Por isso o A825 se comporta como na 5.9.19.2. |
| `0012-tu-memavailable-budget-cache` | rebase | O upstream `a5b7ecdf797` passou a compartilhar o orçamento de memória entre instâncias (`memory_budget`). Os campos do cache entram depois dele. A lógica não muda. |

Os demais patches aplicam sem mudança: 0001, 0007, 0008, SnapAlloc, 0010, 0011, 0013, 0014, 0015 e 0003 no OneUI.

### Mesa `8e0f6be` → `34e5db8` (18/11 → 27/12/2026)

São 206 commits em `src/freedreno` e `src/vulkan/runtime`. Os que pesam no A740/KGSL e nos emuladores:

- `c6032750c90` ir3/a7xx, quirk QCTDD11168486. Corrige constantes de VS corrompidas no A740 quando o early preamble
  grava com `ldc.k` até c256 ou além e o draw seguinte troca para um VS com constlen menor.
- `7a43431e65f`: clear genérico (`BLIT_EVENT_CLEAR`) em todo o A7XX, não só no A750. O driver Qualcomm faz o mesmo
  no A740. Testado no A740 e no A725 sem regressão.
- `a1715ff7609`: o bind de descriptor set puramente estático deixa de copiar offsets dinâmicos.
- `5de9701e081`: offsets dinâmicos não são carregados para o FS vazio.
- `cc3586074d5`: a escrita de LRZ é desligada quando o FS lê input attachments. Corrige profundidade.
- `0bcc50d880b`: os pacotes de vis stream patchados pela GPU vão para IB2. Corrige uma falha na primeira execução de
  um secondary simultaneous-use em GMEM.
- `baa85bd0782` (kgsl): corrige a espera de timestamp em fila única no `wait_any`. Era comportamento indefinido.
- `b10b47de3d9` (kgsl): VA de 256 GiB quando o kernel não informa `KGSL_PROP_GPU_VA64_SIZE`.
- `7f2a03c1b5e`: o upload do UBO de driver params indireto preserva a invalidação do estado do VS.
- `51b547df505`: sem resolve por blit event em GMEM para 4444 e 1555.
- `f657bc3863a`: alinhamentos ótimos de cópia de buffer menores.
- `a22d259f797`: o submit de um lote único sem waits usa escopo COMMAND.
- `4fee582ed15` (frame pacer): o tempo de quadro conta qualquer fila ocupada.
- Correções do ir3: RA com spill, legalize de jumps, sched de kill depois de `bary.f`, fusões imad/umad.
- Específicos de A6xx, A7xx gen1 (A710/A720/A722) e A8xx que não alteram o stream do A740: `b3068ad7f04`,
  `65dba12a48e`, `b374f8b63e0`, `51310ddae8b`, `34ac5bb887d`, `456a0eea083` e outros.

O `0015` (EARLY_Z_LATE_Z sem LRZ) continua compatível com o `456a0eea083`, que só estreita a exceção D32S8 do A6XX.

## Compatibilidade

- **Nome do dispositivo.** Com o `2a1934e29b5`, todo nome ganha o prefixo "Turnip". O A740 continua
  `Turnip Adreno (TM) 740`, porque o nome FD já tinha o prefixo. No A8XX o nome passa a ser, por exemplo,
  `Turnip Adreno (TM) 825`. O `driverID` não muda (`VK_DRIVER_ID_MESA_TURNIP`).
- **TOTK, Eden e Cemu.** Nenhum patch novo muda extensões, features ou limites anunciados. O `0016` só mexe no
  thread do CP que grava um registrador estático. Continuam fora `EXT_depth_bias_control` e
  `EXT_depth_range_unrestricted` (`apply_patches.py`).
- **ARMSX2.** Os patches 0011 a 0015 seguem iguais aos da 5.9.19.2.
- **Testar primeiro.** No A740: o aviso AHB some do log do kernel com `br` e volta com `both`. FPS e tempo de GPU por
  quadro, `br` contra `both`, no mesmo ponto.

## Validação

- **Host (drm-shim, FD740), série Standard sobre `34e5db8`:**
  - `0016`, stream gravado e decodificado com `cffdump`:
    - Com `br`, toda escrita em `0x8e00`–`0x8fff` sob `SET_THREAD_BOTH` ou `SET_THREAD_BV` está dentro de
      `COND_REG_EXEC` BR. São seis registradores, no init e nos dois preâmbulos.
    - Com `both`, o stream é o do upstream: só o `0x8e09` está protegido.
    - Com `skip`, não há escrita de `RB_CCU_CNTL`.
  - `drawtest` (600 draws em 2 passes) passa em FD630, 660, 730, 740, 750, 825 e 830 nos três modos.
  - O resto da validação da série é o da 5.10.20.1: equivalência da cópia de estado dinâmico e IDs A8xx.
- Build Android local das duas variantes (NDK r29) ok e `validate_artifact` ok:
  - Standard: ZIP `dffc9ba0a6c90cb3b6a905d677d3a55c72645f7cc9bf1b87aa8db2ab8b2b4b34`, ELF
    `ae89ec0711f367be770f3ad2cbce2c7c24bdccf869316511ee3438acf20debb4`, build-id
    `90e0ed0e23d64c93ba4ee370889983386613c5d9`.
  - OneUI: ZIP `fd190bc44185b9fb72ce6c66f7b9673fbe30446d520cfe13d72d892e967ea598`, ELF
    `afc91230b3074779ab6b74b9eabaff8f4b3da5bbda4d338ef75e1510deffb206`, build-id
    `3bfcc746060477241c19f4d356796bb69669ad70`.
  - A build de publicação (CI) terá outros hashes, só pelos caminhos de fonte embutidos. Os hashes que valem são os
    publicados.
- Not-run: hardware, CTS, VVL.

## Teste de campo (27/12/2026, Odin 2 Portal, A740, ELF publicado da Standard `76e8b02f…`)

Valhalla testou no BOTW: Grande Platô, Link parado, 680 MHz, GPU a 99%. O jogo foi reiniciado a cada rodada, e o ELF
foi conferido no log do jogo.

| Rodada | Driver | FPS real (média de 6 leituras) | Avisos AHB em ~20 s |
| --- | --- | --- | --- |
| 1 | 5.10.20.1 | 50,3 | 6659 (`0x10008e01`) |
| 2 | 5.10.20.2 `br` | 50,2 | 0 |
| 3 | 5.10.20.2 `both` | 50,0 | 6648 (`0x10008e07`) |
| 4 | 5.10.20.2 `br` | 50,6 | 0 |
| 5 | 5.10.20.2 `both` | 51,0 | 6869 (`0x10008e07`) |
| 6 | 5.10.20.1 | 50,7 | 6761 (`0x10008e01`) |

- **AHB:** com `br`, os avisos vão a zero, e nenhum endereço novo aparece. Com `both`, voltam a ~330/s. A contagem
  inclui as linhas "callbacks suppressed".
- **FPS:** sem diferença entre as versões, dentro da variação entre rodadas.
- **Passes:**
  - `6 color 1600x900`: 8,1–8,3 ms em todos os braços.
  - `8 color 1600x900`: ~1,5 ms em todos os braços.
- **Leitura:** o `0016` é uma correção de higiene. O BV deixa de tentar gravar registradores do RB, e o kernel deixa de
  tratar e registrar ~330 erros por segundo. Não é um ganho de FPS.
- Imagem e saves sem diferença.

**TOTK** (mesmo dia e aparelho, mesmo ELF): caverna, Link parado, GPU limitada a 475 MHz. O jogo foi reiniciado a cada
rodada, com 20 medições por rodada.

| Rodada | Driver | FPS médio | Mediana | Avisos AHB em ~98 s |
| --- | --- | --- | --- | --- |
| 1 | 5.10.20.1 | 50,3 | 50,0 | 34203 (`0x10008e01`) |
| 2 | 5.10.20.2 | 50,4 | 50,2 | 0 |
| 3 | 5.10.20.1 | 50,1 | 49,9 | 34693 (`0x10008e01`) |
| 4 | 5.10.20.2 | 50,5 | 50,6 | 0 |

- No TOTK também os avisos vão a zero. O FPS fica igual, dentro do ruído.
- Imagem e saves sem diferença.
- Não testado: áreas abertas do TOTK, `both` no TOTK, Eden, Cemu, ARMSX2 e a variante OneUI.

## Hashes publicados

A build de publicação foi o run 52152685087, com dupla build reproduzível. Estes hashes valem sobre os da build local:

- Standard: ZIP `5ce2459841f9acff35f46d87ed7834889a3305fb8c1249519456cb305fb55147`, ELF
  `76e8b02f03f86af507e9994b51e967b065609a4494fdc7749691349969f02737`, build-id
  `30ef4ffac890f7a1a4c94d125847c603cefbcf0c`.
- OneUI: ZIP `63caca4d966c05c548510b64e2a6069c0046f1f1dbd779726e3e6d2b342815b3`, ELF
  `c211ae02d87ddc3746762d5085602ca99f9269f60cbd0be1813fd1e486c765ab`, build-id
  `83992a3e29edac41488fc3de0c8de650cda65b40`.

## Promoção por exceção do dono

Em 27/12/2026 o Rick pediu a 5.10.20.2 como Latest, no lugar da 5.10.20.1, depois dos testes de BOTW e TOTK acima
([relato](../tests/2026-12-27-v5.10.20.2-owner-botw-totk.md)).

A promoção usou a exceção do dono do `promotion_gate`, registrada em `evidence/qualifications/5.10.20.2.json`.

- **Dispensados, e registrados como not-run:** CTS, VVL, regressões formais, A/B de 5 rodadas e cobertura A6xx/A8xx.
- **Cumpridos:**
  - identidade exata dos artefatos publicados;
  - CI e dupla build reproduzível;
  - hardware A7xx, com o próprio ELF publicado.

## Pedido 3: outros cortes de tempo de GPU em 1600x900

Nesta candidata, o único corte novo de tempo de GPU é o `0016`. Cada erro AHB interrompe o CP, e o kernel registra o
aviso. O A/B `br` × `both` mede quanto isso custa. Do upstream entram o clear genérico e o pulo de cópia de offsets
dinâmicos.

Não entrou nenhuma mudança de autotune. No A/B de 27/12 no Odin 2 a 680 MHz, o padrão BANDWIDTH ganhou de `profiled`,
`prefer_sysmem` e `prefer_gmem`. Também não entrou nenhuma mudança sem medição nas passagens `6 color 1600x900` (8,35
ms) e `8 color 1600x900` (1,52 ms). O próximo passo é medir essas duas com `br` e `both` antes de propor algo mais.

## Variantes

- Standard: Android/KGSL universal.
- OneUI: mesmo código e recursos, com o ajuste UBWC isolado para FD740/KGSL.

## Política desta publicação

Toda mudança passa por candidata. Promoção exige evidência vinculada ao SHA
Mesa, fingerprint e hashes Standard/OneUI. Build reproduzível não prova
compatibilidade, conformidade ou ganho de desempenho. Defaults de compiler,
suballocadores e perfis por título permanecem upstream; patches de pesquisa
não são aplicados aos pacotes distribuídos.

