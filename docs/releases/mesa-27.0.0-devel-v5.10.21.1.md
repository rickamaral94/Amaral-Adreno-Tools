# Turnip Amaral 27.0.0-devel v5.10.21.1

## Classificação

**Pré-release para A/B.** A Latest continua a 5.9.19.2. Publicada a pedido do Rick em 02/01/2027, para corrigir a
trava da GPU no A740 que tirou a série 5.10 da Latest.

## Base rastreável

- Mesa: `27.0.0-devel`
- Mesa commit: `34e5db8952f1ab54c9559cb9c8580ab6acd25218`
- Mesa HEAD: pan/midgard: Fix helper invocation analysis with infinite loops
- Commit anterior: `34e5db8952f1ab54c9559cb9c8580ab6acd25218` (5.10.20.2): a Mesa é a mesma
- Vulkan headers: `1.4.370`
- Backend: Turnip/Freedreno + KGSL
- ABI: Android AArch64 (`armv8-a`)
- Toolchain: Android NDK r29

## Mudanças em relação à 5.10.20.2

Entra o `0017-tu-revert-per-tile-outside-occlusion-queries.patch`, no fim da série Standard (a OneUI também o
herda).
- Ele reverte o upstream `a51bb292f1b` ("tu: Count occlusion queries outside of render passes around each tile") e a
  preparação `a788d2fe94e`, que não muda comportamento. Os dois vêm do MR 45904.
- Fica o `0dd04efaaf4`, a contagem por tile do autotune.
- Uma consulta de oclusão começada fora do render pass volta a ter um só par `ZPASS_DONE` em volta do que contém, como
  na 5.9.x.
- O custo: volta a contagem a menos que o `a51bb292f1b` corrigia, quando o GMEM é preemptado entre tiles.

## Como a causa foi achada

No Odin 2 Portal (A740, Android 17), o Red Dead Redemption no Eden travava a GPU na abertura com a 5.10.20.1 e a
5.10.20.2, com status KGSL `00E30405` no contexto do Turnip. Com a 5.9.19.x, não travava.

Nenhuma opção de depuração resolveu: `syncdraw`, `flushall`, `sysmem`, `nolrz`, `nocb`, `has_generic_clear=0` e
`has_event_write_sample_count=0` continuaram travando.

O bisect passou pelos 613 commits upstream entre `8e0f6be` e `34e5db8` que tocam `src/freedreno`, `src/vulkan`,
`src/compiler`, `src/util` ou `include`. Cada ponto foi um pacote de lab, testado pelo Valhalla:
- o ponto 325 ficou limpo;
- o ponto 344 travou;
- na 5.10.20.2, reverter só o `a51bb292f1b` resolve, e reverter só o `0dd04efaaf4` não resolve.

Os pacotes e o registro estão em `tools/research/lab-tests/a740-bisect/`.

## Teste de campo (Valhalla, 02/01/2027, Odin 2 Portal, A740)

Feito com o pacote de lab `a740rv-oqq`, que tem o mesmo diff do `0017` sobre a 5.10.20.2.

| Teste | Resultado |
| --- | --- |
| Red Dead no Eden, 5 aberturas de 76 s | 0 fechamentos, 0 travas do Turnip (5.10.20.2: trava em quase todas) |
| Red Dead jogado a pé, cerca de 9 min | 29,3 a 30,0 FPS, 0 travas |
| 12 jogos do Eden, até a tela de título | 0 travas; imagem igual a olho; FPS no limite do jogo, como na 5.9.19.1 |
| BOTW recomp, caverna, GPU a 99%, 3 rodadas de 12 medidas | 57,86 FPS, contra 57,84 da 5.10.20.2 e 55,96 da 5.9.19.2 (+3,4%) |
| FC 27 nativo, primeiro tempo | 0 travas, FPS equivalente à 5.9.19.1 |

- O FC 27 com a 5.10.20.2 também não travou em cerca de 10 min nesse dia. Por isso, esta versão não afirma corrigir o
  FC 27.
- A média da 5.9.19.2 no BOTW exclui uma medida com pausa isolada de 0,4 s; com ela, dá 55,59.

**Não testado:**
- Red Dead a cavalo e em tiroteio;
- TOTK;
- sessões acima de 20 min;
- outros chips além do A740;
- o pacote publicado (o teste foi com o lab de mesmo diff);
- CTS e VVL.

## Relato ao upstream

Há um rascunho em `tools/research/lab-tests/a740-bisect/next-candidate/UPSTREAM-REPORT.md`, no branch de trabalho.
Ainda não foi enviado; o envio depende do Rick.

## Variantes

- Standard: Android/KGSL universal.
- OneUI: mesmo código e recursos, com o ajuste UBWC isolado para FD740/KGSL.

## Política desta publicação

Toda mudança passa por candidata. Promoção exige evidência vinculada ao SHA
Mesa, fingerprint e hashes Standard/OneUI. Build reproduzível não prova
compatibilidade, conformidade ou ganho de desempenho. Defaults de compiler,
suballocadores e perfis por título permanecem upstream; patches de pesquisa
não são aplicados aos pacotes distribuídos.

