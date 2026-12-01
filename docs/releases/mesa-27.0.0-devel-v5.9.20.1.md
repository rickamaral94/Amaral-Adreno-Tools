# Turnip Amaral 27.0.0-devel v5.9.20.1

## Classificação

**Pré-release para A/B.**

## Base rastreável

- Mesa: `27.0.0-devel`
- Mesa commit: `a667be68f11224477d19aebaabc96ea2bc9e2fcf`
- Mesa HEAD: d3d12: Fix VP9 UV quantizer delta order when converting pipe to DXVA
- Commit anterior: `8e0f6be8759fa657e80f6cade416970097df1c81`
- Vulkan headers: `1.4.368`
- Backend: Turnip/Freedreno + KGSL
- ABI: Android AArch64 (`armv8-a`)
- Toolchain: Android NDK r29

## Atualização de 01/12/2026

A base foi confirmada com `git ls-remote` e fetch do SHA no Mesa oficial;
o espelho GitHub foi usado para obter o histórico de comparação.
São 911 commits desde a 5.9.19.1, antes de aplicar a série Amaral.
Headers continuam em `1.4.368`.

### Correções relevantes

- `09a0d20517e4` (MR 46494): evita uso de descriptor set após liberação no caminho de falha de criação.
- `cd38201df6d9` (MR 46498): preserva alinhamento de 64 bytes e tamanho correto do heap após reset do descriptor pool.
- `baa85bd07822` (MR 46332): corrige a espera KGSL de timestamps de uma fila sem sync FDs, evitando usar um vetor não inicializado.
- `98d11362`, `62c89fff`, `a21787b3`: ordenam escritas e disponibilidade de occlusion queries e cópia de resultados.
- `0bcc50d880bd` (MR 46146): emite em IB2 os pacotes de visibility stream modificados pela GPU, corrigindo hazards em command buffers simultâneos/secondary com GMEM.
- `07f3b0b45d36` e `8d91b02391e5` (MR 46648): limitam preload/prefetch de descritores por estágio e GPU. Benefício de FPS no Odin ainda não medido.
- `df84ca3e`, `175382d0`, `9fe3d908`: correções IR3 de phi, opcode e dependências do escalonador.
- `a5b7ecdf`: contabiliza orçamento de heap entre instâncias Vulkan.

### Integração Amaral

- O patch `0009` foi retirado: o mecanismo já está no upstream `2cf3bd78b8d4` (MR 46775), com ponteiro `const` e guardas antes do primeiro bind.
- O patch `0002` agora adiciona somente três aliases KGSL (A810/A812/A825). A812 vem de `ce19b2e1875b` (MR 46690) e A825 de `955dffdd67d2` (MR 46716).
- O antigo tuning externo A825 foi substituído pelo perfil Mesa: GMEM 2432 KiB, shared memory 32 KiB e VPC medium. Isso muda o perfil A825 e exige novo teste nessa GPU.
- A tabela manual de drm-shim foi retirada: o upstream gera a lista a partir da tabela de dispositivos.
- Os demais patches distribuídos foram preservados. OneUI mantém somente a diferença UBWC das duas entradas FD740/KGSL.

### Validação e limites

- Aplicação da série e política Mesa: Standard e OneUI verificadas localmente.
- Topologias A840 independentes e auditoria estrutural Vulkan Roadmap: passaram.
- Checks do projeto e testes de host: passaram; a dupla build local e a reprodução byte a byte passaram nas duas variantes. Veja o [relatório com hashes e limites](../audits/2026-12-01-mesa-refresh.md).
- Hardware desta candidata, CTS, VVL e A/B térmico: **not-run**. O teste do dono da 5.9.19.1 não é evidência para estes binários.
- Prioridades no Odin 2 Portal/A740: BOTW/TOTK, Eden e Gtavport; observar crashes, device lost, artefatos, tempos de quadro e uso de memória contra a 5.9.19.1. Repetir cache quente na captura de IR.
- A825: confirmar identificação, inicialização e cenas GMEM/SYSMEM com o novo perfil upstream. A840: repetir MUA3/Eden.

## Variantes

- Standard: Android/KGSL universal.
- OneUI: mesmo código e recursos, com o ajuste UBWC isolado para FD740/KGSL.

## Política desta publicação

Toda mudança passa por candidata. Promoção exige evidência vinculada ao SHA
Mesa, fingerprint e hashes Standard/OneUI. Build reproduzível não prova
compatibilidade, conformidade ou ganho de desempenho. Defaults de compiler,
suballocadores e perfis por título permanecem upstream; patches de pesquisa
não são aplicados aos pacotes distribuídos.

