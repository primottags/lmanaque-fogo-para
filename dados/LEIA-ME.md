# Almanaque do Fogo do Pará: dados (versão de 26/11/2026)

## O que tem nesta pasta

| Arquivo | O que é |
|-|-|
| `monitor_fogo_municipios_PA_mensal.csv` | Área queimada (ha) por mês e por município, para os 144 municípios do Pará, de jan/2019 a dez/2025 (12.096 linhas). |
| `municipios_regiao_integracao_PA.csv` | Código IBGE, município e região de integração (12 regiões). |
| `calendario_fogo_regioes_PA_2019_2025.csv` | Calendário por região: média mensal 2019–2025 (ha), % do ano em cada mês e faixa de risco. |
| `resumo_regioes.json` | Resumo por região: média anual, mês de pico, em quantos anos o pico caiu nesse mês, meses de risco, pior ano, 3 municípios que mais queimam. |
| `monitor_fogo_para_mensal_cobertura_2019_2026.csv` | Total do Pará por mês e por classe de cobertura (pasto, floresta etc.), da planilha oficial do Monitor. **Atenção:** a planilha só vai até ago/2024. |

Os scripts que geram tudo estão em `../scripts/` e entram no repositório público do trabalho (item 4.1.3b do edital).

## Fontes

1. **MapBiomas Monitor do Fogo**, API pública: `https://plataforma.monitorfogo.mapbiomas.org/api/docs/`. Consulta `statistics/ranking/.../city/raw`, um mês por vez. Mapeamento mensal de cicatrizes de fogo com imagens Sentinel-2 (10 m), de 2019 em diante. Acesso em 26/11/2026.
2. **Planilha de estatísticas do Monitor do Fogo**, que a própria plataforma divulga no link "Statistics" (Google Sheets `monitor-do-fogo-estatísticas`). Traz estado × mês × classe de cobertura.
3. **Regiões de Integração**: Decreto Estadual 1.066/2008, Anexo Único na redação do Decreto 2.146/2022 (Mojuí dos Campos no Baixo Amazonas; Oeiras do Pará no Marajó, Decreto 2.129/2022). As contagens por região conferem com a Agência Pará/FAPESPA.

## Conferência

- Os 84 meses vieram completos, com os 144 municípios em todos.
- A soma dos municípios bate com o total estadual da planilha oficial em 2019 (jan 45 mil ha, ago 724 mil, set 701 mil ha). Em alguns meses de janeiro a API traz valores um pouco menores que a planilha (2020: 23 mil × 31 mil ha). Isso deve ser revisão do dado na base. **Usamos a API, que é a versão mais nova.**

## O que os dados mostram (primeira leitura)

**O Pará tem dois calendários de fogo:**

- **Sul e sudoeste (Araguaia, Tapajós, Carajás e Xingu):** o fogo se concentra em **agosto e setembro**. No Araguaia, setembro sozinho responde por 52% do ano, e foi o mês de pico em 6 dos 7 anos.
- **Norte e nordeste (Baixo Amazonas, Marajó, Rio Capim, Lago de Tucuruí, Tocantins, Rio Caeté e Guamá):** o fogo vem depois, de **outubro a dezembro**, e em várias regiões ainda chega a janeiro. No Rio Caeté, novembro e dezembro somam 67% do ano.

| Região | Média anual queimada (ha) | Mês de pico | Meses de risco (≥4% do ano) |
|-|-|-|-|
| Araguaia | 1.028.697 | setembro (6 de 7 anos) | ago–out |
| Xingu | 536.187 | setembro (3/7) | ago–jan |
| Tapajós | 412.749 | agosto (5/7) | ago–nov |
| Baixo Amazonas | 389.074 | outubro (6/7) | set–fev |
| Marajó | 241.103 | outubro (5/7) | ago–dez |
| Rio Capim | 146.574 | novembro (2/7) | set–jan |
| Tocantins | 112.347 | novembro (2/7) | jul–jan |
| Carajás | 94.904 | setembro (4/7) | jun–nov |
| Lago de Tucuruí | 65.747 | novembro (4/7) | ago–jan |
| Rio Caeté | 42.588 | novembro (3/7) | set–jan |
| Guamá | 16.997 | dezembro (4/7) | set–jan |
| Guajará | 314 | novembro (2/7) | pouco fogo; pouco útil para calendário |

- **O que queima no Pará** (total do estado, 2019–2023): pastagem 60,5%, formação florestal 17,2%, formação campestre 8,7%, campo alagado 8,5%.
- **2024 foi o ano extremo** em 9 das 12 regiões (no Araguaia, 3 milhões de ha). Já 2025 foi o ano mais baixo da série em quase todas.

## Suposições e limitações (para a Priscila validar)

1. **[SUPOSIÇÃO] Faixas de risco**: muito alto se o mês tem ≥20% do fogo do ano, alto de 10% a 20%, atenção de 4% a 10% e baixo abaixo de 4%. É um critério simples, de almanaque, que dá para trocar.
2. **Série curta**: são só 7 anos (2019–2025), e o 2024 extremo pesa na média. Para o calendário uso a **% do ano** e o "pico em X de 7 anos", que dependem menos de um único ano.
3. **Monitor do Fogo ≠ Coleção 5.1**: o Monitor usa Sentinel-2 (10 m) e a Coleção 5.1 usa Landsat (30 m), então os totais não batem exatamente. Para o almanaque, citar o Monitor como fonte do calendário mensal.
4. **Recorrência e cobertura (26/11/2026)**: saíram do Google Earth Engine (script `scripts/gee_recorrencia_cobertura_regioes_colab.py`, limites municipais da malha do IBGE). Arquivos `gee_recorrencia_fogo_municipios_1985_2025.csv`, `gee_area_municipios.csv` e `gee_queimada_por_cobertura_regioes_1985_2025.csv`; resumos em `recorrencia_regioes.json`, `recorrencia_municipios.csv` e `cobertura_queimada_regioes.json` (scripts `recorrencia.py` e `cobertura.py`). Classes da Coleção 11 agrupadas: floresta (3, 5, 6), cerrado (4), campo natural (12, 29), campo alagado (11), pasto (15), mosaico (21), lavoura (9, 20, 35, 39, 40, 41).
5. Nada do SINFAM foi usado. Os cálculos são só somas e médias descritivas.
