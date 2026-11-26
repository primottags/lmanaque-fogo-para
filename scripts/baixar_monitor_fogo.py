"""Baixa a área queimada mensal por município do Pará na API pública do Monitor do Fogo (MapBiomas).
Uso: python baixar_monitor_fogo.py  -> gera ../dados/monitor_fogo_municipios_PA_mensal.csv
Endpoint: /api/statistics/ranking/{type}/{code}/{grouping}/raw  (docs: https://plataforma.monitorfogo.mapbiomas.org/api/docs/)
Obs.: usamos type=country, code=0, grouping=city e filtramos uf == 'PA' (a consulta state/15/city dá o mesmo resultado).
"""
import csv, json, time, urllib.request
BASE = "https://plataforma.monitorfogo.mapbiomas.org/api/statistics/ranking/country/0/city/raw"
ANOS = range(2019, 2026)
linhas = []
for ano in ANOS:
    for mes in range(1, 13):
        url = f"{BASE}?year={ano}&monthStart={mes}&monthEnd={mes}"
        dados = json.load(urllib.request.urlopen(url, timeout=120))
        for r in dados:
            if r.get("uf") == "PA":
                linhas.append([ano, mes, r["code"], r["name"], r["value"]])
        time.sleep(1)
with open("../dados/monitor_fogo_municipios_PA_mensal.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["ano", "mes", "cod_ibge", "municipio", "area_queimada_ha"])
    w.writerows(sorted(linhas, key=lambda x: (x[0], x[1], x[2])))
