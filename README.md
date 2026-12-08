# Reconstrução Regional — Taió Plumbing System

Mapa animado que mostra onde estava Taió (SC) de 300 milhões de anos até hoje, a partir de um modelo global de placas. Versão 1.0.

**Acesso:** https://thubaraleii.github.io/geoword/

No [3D regional (panorama)](https://thubaraleii.github.io/PANORAMA/panorama_3d_taio.html), é o botão **Paleomapa**.

## Momentos marcados

| Momento | Idade usada | Latitude de Taió no modelo |
|---|---|---|
| Grupo Itararé | 300 Ma | 50° S |
| Formação Irati | 278 Ma | 44° S |
| Magmatismo Serra Geral (intrusões) | 134 Ma | 28° S |
| Hoje | 0 | 27° S |

As idades são de referência. Para o Irati, Santos et al. (2006) obtiveram idade mínima de 278,4 ± 2,2 Ma, e trabalhos posteriores publicaram valores próximos de 275,8 Ma. Para o Serra Geral, 134 Ma segue a idade regional de Janasi et al. (2011); não é uma datação das intrusões de Taió.

Etendeka (Namíbia), o par africano do magmatismo do Paraná, aparece como referência: no modelo fica a cerca de 600 km de Taió em 134 Ma e a 6.500 km hoje.

## O que o mapa mostra e o que não mostra

- Mostra a **posição das placas** em cada idade, segundo o modelo.
- Os contornos de terra são os **atuais**, girados junto com as placas. **Não são paleocostas, mares antigos nem paleogeografia de ambientes.**
- A latitude é mais confiável que a longitude, e a incerteza cresce com a idade.

## Uso

Abrir `reconstrucao_regional.html` no navegador. É um arquivo autônomo (cerca de 1 MB), sem bibliotecas externas. Arraste para girar, use a roda do mouse para aproximar. O parâmetro `?ma=` abre o mapa parado em uma idade (de 0 a 300).

## Gerar de novo

1. Baixar `Merdith_etal_2021_ESR_v1.2.4.zip` do Zenodo (10.5281/zenodo.13635864) e extrair.
2. Rodar `python gerar_regional.py CAMINHO_DO_MODELO` (requer `pygplates` e `numpy`).

| Arquivo | Conteúdo |
|---|---|
| `gerar_regional.py` | Lê o modelo e monta a página |
| `modelo_pagina.html` | Molde da página (desenho e controles) |
| `reconstrucao_regional.html` | Produto gerado |
| `index.html` | Redireciona para o produto |

## Referências

1. Merdith, A. S. et al. (2021). Extending full-plate tectonic models into deep time: Linking the Neoproterozoic and the Phanerozoic. *Earth-Science Reviews*, 214, 103477.
2. Santos, R. V. et al. (2006). SHRIMP U–Pb zircon dating and palynology of bentonitic layers from the Permian Irati Formation, Paraná Basin, Brazil. *Gondwana Research*, 9(4), 456–463.
3. Janasi, V. A.; Freitas, V. A.; Heaman, L. M. (2011). The onset of flood basalt volcanism, Northern Paraná Basin, Brazil: A precise U–Pb baddeleyite/zircon age for a Chapecó-type dacite. *Earth and Planetary Science Letters*, 302, 147–153.
4. Milani, E. J. et al. (2007). Bacia do Paraná. *Boletim de Geociências da Petrobras*, 15(2), 265–287.

## Licença e uso

Código: MIT. Produtos gerados (página e figuras): CC BY 4.0, com atribuição ao autor. O modelo de placas é de Merdith et al. (2021), CC BY 4.0. O material é interpretativo, fornecido “como está”.

Bibliotecas e ferramentas de terceiros, com suas licenças: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Créditos e fontes de dados

| Fonte | Uso | Termos |
|---|---|---|
| Merdith et al. (2021), modelo de placas v1.2.4 | Rotações, contornos de continentes e costas | CC BY 4.0 — Zenodo 10.5281/zenodo.13635864 |

## Como citar

JESUS, A. H. de. Reconstrução Regional — Taió, versão 1.0. 2026. Taió Plumbing System, UFSC. Disponível em: https://thubaraleii.github.io/geoword/.

## Autoria

Afonso Henrique de Jesus — Mestrado em Geologia, UFSC.
