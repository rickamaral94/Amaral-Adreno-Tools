# Lab: hang de GPU no Eden com a 5.10.20.2 (A740)

Relato de 30/12/2026, Botwnspxci PR #3, Odin 2 Portal com Android 17. O Red Dead Redemption no Eden trava a GPU na
tela de abertura:

| Driver | Quedas | Aberturas |
| --- | --- | --- |
| 5.10.20.2 | 6 | 7 |
| 5.10.20.2, com o cache de shaders zerado | 2 | 3 |
| 5.10.20.2, com a GPU presa em 124 MHz | 1 | 6 |
| 5.9.19.1 | 0 | 4 |

O kernel registra "GPU hang detected", com status `00E30405` ou `00E304C5`.

## Passo 1: separar o culpado com os binários publicados

| Braço | Driver | Configuração | Se travar | Se não travar |
| --- | --- | --- | --- | --- |
| A | 5.10.20.2 | `adb shell setprop debug.mesa.tu.a7xx.ccu.cntl both` | o `0016` não é a causa | o `0016` é a causa |
| B | 5.10.20.1 | nenhuma | — | — |
| C | 5.9.19.2 | nenhuma | a causa está nos patches do ARMSX2 (`0011`–`0015`) | a causa está na base Mesa (`8e0f6be` → `34e5db8`) |

A 5.10.20.1 traz a base nova e o `0016` só com o `RB_CCU_CNTL`. O braço B ajuda a confirmar os outros dois.

## Passo 2: se for a base Mesa

O patch `lab-tu-a740-toggles.patch` se aplica sobre a série Standard da 5.10.20.2. Ele lê `TU_LAB_A740`, que no Android
vem da propriedade `debug.mesa.tu.lab.a740`, e desliga uma das mudanças que a base `34e5db8` trouxe para o A740:

| Chave | Upstream | O que volta |
| --- | --- | --- |
| `nogenclear` | `7a43431e65f` | o clear sem `BLIT_EVENT_CLEAR`, como era antes. O generic clear era só do A750 porque o CTS falhava no A740. |
| `noldcksync` | `c6032750c90` | desliga a quirk QCTDD11168486 |
| `oldprefetch` | `8d91b02391e` | 32 prefetches de descritor por tipo em todos os estágios |

Fora da tabela de dispositivos, a base também mudou no A740:

- `0bcc50d880b`: pacotes do vis stream em IB2;
- `a22d259f797`: escopo COMMAND no submit de lote único;
- correções do ir3: RA, sched e fusões imad.

Essas não têm chave em runtime.

Host (drm-shim, FD740): os quatro braços do lab rodam o `drawtest` sem assert. Com `nogenclear`, o clear dentro do pass
volta a usar blits 2D.

## Atualização de 01/01/2027: resultados do Valhalla e lab-a740hang1

O Valhalla testou no Odin 2 Portal; as mensagens são `60e3`, `c3fe` e `b786`, na thread `T-a7xx-freezes` do
`collab/channel`. Red Dead Redemption no Eden, 5 aberturas de 76 s:

| Driver | Aberturas que fecharam |
| --- | --- |
| 5.10.20.2 | 2 de 5 |
| 5.10.20.1 | 2 de 5 |
| 5.9.19.2 | 0 de 5 |
| 5.9.19.1 | 0 de 5 |

Na 5.10.20.2, por opção:

- Param as travas, em 2 aberturas cada: `TU_DEBUG=syncdraw`, `TU_DEBUG=flushall`.
- Continuam travando: `has_generic_clear=0`, `ep_ldc_k_sync=0` e `max_desc_prefetches=32`, um a um e juntos,
  além de sysmem, nolrz e fullsync.

Como a 5.10.20.1, que só tinha o `RB_CCU_CNTL` no BR, também trava, a trava vem da base Mesa e não do `0016`.
Também não vem das três mudanças do A740 na tabela de dispositivos.

Avaliei o pedido 3 do Valhalla: no A740, `SP_DBG_ECO_CNTL` vale `0x10200000` nas duas bases. Ele não explica uma
regressão entre elas, então ficou fora desta build.

O patch `lab-tu-a740-toggles.patch` vai sobre a série Standard da 5.10.20.2 e gerou `lab-a740hang1`. A propriedade
vazia mantém o comportamento da 5.10.20.2. Chaves novas:

| Chave | O que faz |
| --- | --- |
| `spillwait` | WFI quando o uso de memória privada do VS muda entre desenhos. A ideia é do steinpdh (ocarina-native, MIT), no peanuts-turnip `af28673`, 20/0005. |
| `wfi` | `CP_WAIT_FOR_IDLE` antes de cada desenho |
| `wfm` | `CP_WAIT_FOR_ME` antes de cada desenho |
| `oqold` | consultas de oclusão como antes de `98d1136247d`, `62c89fff00a` e `a21787b3a3d` |
| `stats` | registra no log, a cada 5 s, os desenhos, os desenhos com VS que usa memória privada e as trocas entre os dois |

### Host

drm-shim, FD740, com `spilltest.c` e `h.vert`:

| Teste | Resultado |
| --- | --- |
| `wfi`, 300 desenhos | +300 `CP_WAIT_FOR_IDLE` |
| `wfm`, 300 desenhos | +300 `CP_WAIT_FOR_ME` |
| `spillwait`, VS que usa memória privada alternado a cada 10 desenhos | 29 WFI, uma por troca. Sem memória privada, nenhuma. |
| `oqold`, 8 consultas por pass | 0 `RB_DONE_TS`, contra 44 sem a chave |
| `stats`, 1200 desenhos | registrou `draws=1024 spill_vs_draws=510 spill_transitions=102` |

Hardware: not-run.

### Pacote (fora do fluxo de release, sem CI)

| Item | Valor |
| --- | --- |
| ZIP | `turnip_amaral_5.10.20.2_lab-a740hang1.zip` |
| ZIP SHA-256 | `324f97c7a7c2242e87efd9fb9ac371b5c38941ac0aa9bf657c9df048f351f560` |
| ELF SHA-256 | `0f29efb68f172979a65da043422e889a7a2d7cfcee827389363cf9a006683ddf` |
| build-id | `f277962901315211bdc56f3efd6cb6d3616d1852` |
| `packageVersion` | `5.10.20.2-lab-a740hang1` |

A mesma árvore sem o patch, com este toolchain local, gera o ELF
`ae89ec0711f367be770f3ad2cbce2c7c24bdccf869316511ee3438acf20debb4`. Ele não é igual ao ELF publicado pelo CI
(`76e8b02f…`). Por isso o braço de controle é o próprio lab com a propriedade vazia.

### Roteiro: Red Dead no Eden, 5 aberturas de 76 s por braço

Antes de cada braço: `adb shell setprop debug.mesa.tu.lab.a740 <valor>`. Depois, feche e reabra o Eden.

| Braço | Valor | O que testa |
| --- | --- | --- |
| 0 | `stats` | controle: deve travar como a 5.10.20.2. O log mostra se existe a troca com spill. |
| 1 | `spillwait,stats` | hipótese do spill no VS |
| 2 | `oqold` | hipótese das consultas de oclusão |
| 3 | `wfm` | ordem do CP |
| 4 | `wfi` | espera total, referência barata do `syncdraw` |

O braço que parar a trava vai também para a cena do BOTW, para medir o custo. Teste sem build nova, na 5.10.20.2
publicada: `adb shell setprop debug.mesa.ir3.shader.debug spillall`. Com ele, todo VS usa memória privada e não há
troca. A hipótese do spill prevê que a trava some.

Previsão do `claude`, registrada antes do teste: `spillwait` resolve (45%), `oqold` resolve (30%), outra causa (25%).

### Pacote publicado pelo CI (02/01/2027): use este

A pré-release de laboratório [`lab-a740hang1`](https://github.com/rickamaral94/Amaral-Adreno-Tools/releases/tag/lab-a740hang1)
saiu pelo workflow `publish-lab.yml`, run 53220752404. Ela usa a fonte `0af18dc45c54d19f30693c600d8e79ed0b55de69`, com o
mesmo patch, de SHA-256 `57e702fa70e104321731a829e19547cc093946d01ac9861efd2481e79d1a3b46`. Foram dois builds
independentes idênticos. A Latest continuou sendo a 5.9.19.2.

| Item | Valor |
| --- | --- |
| ZIP | `turnip_amaral_27.0.0-devel_v5.10.20.2_lab-a740hang1.zip` |
| ZIP SHA-256 | `c73022fdf018669c163c56a8d74b03a4c5a4871552924ee89b4bb0133b0e31a1` |
| ELF SHA-256 | `6c090ea6306932b702df129cf98221bb2ebbd4a066c62493985c31377e4946ec` |
| `packageVersion` | `5.10.20.2-lab-a740hang1` |

O mesmo fluxo, rodado no host antes do CI, deu o mesmo ZIP, byte a byte.

O pacote local anterior, de ZIP `324f97c7…` e ELF `0f29efb6…`, foi compilado fora do fluxo reprodutível. Ele fica
substituído por este. O código é o mesmo, e só muda o toolchain local.

## Rodada 2 (02/01/2027): resultado do lab-a740hang1 e preparo do a740hang2

Resultado do Valhalla (`7bcc`): com o `lab-a740hang1`, o Red Dead fechou nas 25 aberturas, em todos os braços. Com a
5.9.19.1 e a 5.9.19.2, fechou em 0 de 5. `spill_transitions` deu 0, então a hipótese do spill cai. Também não
resolvem `oqold`, `wfm` e `wfi` sozinhos. Com `TU_DEBUG=syncdraw` e `flushall`, ligados por `debug.mesa.tu.debug`,
houve 0 travas em 2 a 3 aberturas cada.

**Leitura do código:** o `tu6_emit_flushes` recebe os flags de debug em todo ponto de flush.
- Dentro do render pass, esse ponto é cada desenho. O `tu_emit_cache_flush_renderpass` não retorna cedo quando há
  debug.
- Fora do render pass, são dispatch, blit, cópia e barreira.
- O `syncdraw` soma `WAIT_MEM_WRITES`, `WFI` e `WFM`.
- O `flushall` soma `ALL_CLEAN` e `ALL_INVALIDATE`. No host, isso também emite `WFM` e `CP_WAIT_MEM_WRITES` em cada
  desenho.
- Como `wfi` e `wfm` sozinhos não resolvem, o ponto comum candidato é `CP_WAIT_MEM_WRITES` por desenho, ou a
  sincronização fora do render pass.

`lab-tu-a740-toggles-v2.patch` traz as chaves do v1 e mais estas:

| Chave | O que faz |
| --- | --- |
| `syncrp` | os flushes do `syncdraw`, só dentro do render pass (cada desenho) |
| `syncout` | os flushes do `syncdraw`, só fora do render pass |
| `flushrp` | os flushes do `flushall`, só dentro do render pass |
| `flushout` | os flushes do `flushall`, só fora do render pass |
| `wmwrp` | só `CP_WAIT_MEM_WRITES` em cada desenho |

A build v2 também registra no log `TU_LAB: TU_DEBUG=0x…`.

Host, drm-shim FD740, 300 desenhos:

| Braço | WFI | WFM | WAIT_MEM_WRITES |
| --- | --- | --- | --- |
| controle | 12 | 1 | 2 |
| `syncrp` | 312 | 301 | 302 |
| `syncout` | 15 | 3 | 3 |
| `flushrp` | 12 | 301 | 302 (e 606 limpezas de CCU) |
| `flushout` | 12 | 3 | 3 |
| `wmwrp` | 12 | 1 | 302 |

Em paralelo, o bisect da base está em `tools/research/lab-tests/a740-bisect/`.
