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
