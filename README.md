# Reconstrução Regional — Taió Plumbing System

Mapa animado que mostra onde estava Taió (SC) de 300 milhões de anos até hoje, a partir de um modelo global de placas. Versão 1.0.

**Acesso:** https://thubaraleii.github.io/geoword/

O Paleomapa já não tem atalho no 3D regional: o acesso é pelo cartão GeoWorld do hub. A animação da colocação das intrusivas ([Modelo Evolutivo](https://thubaraleii.github.io/paleo_evolution/modelo_evolutivo.html)) é acessada pelo Modelo Plumbing System.

## Correlação Paraná–Etendeka (exploratória)

O botão **Correlação** (ou `?correlacao=1` no endereço) mostra, a 134 Ma, os locais de amostras do Paraná e da Etendeka coloridos pelos grupos de duas redes neurais (SOM): a do projeto e a de Owen-Smith et al. (2021). As amostras da Etendeka foram classificadas pela rede do Paraná; a porcentagem na legenda é a parcela de cada grupo deles que cai no grupo ligado. Nas linhas, é a parcela das amostras de lá cuja amostra mais parecida do Paraná é do magmatipo ligado (para Tafelberg, Gramado ou Esmeralda). Diferenças entre laboratórios não foram calibradas. Os dados da camada estão em `correlacao.json` (só posição e grupo).

## Rochas do mundo (GLiM)

O botão **Rochas** (ou `?rochas=1`) pinta a litologia do mundo, em 13 classes de primeiro nível do GLiM (sedimentares, vulcânicas, plutônicas e metamórficas; água, gelo e sem dado ficam de fora), girando com as placas. A legenda filtra por tipo de rocha (com "Todas", "Só ígneas" e "Nenhuma"). **É a litologia de hoje carregada junto com a placa**, e cada área só aparece a partir da idade de base da unidade do mapa geológico mundial de Chorlton (2007, via Macrostrat) onde ela cai: faixas largas (um período, por exemplo), sem erosão, e áreas fora desse mapa ficam sempre visíveis. Não é a geologia da época. O contorno é simplificado (mais detalhe na América do Sul e na África; áreas muito pequenas somem). Gerada por `montar_geologia.py` (venv do GeoWorld, com pygplates) em `geologia.json`; cada peça é cortada pelos polígonos estáticos de Merdith et al. (2021) para girar com a sua placa. `montar_idades.py` junta o GLiM com a idade (16 tiles `carto/2/x/y` da Macrostrat, fonte 154) e reescreve `geologia.json`.

## Província Paraná–Etendeka (exposição, diques e acervo máfico)

O botão **Província** (ou `?provincia=1`) mostra, junto com as placas girando: a exposição atual do Serra Geral (CPRM no Brasil, unidades Pitanga, Paranapanema, Esmeralda, Torres, Chapecó, Palmas, Jaguarão e indivisa; GLiM nas áreas ligadas a ela fora da cobertura da CPRM, como Argentina, Paraguai e Uruguai, e na Etendeka), os corpos intrusivos básicos próximos (GLiM), os diques (483 traços da Bacia do Paraná e do Mapa Geológico do Brasil 1:2,5 M) e **todas as amostras máficas e ultramáficas do acervo GEOROC no Atlântico Sul e Norte** (28.680 análises em 5.977 locais, de idades variadas, um ponto por local). As que ficam perto da província ou das amostras do comparativo aparecem em cor cheia; as demais, apagadas.

- **Legenda:** cada linha liga e desliga a camada; os botões Atlântico Norte e Atlântico Sul filtram pela latitude de hoje (o Sul inclui exposição e diques). O "?" abre as fontes e os avisos.
- **Pop-up:** tocar num ponto mostra o tipo (vulcânica máfica, intrusiva máfica, ultramáfica), a posição de hoje, o número de análises e as rochas do local.
- **Poligonais das províncias:** a camada `provinciasmundo` do MyProject.gdb (8 polígonos desenhados pelo autor, sem nomes) aparece tracejada: 6 do CAMP (~201 Ma) e a Paraná e a Etendeka (~134 Ma). Os nomes de região são inferidos pela posição e a página avisa disso. Tocar num polígono abre o pop-up. Script: `montar_poligonais.py` → `poligonais.json`.
- A camada vale de 201 Ma até hoje: o CAMP aparece a partir de ~201 Ma, e o resto do Paraná–Etendeka, a partir de ~134 Ma.
- **Pontos separados no tempo:** cada ponto de rocha tem um vínculo. Com idade medida no GEOROC (MIN./MAX. AGE, intervalo estreito), 190–210 Ma = CAMP e 125–142 Ma = Paraná–Etendeka; sem idade (a maioria), vale cair dentro da poligonal correspondente (folga de ~25 km, porque as poligonais são simplificadas). Os demais não têm vínculo. Pontos do CAMP aparecem a partir de ~201 Ma (anel rosa); os do Paraná–Etendeka e os sem vínculo, a partir de ~134 Ma (anel laranja nos do Paraná–Etendeka). Os sem vínculo não são datados pela idade própria: aparecem juntos na fase do Atlântico, como antes. O pop-up diz se a idade é medida ou pela posição.
- Pode ficar ligado junto com a Correlação.

Limites: as amostras não são todas da província e não têm a mesma idade (o ponto marca onde a rocha foi coletada, não a idade do magmatismo); idade e referência original de cada análise não vêm nesta camada. A exposição é a mapeada, bem menor que a área total da província na literatura. Os diques da Etendeka (enxame da Skeleton Coast) ainda não estão: virão de McMaster et al. (2019). Karoo, Ferrar e Chon Aike ainda não têm polígono. Contornos de hoje, girados com as placas (não são as costas da época).

Dados: `montar_provincia.py` gera `provincia.json` (só leitura das fontes); `gerar_regional.py` atribui a placa a cada peça.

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
| `correlacao.json` | Dados da camada de correlação |
| `montar_provincia.py` | Monta `provincia.json` (exposição, diques, amostras GEOROC) |
| `provincia.json` | Dados da camada Província |
| `montar_poligonais.py` / `poligonais.json` | Poligonais das províncias (CAMP e Paraná–Etendeka), vindas do MyProject.gdb |
| `reconstrucao_regional.html` | Produto gerado |
| `index.html` | Redireciona para o produto |

## Referências

1. Merdith, A. S. et al. (2021). Extending full-plate tectonic models into deep time: Linking the Neoproterozoic and the Phanerozoic. *Earth-Science Reviews*, 214, 103477.
2. Santos, R. V. et al. (2006). SHRIMP U–Pb zircon dating and palynology of bentonitic layers from the Permian Irati Formation, Paraná Basin, Brazil. *Gondwana Research*, 9(4), 456–463.
3. Janasi, V. A.; Freitas, V. A.; Heaman, L. M. (2011). The onset of flood basalt volcanism, Northern Paraná Basin, Brazil: A precise U–Pb baddeleyite/zircon age for a Chapecó-type dacite. *Earth and Planetary Science Letters*, 302, 147–153.
4. Milani, E. J. et al. (2007). Bacia do Paraná. *Boletim de Geociências da Petrobras*, 15(2), 265–287.

## Rodar os scripts de montagem

Os caminhos das pastas locais não ficam no repositório: `montar_provincia.py`, `montar_poligonais.py`, `montar_geologia.py` e `gerar_regional.py` leem `GEOWORLD_DIR`, `BASE_CARTOGRAFICA` e `GDB_POLIGONAIS` de variáveis de ambiente ou de um `caminhos_locais.json` (fica só na sua máquina, está no `.gitignore`). Veja `caminhos.py`.

## Licença e uso

Código: MIT. Produtos gerados (página e figuras): CC BY 4.0, com atribuição ao autor; `correlacao.json`, `provincia.json` e as camadas de correlação e de província, CC BY-SA 4.0 (herdada do GEOROC e de Owen-Smith et al.). O modelo de placas é de Merdith et al. (2021), CC BY 4.0. O material é interpretativo, fornecido “como está”.

Bibliotecas e ferramentas de terceiros, com suas licenças: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Créditos e fontes de dados

| Fonte | Uso | Termos |
|---|---|---|
| Merdith et al. (2021), modelo de placas v1.2.4 | Rotações, contornos de continentes e costas | CC BY 4.0 — Zenodo 10.5281/zenodo.13635864 |
| Owen-Smith et al. (2021), *S. Afr. J. Geol.* 124(2), 481–498, material suplementar | Amostras da Etendeka na correlação | CC BY-SA 4.0 — Zenodo 10.25131/sajg.124.0034.sup-mat |
| Banco geoquímico GQMC (planilha GQMC_PICC; autor do arquivo: Valdecir de Assis Janasi) | Amostras do Paraná na correlação | Publicados só posição e grupo |
| CPRM/SGB — Geologia da Bacia do Paraná (litologia e estruturas) e Mapa Geológico do Brasil 1:2.500.000 | Exposição do Serra Geral e diques na camada Província | Dados abertos CPRM/SGB — citar a fonte |
| GLiM — Hartmann e Moosdorf (2012), *Geochem. Geophys. Geosyst.* 13, Q12004 (vetor LiMW_GIS 2015) | Exposição fora da cobertura da CPRM, corpos intrusivos básicos e a camada Rochas (litologia do mundo) | Uso informado como gratuito pelo responsável do projeto; o vetor não traz licença explícita (confirmar antes de redistribuir o arquivo original; aqui só vão polígonos simplificados) |
| Chorlton (2007), *Generalized geology of the world*, Geological Survey of Canada, Open File 5529, doi 10.4095/223767, servido pela Macrostrat (macrostrat.org) | Idade de base de cada área da camada Rochas | CC BY 4.0 (Macrostrat) — citar a fonte; é um mapa generalizado, em faixas largas de idade |
| GEOROC (Universidade de Göttingen), DOI 10.25625/2JETOA, versão 15 (2026-09), e as referências originais de cada análise | Amostras máficas e ultramáficas do Atlântico | CC BY-SA 4.0 |
| Peate et al. (1992); Marsh et al. (2001); Rossetti et al. (2021) | Correlações entre magmatipos | Citação |

## Como citar

JESUS, A. H. de. Reconstrução Regional — Taió, versão 1.0. 2026. Taió Plumbing System, UFSC. Disponível em: https://thubaraleii.github.io/geoword/.

## Autoria

Afonso Henrique de Jesus — Mestrado em Geologia, UFSC.
