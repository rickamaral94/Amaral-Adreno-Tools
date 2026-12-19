# Triagem do Turnip do ARMSX2 (`bmdhacks/armsx2-turnip`, tag `axfl3-011`)

Data: 19/12/2026. Fonte: o fork público, branch `armsx2/main` e a tag `axfl3-011`
(`ffd48383`). Ele usa a mesma base que a série 5.9.19.1, o upstream `8e0f6be` de
18/11/2026, e foi rebaseado sobre o main de 03/12. São 101 commits próprios (Brian
Degenhardt e colaboradores). A licença é a do Mesa (MIT). Ao portar um commit,
preservar a autoria original.

O "teste" abaixo foi feito com `git apply --check` sobre `14788da`, a série
5.9.19.1 standard.

## A — Candidatos para a próxima candidata (risco baixo, geral)

Em 19/12 os quatro itens entraram na candidata 5.9.19.2 como `0011`–`0015` (o item da cópia de estado dinâmico
ocupa dois patches). A validação de host está nas [notas](../releases/mesa-27.0.0-devel-v5.9.19.2.md).

| Commit | O que faz | Aplica | Observação |
|---|---|---|---|
| `5f28b1d723b` tu: keep the BOs a command stream grew across a reset | Mantém os BOs de 4 MiB do cs entre resets; evita ~1.024 page faults por quadro (~3 ms de CPU no A77) em command buffers > 4 MiB | limpo | CPU apenas; libera os BOs depois de 128 gravações sem uso |
| `8c968a19158` tu: read MemAvailable … at most every 100 ms | Cache de 100 ms no budget de memória (`/proc/meminfo` custava 64–88 µs por consulta; o VMA consulta a cada quadro ou submit) | rebase pequeno | DXVK/VMA consultam o budget com frequência |
| `bc093ad2020` + `548e08fdd51` vulkan/runtime: skip unchanged groups in the dynamic state copy | Pula grupos idênticos na cópia de estado dinâmico a cada bind de pipeline; dizem que o resultado é idêntico bit a bit, incluindo os bits de dirty | 1º limpo, 2º rebase | Validar no host com dEQP-VK.dynamic_state/pipeline |
| `008abe3382b` tu: test depth early for a depth-writing shader with a safe direction, without LRZ | Em sysmem, um shader que escreve gl_FragDepth com direção declarada (`depth_less`/`depth_greater`/`unchanged`) compatível com o compare op passa a usar EARLY_Z_LATE_Z em vez de LATE_Z | limpo | Liga-se à pergunta da Amaral.16 (BOTW); revisar a regra de segurança antes |

## B — A/B no Odin (A740) antes de decidir

- **Memória cached-coherent.** A Qualcomm aloca tudo IO-coherent com mapeamento
  cached. O ARMSX2 ligou o equivalente no A722 e no 8xx KGSL: média de −8,6% no
  A722 e −8,2% a 5x no A830. Não ligou nem mediu no 740. Dá para testar no 740 sem
  build: `tu_override_uncached_as_cache_coherent=true` (o xmlconfig lê o env pelo
  nome da opção).
- **Custo de replay por draw no autotune.** Fórmula `draws*(per_draw + per_draw_bin*bins_replay) + per_bin*bins_replay`,
  com a constante 72.000 para o FD740, medida num Retroid Pocket Nova (740): tempo
  de quadro 0,949 em 20 dumps. Não aplica (o autotune mudou) e precisa de port.
  Só importa onde o autotune escolhe GMEM.
- **Swapchain UBWC no Android** (`ee5882dac2d`, `2293f1f8c06`, `5f89a2fe195`,
  `119beefe29b`). Pedir buffer comprimido ao gralloc permite que a DPU rotacione
  sem composição na GPU. Ganho só em painel nativo retrato mostrado em paisagem.
  No Nova, sem efeito. Tem a chave `TU_SWAPCHAIN_UBWC=0`. Risco: imagem corrompida
  num gralloc cujo flag de UBWC o handle não carrega.
- **TP_UBWC_FLAG_HINT no 740** (`efe4073154f`, `ffd4838348f`). Sobrepõe o nosso
  `0003-oneui-ubwc.patch` (valor fixo True no FD740 KGSL). Segundo eles, o valor
  varia por sistema e se perde no power collapse. Por isso detectam o valor
  carregando o EGL/GLES do sistema dentro do driver e lendo o registrador depois de
  512 clears. É intrusivo demais para copiar. O que dá para aproveitar é conferir,
  no Odin, se o True fixo está certo (blits com BLIT_OP_SCALE entre drivers).
- **Restauração de registradores do a7xx após preempção** (`88ced17df46`,
  `4429a519026`, `b471cd9eb83`). Corrige flicker em GMEM quando o compositor
  preempta o passe. Só foi testado no A722, e dois chip ids perdem o device com
  ele. Fica guardado para quando houver um relato do sintoma.

## C — Não absorver agora

- Flush implícito por draw em feedback loop (a6xx e a7xx). Muda a semântica para
  o emulador deles, que o detecta pelo prefixo `axfl` em `driverInfo`. O Turnip
  stock exige barreira, o que confirma a resposta dada ao BOTW em 13/12.
- Submit em thread e segunda fila gráfica no KGSL (14 e 15/12): uma reversão e
  vários consertos em sequência; está imaturo.
- `vkCmdDrawRunARMSX2`: extensão privada.
- Itens específicos do a6xx (610, 613 e 650), tabela do A722, linhas 845/850
  (comparar com o nosso `0002`), Wayland/ROCKNIX.
- `87bd663892e` (estado estático para dinâmico deixando um grupo velho no slot):
  pode ser um bug real, mas o conserto marca todo o estado dinâmico como sujo a
  cada bind, o que custa CPU. Antes, reproduzir e fazer uma versão estreita.
- `VK_EXT_external_memory_host` no KGSL (`67ba1000411`, `1a537e24ba6`): é recurso,
  não ganho; reavaliar se algum port pedir.
- PGO no pacote Android: é uma ideia de processo. Exige uma rodada instrumentada
  no aparelho.
