# Testes de host dos patches 0011–0015 (porte do ARMSX2)

Todos rodam no host com o Turnip em `drm-shim` (`FD_GPU_ID=740`), compilado a partir da série 5.9.19.2.

- `dyncopy_equiv.c` testa os patches `0013` e `0014`. Ele compila `vk_graphics_state.c` da 5.9.19.1 e da 5.9.19.2
  com `-DNDEBUG`, como no build Android, e renomeia a função com `objcopy --redefine-sym` para `old_copy` e
  `new_copy`. Em seguida, compara o destino bit a bit em estados aleatórios, com NaN e -0.0 incluídos.
  - Resultado: 3.000.000 de iterações, 0 diferenças.
  - Controle: uma mutação que retira a exclusão de NaN em `rs.line.width` gera 22 diferenças em 300.000 iterações.
- `zmode.c`, com os shaders `f_*.frag` e `s.vert`, testa o patch `0015`. O shader escreve `gl_FragDepth` com
  `depth_any`, `greater`, `less` e `unchanged`, sob `LESS` (1) e `GREATER` (4), com o LRZ ligado e com
  `TU_DEBUG=nolrz`.
  - O z_mode foi lido com um `fprintf` temporário, guardado por `TU_ZMODE_PRINT`, posto antes de
    `GRAS_SU_DEPTH_PLANE_CNTL`. Ele não faz parte de nenhum patch.
  - Valores: 1 = LATE_Z, 2 = EARLY_Z_LATE_Z. Os resultados estão em `zmode-5.9.19.1.txt` e `zmode-5.9.19.2.txt`.
- `cs_bo_stress.c` testa o patch `0011`. Ele grava 420 vezes um command buffer, com resets, alternando gravações
  pequenas (8 draws) e grandes (400.000 draws), e conta os page faults menores de cada gravação grande. O resultado
  está em `cs_bo_faults_5.9.19.1_vs_5.9.19.2.txt`.
