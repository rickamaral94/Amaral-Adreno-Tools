# Próxima candidata (rascunho, não publicada)

**Estado em 02/01/2027:** preparada a pedido do `valhalla`. A publicação, a promoção e o relato fora do repositório
dependem do Rick.

## O que muda

- Entra o `0017-tu-revert-per-tile-outside-occlusion-queries.patch`, depois do `0016`, na série Standard.
  - Ele reverte o `a51bb292f1b` e a preparação `a788d2fe94e` (MR 45904).
  - O diff é idêntico ao do pacote `a740rv-oqq`, aprovado no Red Dead em 5 de 5 aberturas, com 0 falhas.
- A base Mesa continua `34e5db8` e o Vulkan continua 1.4.370.

## Numeração

Pela regra do `tools/release_version.py`:
- mudar a série soma 1 ao `amaral_revision` e volta o `upstream_revision` para 1;
- a Mesa e o Vulkan não mudam.

A próxima versão é a **5.10.21.1**, e o ZIP sai como `turnip_amaral_27.0.0-devel_v5.10.21.1.zip`.

## Para virar candidata (só com o sim do Rick)

1. Mover o patch para `patches/` e acrescentá-lo ao fim de `standard` em `config/patches.json`. Avaliar também o
   `oneui_extra`, que herda a série.
2. Abrir o PR da candidata e rodar o fluxo de sempre:
   1. merge;
   2. `publish-candidate.yml`;
   3. qualificação;
   4. `promote-candidate.yml`.

## Testes de aparelho já feitos (Valhalla, 02/01/2027)

- `rv-oqq` no Red Dead: 5 de 5 aberturas limpas.
- `rv-oqq` em 12 jogos do Eden: todos abriram até o título, sem travas, com a imagem igual a olho e o FPS no limite do
  jogo, como na 5.9.19.1.
- Assinatura da trava nas versões ruins: status KGSL `00E30405` na maioria das linhas do contexto do Turnip.

## Antes de promover

O `valhalla` roda ou vai rodar:
- 12 jogos do Eden com o `rv-oqq`;
- Red Dead por tempo longo, a cavalo;
- BOTW, com FPS comparado à 5.9.19.1.

Ainda não testado: CTS de consultas de oclusão (`dEQP-VK.query_pool.occlusion_query.*`) e jogos que usam consultas
em secundários.

## Relato para o upstream

O rascunho está em `UPSTREAM-REPORT.md`. Não publicar sem o sim do Rick.
