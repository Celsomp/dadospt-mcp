"""Indicadores económicos: câmbios e inflação (BCE) e indicadores do Eurostat para Portugal."""

from __future__ import annotations

from typing import Any

from .http import ErroFonte, get_json

BCE = "https://data-api.ecb.europa.eu/service/data"
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"


# ---------------------------------------------------------------- SDMX (BCE)
def sdmx_series(dados: dict[str, Any]) -> list[dict]:
    """Converte SDMX-JSON do BCE numa lista de séries {dimensões, valores}."""
    estrutura = dados["structure"]["dimensions"]
    dims_serie = estrutura["series"]
    periodos = [v["id"] for v in estrutura["observation"][0]["values"]]
    series = []
    for chave, serie in dados["dataSets"][0].get("series", {}).items():
        posicoes = [int(p) for p in chave.split(":")]
        dims = {d["id"]: d["values"][p]["id"] for d, p in zip(dims_serie, posicoes)}
        nomes = {d["id"]: d["values"][p].get("name") for d, p in zip(dims_serie, posicoes)}
        obs = sorted(serie.get("observations", {}).items(), key=lambda x: int(x[0]))
        series.append({"dimensoes": dims, "nomes": nomes,
                       "valores": [{"periodo": periodos[int(i)], "valor": v[0]} for i, v in obs]})
    return series


async def cambios(moedas: list[str], dias: int = 1) -> dict:
    codigos = [m.strip().upper() for m in moedas if m.strip()]
    if not codigos or any(len(c) != 3 or not c.isalpha() for c in codigos):
        raise ErroFonte("Indique códigos de moeda ISO de 3 letras, ex.: USD, GBP, BRL.")
    dados = await get_json(f"{BCE}/EXR/D.{'+'.join(codigos)}.EUR.SP00.A",
                           params={"lastNObservations": max(1, min(dias, 60)), "format": "jsondata"})
    return {
        "base": "1 EUR",
        "taxas": [{"moeda": s["dimensoes"]["CURRENCY"], "nome": s["nomes"]["CURRENCY"], "valores": s["valores"]}
                  for s in sdmx_series(dados)],
        "fonte": "Banco Central Europeu — taxas de câmbio de referência (atualizadas por volta das 16h CET em dias úteis)",
    }


async def inflacao(ultimos_meses: int = 12) -> dict:
    dados = await get_json(f"{BCE}/ICP/M.PT.N.000000.4.ANR",
                           params={"lastNObservations": max(1, min(ultimos_meses, 120)), "format": "jsondata"})
    serie = sdmx_series(dados)[0]
    return {"indicador": "Inflação homóloga (IHPC, taxa de variação anual, %)", "pais": "Portugal",
            "valores": serie["valores"], "fonte": "Eurostat via Banco Central Europeu"}


# ------------------------------------------------------------------ Eurostat
INDICADORES_EUROSTAT: dict[str, tuple[str, dict[str, str], str]] = {
    "desemprego": ("une_rt_m", {"sex": "T", "age": "TOTAL", "unit": "PC_ACT", "s_adj": "SA"},
                   "Taxa de desemprego, mensal, ajustada sazonalmente (%)"),
    "desemprego_jovens": ("une_rt_m", {"sex": "T", "age": "Y_LT25", "unit": "PC_ACT", "s_adj": "SA"},
                          "Taxa de desemprego dos menores de 25 anos, mensal (%)"),
    "pib_crescimento": ("namq_10_gdp", {"unit": "CLV_PCH_SM", "na_item": "B1GQ", "s_adj": "SCA"},
                        "Crescimento real do PIB face ao mesmo trimestre do ano anterior (%)"),
    "precos_habitacao": ("prc_hpi_q", {"purchase": "TOTAL", "unit": "RCH_A"},
                         "Índice de preços da habitação, variação anual (%)"),
    "divida_publica": ("gov_10q_ggdebt", {"unit": "PC_GDP", "sector": "S13", "na_item": "GD"},
                       "Dívida pública trimestral (% do PIB)"),
    "salario_minimo": ("earn_mw_cur", {"currency": "EUR"},
                       "Salário mínimo mensal em euros, convertido pelo Eurostat para 12 pagamentos "
                       "(em Portugal são 14, por isso o valor legal mensal é mais baixo)"),
    "dormidas_turisticas": ("tour_occ_nim", {"unit": "NR", "nace_r2": "I551-I553", "c_resid": "TOTAL"},
                            "Dormidas em alojamentos turísticos, mensal (n.º)"),
    "populacao": ("demo_pjan", {"sex": "T", "age": "TOTAL", "unit": "NR"},
                  "População residente a 1 de janeiro (n.º)"),
}


def jsonstat_serie(dados: dict[str, Any]) -> list[dict]:
    """Converte um JSON-stat do Eurostat com uma só série numa lista período/valor."""
    indice = dados["dimension"]["time"]["category"]["index"]
    periodos = sorted(indice, key=indice.get) if isinstance(indice, dict) else list(indice)
    valores = dados.get("value") or {}
    if isinstance(valores, list):
        valores = {str(i): v for i, v in enumerate(valores)}
    return [{"periodo": p, "valor": valores.get(str(i))} for i, p in enumerate(periodos)]


async def eurostat(dataset: str, filtros: dict[str, str], ultimos: int = 8, pais: str = "PT") -> dict:
    params = {"geo": pais, **filtros, "lastTimePeriod": max(1, min(ultimos, 60)), "lang": "EN"}
    dados = await get_json(f"{EUROSTAT}/{dataset}", params=params)
    if any(s > 1 for s in dados.get("size", [])[:-1]):
        raise ErroFonte("Os filtros devolvem várias séries. Fixe todas as dimensões exceto o tempo.")
    return {"dataset": dataset, "nome": dados.get("label"), "atualizado": dados.get("updated"),
            "valores": jsonstat_serie(dados), "fonte": "Eurostat"}


async def indicador(nome: str, ultimos: int = 8, pais: str = "PT") -> dict:
    if nome not in INDICADORES_EUROSTAT:
        raise ErroFonte("Indicador desconhecido. Disponíveis: " + ", ".join(INDICADORES_EUROSTAT))
    dataset, filtros, descricao = INDICADORES_EUROSTAT[nome]
    r = await eurostat(dataset, filtros, ultimos, pais)
    return {"indicador": nome, "descricao": descricao, "pais": pais, **r}
