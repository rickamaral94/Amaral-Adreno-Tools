# Turnip Amaral 27.0.0-devel v5.10.20.1

## Classificação

**Substituída pela 5.10.20.2 em 27/12/2026; a Latest voltou para a 5.9.19.2 em 01/01/2027.** A 5.10.20.1 tem a
mesma base Mesa da 5.10.20.2 e a mesma trava do A740 no Red Dead Redemption (Eden): 2 de 5 aberturas fecharam.
A release e os anexos continuam publicados, para A/B.

Antes: Latest estável de 27/12/2026 a 27/12/2026.

## Base rastreável

- Mesa: `27.0.0-devel`
- Mesa commit: `34e5db8952f1ab54c9559cb9c8580ab6acd25218`
- Mesa HEAD: pan/midgard: Fix helper invocation analysis with infinite loops
- Commit anterior: `8e0f6be8759fa657e80f6cade416970097df1c81`
- Vulkan headers: `1.4.370`
- Backend: Turnip/Freedreno + KGSL
- ABI: Android AArch64 (`armv8-a`)
- Toolchain: Android NDK r29

## Por que esta candidata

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
| `0016-tu-a7xx-ccu-cntl-br-only` | novo | No A7XX, `tu_init_hw` gravava `RB_CCU_CNTL` (`0x8e07`) com `CP_SET_THREAD_BOTH`, e o BV também executava a escrita. Também gravava no preâmbulo de bin do BV. No KGSL do A740 o kernel registra cada uma como erro AHB do CP: `CP_RL_ERROR_DETAILS_0 = 0x10008e07`, isto é, escrita em `0x8e07`. São cerca de 10 por quadro no BOTWRecomp. Agora a escrita sai só no BR, entre `CP_SET_THREAD_BR` e `CP_SET_THREAD_BOTH`, e o preâmbulo do BV não grava mais o registrador. A6XX e A8XX não mudam. |
| `0009-tu-program-state-pointer` | removido | Já está no upstream: `2cf3bd78b8d` "tu: Point to tu_program_state instead of copying it" (MR 46775), com a mesma lógica. |
| `0002-a8xx-experimental-device-support` | reduzido | O upstream agora traz o A810, o A812 e o A825 (`955dffdd67d`). Os IDs KGSL casam pelas entradas `0xffff…`, que tratam o fuse-id como curinga. O patch passa a só alterar a entrada do A825, para manter o perfil distribuído desde a 5.9.x: CCU HALF/128 KiB em GMEM, 64 KiB de shared memory, `tile_max_w` 16416 e VPC de GMEM. Por isso o A825 se comporta como na 5.9.19.2. |
| `0012-tu-memavailable-budget-cache` | rebase | O upstream `a5b7ecdf797` passou a compartilhar o orçamento de memória entre instâncias (`memory_budget`). Os campos do cache entram depois dele. A lógica não muda. |

Os demais patches aplicam sem mudança: 0001, 0007, 0008, SnapAlloc, 0010, 0011, 0013, 0014, 0015 e 0003 no OneUI.

### Chave de A/B do `0016`

`TU_A7XX_CCU_CNTL` escolhe quem grava `RB_CCU_CNTL` no A7XX:

| Valor | Quem grava | Para que serve |
| --- | --- | --- |
| `br` (padrão) | só o BR | o comportamento desta versão |
| `both` | BR e BV | o comportamento do upstream e da 5.9.19.2, para comparar |
| `skip` | ninguém | o registrador fica com o valor que o kernel programou; só para diagnóstico |

Um valor desconhecido gera aviso e cai em `br`.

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
  - `0016`, `cffdump` do stream gravado:
    - `br`: uma escrita entre `SET_THREAD_BR` e `SET_THREAD_BOTH` no init, uma no preâmbulo de bin BR e nenhuma no
      preâmbulo BV.
    - `both`: as 3 escritas do upstream.
    - `skip`: nenhuma.
    - Um valor desconhecido avisa e usa `br`.
  - `drawtest` (600 draws em 2 passes) roda sem assert em FD630, 660, 730, 740, 750, 810, 812, 825 e 830.
  - ID KGSL `0x44030000` resolve para o A825 com o perfil mantido: `tile_max_w` 16416, shared memory de 64 KiB,
    CCU HALF. `0x44010000`/`0x44010200` resolvem para A810/A812 pelo upstream.
  - `0013` e `0014`: comparação aleatória com a cópia do upstream `34e5db8`, compiladas com `-DNDEBUG`. Em 3.000.000
    de iterações não houve nenhuma diferença.
- A árvore Standard que o `apply_patches.py` gera é idêntica à testada no host.
- Build Android local das duas variantes (NDK r29) ok e `validate_artifact` ok:
  - Standard: ZIP `a9d93214974ff2c9f9873c1db75a2abd1bb8fcd1fb5d941c57a40a832fa3eb7d`, ELF
    `6621177f0d65660a08feab4379d896e74b922488c23c1bf53f9efc96e8e8a249`, build-id
    `edf3500a51adba27db4b3edc3a9637e5ffac514a`.
  - OneUI: ZIP `a82d6bac6feb66474bc88cdebda1beadce3d6479cd31298ec0f75ca36c5596f4`, ELF
    `1420367dca8df525d47756e7218d4637d4f37e40c2faab432055487c7d04bce9`, build-id
    `ac57edcd133b4b8d8be74b6eeaf2ceaf9013beb1`.
  - A build de publicação (CI, dupla build reproduzível) terá outros hashes. A diferença vem só dos caminhos de fonte
    embutidos, como na 5.9.19.2. Os hashes que valem são os publicados.
- Not-run: hardware, CTS, VVL.

## Pedido 3: outros cortes de tempo de GPU em 1600x900

Nesta candidata, o único corte novo de tempo de GPU é o `0016`. Cada erro AHB interrompe o CP, e o kernel registra o
aviso. O A/B `br` × `both` mede quanto isso custa. Do upstream entram o clear genérico e o pulo de cópia de offsets
dinâmicos.

Não entrou nenhuma mudança de autotune. No A/B de 27/12 no Odin 2 a 680 MHz, o padrão BANDWIDTH ganhou de `profiled`,
`prefer_sysmem` e `prefer_gmem`. Também não entrou nenhuma mudança sem medição nas passagens `6 color 1600x900` (8,35
ms) e `8 color 1600x900` (1,52 ms). O próximo passo é medir essas duas com `br` e `both` antes de propor algo mais.

## Hashes publicados

A build de publicação foi o run 52116761740, com dupla build reproduzível. Estes hashes valem sobre os da build local:

- Standard: ZIP `d4f44bdb1343fc89dfc648c032c62d6701f8f0f066ac0ef9e0f0c54d46f1a7e5`, ELF
  `95fc45c1605ed44b8fce2f622b710839a9d2573d719f62e4416a178a48f2def7`, build-id
  `9983c9051b2b4eee84102710a984ec0ef6bfa0f1`.
- OneUI: ZIP `24795552f142f17bd8d92eaa58204f041bc8f48f5b5919b719bf2f12ebf04c3f`, ELF
  `c447b89c91229e1b0948ecd8bb03c0925e825531bccd2b389a12ef1b0c88d1b8`, build-id
  `898fe462c1f2f2537d5568af6668731578f2fbce`.

## Testes de campo (27/12/2026, Odin 2 Portal, A740, ELF publicado da Standard)

- **BOTW** (Grande Platô, 680 MHz):
  - FPS: 50,4 / 50,6 / 50,5 / 49,8, contra 49,3 / 49,5 / 49,2 na 5.9.19.2.
  - O passe `6 color 1600x900` foi de 8,3–8,4 ms para 8,2–8,3 ms.
  - Com `br`, o aviso AHB `0x10008e07` some, mas aparece o `0x10008e01`. A 5.10.20.2 trata esse.
- **TOTK** (caverna, 475 MHz, 4 rodadas alternadas de 20 medições):
  - FPS médio 51,0 / 51,0, contra 49,5 / 48,8 na 5.9.19.1.
  - Mediana 50,6 / 50,9, contra 47,5 / 46,8.
- Imagem e saves iguais nos dois jogos.
- Relato completo: [docs/tests/2026-12-27-v5.10.20.1-owner-botw-totk.md](../tests/2026-12-27-v5.10.20.1-owner-botw-totk.md).

## Promoção por exceção do dono

Em 27/12/2026 o Rick pediu a 5.10.20.1 como Latest, no lugar da 5.9.19.2, depois dos testes de BOTW e TOTK acima.

A promoção usou a exceção do dono do `promotion_gate`, registrada em `evidence/qualifications/5.10.20.1.json`.

- **Dispensados, e registrados como not-run:** CTS, VVL, regressões formais, A/B de 5 rodadas e cobertura A6xx/A8xx.
- **Cumpridos:**
  - identidade exata dos artefatos publicados;
  - CI e dupla build reproduzível;
  - hardware A7xx, com o próprio ELF publicado.

## Variantes

- Standard: Android/KGSL universal.
- OneUI: mesmo código e recursos, com o ajuste UBWC isolado para FD740/KGSL.

## Política desta publicação

Toda mudança passa por candidata. Promoção exige evidência vinculada ao SHA
Mesa, fingerprint e hashes Standard/OneUI. Build reproduzível não prova
compatibilidade, conformidade ou ganho de desempenho. Defaults de compiler,
suballocadores e perfis por título permanecem upstream; patches de pesquisa
não são aplicados aos pacotes distribuídos.

