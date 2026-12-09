"""Testa o tratamento das respostas das APIs com dados simulados (sem rede)."""

from dadospt_mcp import fontes


async def test_euribor_parse(monkeypatch):
    resposta = {
        "dataSets": [{"series": {"0:0:0:0:0:0:0": {"observations": {"1": [2.4561], "0": [2.5012]}}}}],
        "structure": {"dimensions": {"observation": [{"values": [{"id": "2026-10"}, {"id": "2026-11"}]}]}},
    }

    async def falso(url, params=None):
        assert "EURIBOR1YD_" in url
        return resposta

    monkeypatch.setattr(fontes, "get_json", falso)
    r = await fontes.euribor("12m", 2)
    assert r["valores"] == [{"mes": "2026-10", "taxa_pct": 2.501}, {"mes": "2026-11", "taxa_pct": 2.456}]


async def test_ipma_previsao_parse(monkeypatch):
    async def falso(url, params=None):
        if url.endswith("distrits-islands.json"):
            return {"data": [{"local": "Lisboa", "globalIdLocal": 1110600}, {"local": "Évora", "globalIdLocal": 1070500}]}
        if "weather-type" in url:
            return {"data": [{"idWeatherType": 2, "descWeatherTypePT": "Céu pouco nublado"}]}
        return {"dataUpdate": "2026-12-09T13:31:02", "data": [
            {"forecastDate": "2026-12-09", "tMin": "9.0", "tMax": "16.0", "precipitaProb": "0.0",
             "idWeatherType": 2, "predWindDir": "N", "classWindSpeed": 2}]}

    monkeypatch.setattr(fontes, "get_json", falso)
    r = await fontes.ipma_previsao("evora")
    assert r["local"] == "Évora"
    assert r["dias"][0]["tempo"] == "Céu pouco nublado"


async def test_ipma_avisos_filtra_verde(monkeypatch):
    async def falso(url, params=None):
        return [
            {"idAreaAviso": "LSB", "awarenessLevelID": "green", "awarenessTypeName": "Vento"},
            {"idAreaAviso": "LSB", "awarenessLevelID": "yellow", "awarenessTypeName": "Precipitação"},
            {"idAreaAviso": "PTO", "awarenessLevelID": "orange", "awarenessTypeName": "Agitação Marítima"},
        ]

    monkeypatch.setattr(fontes, "get_json", falso)
    assert len(await fontes.ipma_avisos()) == 2
    assert [a["tipo"] for a in await fontes.ipma_avisos("lsb")] == ["Precipitação"]


def test_encurtar():
    r = fontes._encurtar({"ruas": list(range(100))}, max_itens=5)
    assert len(r["ruas"]) == 6 and "omitidos" in r["ruas"][-1]
