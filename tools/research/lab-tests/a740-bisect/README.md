# Bisect da base Mesa: trava do A740 na série 5.10

- **Sintoma:** o Red Dead Redemption trava a GPU no Eden (Odin 2 Portal, A740).
- **Intervalo:** a 5.9.19.x (Mesa `8e0f6be`) não trava e a 5.10.20.x (Mesa `34e5db8`) trava.
- **Evidência:** `tools/research/lab-tests/a740-eden-hang/README.md` e as mensagens `7bcc` e `7627` em
  `T-a7xx-freezes`.
- **Já descartados:** o `0016`, as mudanças do A740 na tabela de dispositivos, o spill no VS, as consultas de
  oclusão e WFI ou WFM isolados antes de cada desenho.

## Método

São 613 commits de upstream no intervalo que tocam `src/freedreno`, `src/vulkan`, `src/compiler`, `src/util` ou
`include`. Cada ponto Q é um patch de lab sobre a série Standard da 5.10.20.2. Ele transforma essas pastas na árvore
do upstream naquele commit, com a mesma série aplicada. A diferença é calculada entre as duas árvores já com os
patches. Ficam de fora as listas de CI, os testes e os logs de referência do decode. As outras pastas não entram no
Turnip e continuam em `34e5db8`.

| Ponto | Posição | Upstream | Observação |
| --- | --- | --- | --- |
| `bis-q1.patch` | 153 de 613 | `6c9e611c8f1` (24/11/2026) | O `0002` não aplica nesse ponto, porque a entrada do A825 ainda não existe. Isso só afeta A8xx. |
| `bis-q2.patch` | 306 de 613 | `e038bee871d` (04/12/2026) | série inteira |
| `bis-q3.patch` | 459 de 613 | `5f660c483c8` (15/12/2026) | série inteira |
| `bis-p382.patch` | 382 de 613 | `8252ff30aec` | série inteira; entre o Q2 e o Q3 |
| `bis-p536.patch` | 536 de 613 | `f2956e896bc` | série inteira; entre o Q3 e `34e5db8` |

Todos compilam para Android no host e passam em `check_a840_topology` e `check_vulkan_roadmap`.

## Leitura

| Resultado | O primeiro commit ruim está entre |
| --- | --- |
| Q1 trava | `8e0f6be` e Q1 |
| Q1 limpo, Q2 trava | Q1 e Q2 |
| Q2 limpo, Q3 trava | Q2 e Q3 |
| Q3 limpo | Q3 e `34e5db8` |

Na rodada seguinte, o trecho escolhido é dividido de novo em 4.

## Rodada 1 (Valhalla, 02/01/2027, Red Dead, 76 s por abertura)

O Valhalla conferiu os SHA-256 dos quatro pacotes.

| Braço | Fechou | Travas ANY |
| --- | --- | --- |
| 5.9.19.1 (controle bom) | 0/5 | 0 |
| `bis-q2` | 0/5 | 0 |
| `a740hang2` `syncrp` | 4/4 | 4, 4, 1, 4 |
| `a740hang2` `wmwrp` | 3/4 | 1, 1, 1, 20 |
| `a740hang2` `syncout` | 3/4 | 1, 7, 1, 1 |

- O `bis-q2` limpo põe o primeiro commit ruim depois do 306. O `bis-q3` está em teste.
- Pelo resultado do Q3, o Valhalla testa o `bis-p382` (se o Q3 travar) ou o `bis-p536` (se o Q3 ficar limpo).
- Nenhuma das chaves divididas do `a740hang2` segura a trava. O log confirmou as chaves ativas e `TU_DEBUG=0x0`.
- Só o `syncdraw` inteiro segurou até aqui. Ele está em um novo teste no mesmo pacote, para confirmar.

## Rodada 2 (Valhalla, 02/01/2027)

O Valhalla marcou um ponto como ruim com uma trava só, sempre com a 5.9.19.1 limpa na mesma rodada.

- `bis-q3` travou na 1ª abertura (ANY=2).
- `bis-p382` travou na 1ª abertura (ANY=3).
- Com isso, o primeiro commit ruim fica entre o 307 e o 382.

Outros resultados da rodada:
- O `syncdraw` no `a740hang2` também fechou (ANY=2). Por isso, "o `syncdraw` segura" deixa de valer; as 2 aberturas limpas da rodada 0 eram amostra pequena.
- O `nocb` fechou (ANY=14).
- `syncrp`, `wmwrp` e `syncout` fecharam em quase todas as aberturas.

**Correção:** `TU_DEBUG_FLUSHALL` é o bit 9 (`0x200`) e `TU_DEBUG_SYNCDRAW` é o bit 10 (`0x400`). A `b143` tinha os dois trocados.

Pontos e reverts da rodada 3:

| Pacote | O que é |
| --- | --- |
| `bis-p325.patch` | upstream `27a7e30175b`, 325 de 613 |
| `bis-p344.patch` | upstream `c0eb605afdf`, 344 de 613 |
| `bis-p363.patch` | upstream `a48b1128e72`, 363 de 613 |
| `rv-ei.patch` | 5.10.20.2 com `7578f49e1fd` revertido ("ir3: allow (ei) in non-start blocks in uniform control flow") |
| `rv-oq.patch` | 5.10.20.2 com `a51bb292f1b`, `a788d2fe94e` e `0dd04efaaf4` revertidos (contagem de amostras por tile) |

O `7a43431e65f` ("tu: Enable generic clear on all A7XX") fica fora. `has_generic_clear=0` já travou na 5.10.20.2, e a chave `nogenclear` do lab cobre o mesmo teste.

Os commits do trecho 307 a 382 que tocam `src/freedreno` são estes: 7a43431e, d4fa0bb9, e95c868c, 55875927, f059877, bbbda0aa, f490b672, 71b1ea63, 64610043, bd7fda0b, 1fb39f03, 674f7994, f53fafe8, 9a0035bb, 2207002d, 5aaf4146, cebb8eac, b8898c36, 27a7e301, bc467221, 42ebaf85, 8212596d, 0dd04efa, a788d2fe, a51bb292, 51310dda, 34ac5bb8, b3068ad7, df4ac901, c0eb605a, 95d89eb3, b919d774, d1186f22, bbc69d54, e8933196, 37af98ad, 7578f49e, d52d64fa, 2a36486c, c3e169fe, f657bc38, ae269c12 e 4a8bf17d. O trecho também tem mudanças em NIR e em `src/vulkan`.

## Rodada 3 (Valhalla, 02/01/2027): trecho encontrado

Red Dead, 76 s, 1 abertura por braço, digests conferidos:

| Braço | Resultado | Travas ANY |
| --- | --- | --- |
| `rv-oq` | aberto | 0 |
| `bis-p325` | aberto | 0 |
| `bis-p344` | fechou | 8 |
| `bis-p363` | fechou | 23 |
| `rv-ei` | aberto, mas reprovado | 31 |
| `bis-p382` com `has_generic_clear=0` | fechou | 49 |
| 5.9.19.1 | aberto | 0 |

- O primeiro commit ruim está entre o 326 e o 344.
- Nesse trecho, o que muda em tempo de execução no A740 são `0dd04efaaf4`, `a788d2fe94e` e `a51bb292f1b`, a contagem de amostras por tile.
- A 5.10.20.2 sem esses três (`rv-oq`) não travou.
- A chave `oqold` da rodada 1 não cobria nenhum dos três, porque voltava mudanças anteriores das consultas.
- Por enquanto é só 1 abertura por braço limpo; o Valhalla confirma com mais 4.

Para separar o culpado:

| Pacote | O que volta |
| --- | --- |
| `rv-at.patch` | só `0dd04efaaf4` (autotune) |
| `rv-oqq.patch` | só `a51bb292f1b` e `a788d2fe94e` (consultas de oclusão) |

## Rodada 4 (Valhalla, 02/01/2027): culpado isolado

Red Dead, 76 s, digests conferidos.

| Pacote | Aberturas | Fechamentos | Travas ANY |
| --- | --- | --- | --- |
| `rv-oq` | 5 | 0 | 0 |
| `bis-p325` | 5 | 0 | 0 |
| `rv-oqq` (só `a51bb292f1b` e `a788d2fe94e` revertidos) | 1 | 0 | 0 |
| `rv-at` (só `0dd04efaaf4` revertido) | 1 | 1 | 15 |
| 5.10.20.2 com `has_event_write_sample_count=0` | 1 | 1 | 5 |

O `rv-oqq` ainda recebe mais 4 aberturas.

**Culpado:** `a51bb292f1b` ("tu: Count occlusion queries outside of render passes around each tile").
- O `a788d2fe94e` só reorganiza o código, sem mudar comportamento.
- O `0dd04efaaf4` (autotune) pode ficar.
- Desligar o evento acumulador não resolve. Então a causa não é o acúmulo, e sim onde o commit emite os pares `ZPASS_DONE` de uma consulta começada fora do render pass:
  - em cada tile, aninhados dentro do par do autotune;
  - no SYSMEM, em volta do `draw_cs`;
  - nos secundários, com zeramento e soma em `CP_MEM_TO_MEM`.
- Ainda não sei qual desses caminhos trava.

**Ressalva do Valhalla:** durante parte da noite, um leitor antigo de dmesg duplicou linhas. Contagens de ANY acima de zero podem estar infladas; zero continua zero.

`rv-a51.patch` é a 5.10.20.2 com só o `a51bb292f1b` revertido. É o revert mínimo, para confirmar e para o relato ao upstream.

## Lab `a740main` (02/01/2027, pedido do Valhalla)

O `lab-a740main.patch` traz a Mesa `main` em `0a72b89a4fd` (07/12/2026), com a série da 5.10.20.2 e o `0017` do
rascunho da 5.10.21.1.

- Desde o `34e5db8`, 64 commits mudaram `src/freedreno`, `src/vulkan`, `src/compiler`, `src/util` ou `include`. Entre
  eles está o trabalho de ir3 para a7xx do MR 47224 (`92fa93ea`, `efae8a08`, `59d564c7` e `58359c28`).
- O segundo trecho do `0007` não entra, porque o `989328d72a5` do upstream já corrige o mesmo caminho em
  `tu_shader_create`.
- Compila para Android no host.
- Ainda não foi testado no aparelho. O Valhalla vai compará-lo com o `rv-oqq` no BOTW e no Red Dead.
