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
