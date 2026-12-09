"""Testa IPMA (extra), BCE e Eurostat com respostas reais (dez. 2026), sem rede."""

import pytest

from dadospt_mcp import economia, fontes, ipma_extra
from dadospt_mcp.http import ErroFonte

LOCAIS = {"data": [{"local": "Lisboa", "globalIdLocal": 1110600}, {"local": "Évora", "globalIdLocal": 1070500}]}


async def test_uv(monkeypatch):
    async def falso(url, params=None):
        if url.endswith("distrits-islands.json"):
            return LOCAIS
        return [{"data": "2026-12-10", "globalIdLocal": 1110600, "iUv": "1.9"},
                {"data": "2026-12-09", "globalIdLocal": 1110600, "iUv": "7.5"},
                {"data": "2026-12-09", "globalIdLocal": 999, "iUv": "3.0"}]

    monkeypatch.setattr(fontes, "get_json", falso)
    monkeypatch.setattr(ipma_extra, "get_json", falso)
    r = await ipma_extra.indice_uv("lisboa")
    assert [d["data"] for d in r["dias"]] == ["2026-12-09", "2026-12-10"]
    assert r["dias"][0]["risco"] == "Alto" and r["dias"][1]["risco"] == "Baixo"


async def test_sismos(monkeypatch):
    async def falso(url, params=None):
        assert url.endswith("/3.json")
        return {"data": [
            {"time": "2026-11-09T21:59:14", "magnitud": "2.4", "magType": "L", "obsRegion": "N Fossa de Hirondelle", "depth": 5},
            {"time": "2026-12-05T02:09:43", "magnitud": "-99.0"},
            {"time": "2026-12-01T10:00:00", "magnitud": "1.1"}]}

    monkeypatch.setattr(ipma_extra, "get_json", falso)
    r = await ipma_extra.sismos("Açores", magnitude_minima=2)
    assert r["ultimos_30_dias"] == 1 and r["sismos"][0]["magnitude"] == 2.4


async def test_estado_mar(monkeypatch):
    async def falso(url, params=None):
        if url.endswith("sea-locations.json"):
            return [{"local": "Figueira da Foz, Costa", "globalIdLocal": 1060526},
                    {"local": "Lisboa, costa", "globalIdLocal": 1110626}]
        return {"forecastDate": "2026-12-09", "data": [
            {"globalIdLocal": 1110626, "waveHighMin": "0.9", "waveHighMax": "1.5", "totalSeaMin": 1.5,
             "totalSeaMax": 2.0, "wavePeriodMin": "5.5", "wavePeriodMax": "5.9", "predWaveDir": "NW",
             "sstMin": "16.0", "sstMax": "16.4"}]}

    monkeypatch.setattr(ipma_extra, "get_json", falso)
    r = await ipma_extra.estado_mar("Lisboa")
    assert r["ondulacao_m"] == "0.9–1.5" and r["direcao_ondulacao"] == "NW"
    with pytest.raises(ErroFonte):
        await ipma_extra.estado_mar("Lisboa", dia=5)


async def test_risco_incendio(monkeypatch):
    async def geo(nome):
        return {"nome": "Almada", "codigoine": "1503"}

    async def falso(url, params=None):
        return {"dataPrev": "2026-12-09", "local": {"1503": {"data": {"rcm": 3}, "dico": "1503"}}}

    monkeypatch.setattr(ipma_extra, "geo_municipio", geo)
    monkeypatch.setattr(ipma_extra, "get_json", falso)
    r = await ipma_extra.risco_incendio("almada")
    assert r["risco"] == "Elevado" and r["concelho"] == "Almada"


async def test_observacoes(monkeypatch):
    async def falso(url, params=None):
        if url.endswith("stations.json"):
            return [{"properties": {"idEstacao": 1210881, "localEstacao": "Olhão, EPPO"}}]
        return {"2026-12-08T16:00": {"1210881": {"temperatura": 18.5, "humidade": 60.0, "intensidadeVentoKM": 8.6,
                                                 "precAcumulada": 0.0, "pressao": 1030.6, "radiacao": -99.0}},
                "2026-12-08T17:00": {"1210881": {"temperatura": -99.0, "humidade": 62.0}}}

    monkeypatch.setattr(ipma_extra, "get_json", falso)
    r = await ipma_extra.observacoes("olhao")
    assert r["leituras"][0]["hora_utc"] == "2026-12-08T17:00" and r["leituras"][0]["temperatura_c"] is None
    assert r["leituras"][1]["temperatura_c"] == 18.5


EXR = {
    "dataSets": [{"series": {"0:0:0:0:0": {"observations": {"0": [0.8339, 0, 0]}},
                             "0:1:0:0:0": {"observations": {"0": [1.088, 0, 0]}}}}],
    "structure": {"dimensions": {
        "series": [{"id": "FREQ", "values": [{"id": "D", "name": "Daily"}]},
                   {"id": "CURRENCY", "values": [{"id": "GBP", "name": "UK pound sterling"}, {"id": "USD", "name": "US dollar"}]},
                   {"id": "CURRENCY_DENOM", "values": [{"id": "EUR"}]},
                   {"id": "EXR_TYPE", "values": [{"id": "SP00"}]},
                   {"id": "EXR_SUFFIX", "values": [{"id": "A"}]}],
        "observation": [{"id": "TIME_PERIOD", "values": [{"id": "2026-12-09"}]}]}},
}


async def test_cambios(monkeypatch):
    async def falso(url, params=None):
        assert "/EXR/D.USD+GBP.EUR.SP00.A" in url
        return EXR

    monkeypatch.setattr(economia, "get_json", falso)
    r = await economia.cambios(["usd", " gbp"])
    taxas = {t["moeda"]: t["valores"][0]["valor"] for t in r["taxas"]}
    assert taxas == {"GBP": 0.8339, "USD": 1.088}
    with pytest.raises(ErroFonte):
        await economia.cambios(["dolar"])


async def test_eurostat(monkeypatch):
    async def falso(url, params=None):
        assert url.endswith("/une_rt_m") and params["geo"] == "PT" and params["age"] == "Y_LT25"
        return {"label": "Unemployment by sex and age - monthly data", "updated": "2026-12-02",
                "value": {"0": 19.2, "1": 19.3}, "size": [1, 1, 1, 1, 1, 1, 2],
                "dimension": {"time": {"category": {"index": {"2026-10": 1, "2026-09": 0}}}}}

    monkeypatch.setattr(economia, "get_json", falso)
    r = await economia.indicador("desemprego_jovens", 2)
    assert r["valores"] == [{"periodo": "2026-09", "valor": 19.2}, {"periodo": "2026-10", "valor": 19.3}]


async def test_eurostat_varias_series(monkeypatch):
    async def falso(url, params=None):
        return {"size": [1, 3, 2], "value": {}, "dimension": {"time": {"category": {"index": {}}}}}

    monkeypatch.setattr(economia, "get_json", falso)
    with pytest.raises(ErroFonte):
        await economia.eurostat("une_rt_m", {})


def test_geo_sem_geometria():
    r = fontes._sem_geometria({"nome": "Almada", "geojson": {"x": 1}, "freguesias": [{"geojson": 1, "nome": "A"}]})
    assert r == {"nome": "Almada", "freguesias": [{"nome": "A"}]}
