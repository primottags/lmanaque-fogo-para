# Almanaque do Fogo do Pará

Código e dados abertos do trabalho **Almanaque do Fogo do Pará** (Prêmio MapBiomas, 9ª edição, categoria Emergência Climática).

Autora: Priscila Motta Gadelha Silva, Engenheira Cartógrafa e Agrimensora.

## O que tem aqui
- `dados/`: área queimada mensal dos 144 municípios do Pará (2019–2025), municípios por Região de Integração e calendário de fogo por região. Fontes e limitações em [`dados/LEIA-ME.md`](dados/LEIA-ME.md).
- `scripts/`: coleta pela API pública do MapBiomas Monitor do Fogo, montagem das regiões e do calendário, e o script do Google Earth Engine (recorrência do fogo 1985–2025 e área queimada por classe de cobertura, MapBiomas Fogo Col. 5.1 e Cobertura Col. 11). Há uma versão para o Code Editor (`.js`) e outra para Colab (`_colab.py`).
- `textos/`: rascunho dos calendários por região.

## Fontes
MapBiomas Monitor do Fogo, MapBiomas Fogo Coleção 5.1 e MapBiomas Cobertura e Uso da Terra Coleção 11 (dados abertos, CC-BY). Regiões de Integração: Decreto Estadual 1.066/2008, na redação do Decreto 2.146/2022.
