"""Testa DGEG, Fogos.pt, Carris Metropolitana e SNS com respostas reais (dez. 2026), sem rede."""

import pytest

from dadospt_mcp import mobilidade, sns
from dadospt_mcp.http import ErroFonte

DISTRITOS = {"status": True, "resultado": [{"Descritivo": "Lisboa", "Id": 11}, {"Descritivo": "Évora", "Id": 7}]}
POSTOS = {"status": True, "resultado": [
    {"Id": 2, "Nome": "Posto B", "Municipio": "Mafra", "Preco": "1,929 €", "Marca": "BP",
     "Combustivel": "Gasóleo simples", "DataAtualizacao": "2026-12-07 12:10", "Distrito": "Lisboa",
     "Morada": "Rua da Lagoa, 27", "Localidade": "Malveira", "CodPostal": "2665-000",
     "Latitude": 38.9, "Longitude": -9.2, "Quantidade": 361},
    {"Id": 1, "Nome": "GALP Amadora", "Municipio": "Amadora", "Preco": "1,889 €", "Marca": "GALP",
     "Combustivel": "Gasóleo simples", "DataAtualizacao": "2026-12-02 09:20", "Distrito": "Lisboa",
     "Morada": "E.N.117 Km 249", "Localidade": "Amadora", "CodPostal": "2724-510",
     "Latitude": 38.74, "Longitude": -9.23, "Quantidade": 361},
]}


async def test_combustiveis(monkeypatch):
    pedidos = []

    async def falso(url, params=None):
        pedidos.append((url, params))
        return DISTRITOS if url.endswith("GetDistritos") else POSTOS

    monkeypatch.setattr(mobilidade, "get_json", falso)
    r = await mobilidade.combustiveis_mais_baratos("Gasóleo", distrito="lisboa", limite=5)
    assert pedidos[-1][1]["idsTiposComb"] == 2101 and pedidos[-1][1]["idDistrito"] == 11
    assert [p["preco_eur_litro"] for p in r["postos"]] == [1.889, 1.929]
    assert r["total_postos"] == 361


async def test_combustivel_desconhecido():
    with pytest.raises(ErroFonte):
        await mobilidade.combustiveis_mais_baratos("hidrogénio")


async def test_distrito_com_acento(monkeypatch):
    async def falso(url, params=None):
        return DISTRITOS if url.endswith("GetDistritos") else POSTOS

    monkeypatch.setattr(mobilidade, "get_json", falso)
    assert (await mobilidade.combustiveis_mais_baratos(distrito="evora"))["postos"]


async def test_incendios(monkeypatch):
    async def falso(url, params=None, headers=None):
        return {"data": [
            {"id": "1", "isFire": True, "district": "Bragança", "concelho": "Alfândega Da Fé",
             "location": "Bragança, Alfândega da Fé, Sambade", "natureza": "Prevenção a Queimadas",
             "status": "Em Curso", "date": "09-12-2026", "hour": "15:53", "man": 3, "terrain": 1, "aerial": 0,
             "lat": 41.4, "lng": -6.96},
            {"id": "2", "isFire": False, "district": "Lisboa", "concelho": "Sintra"},
        ]}

    monkeypatch.setattr(mobilidade, "get_json", falso)
    mobilidade._cache_fogos = None
    r = await mobilidade.incendios_ativos(distrito="braganca")
    assert r["total"] == 1 and r["ocorrencias"][0]["operacionais"] == 3
    assert (await mobilidade.incendios_ativos(so_incendios=False))["total"] == 2


async def test_carris_partidas(monkeypatch):
    async def falso(url, params=None):
        return [
            {"line_id": "[YA15B]3011", "headsign": "Cacilhas (Terminal)", "estimated_arrival": "16:16:45",
             "estimated_arrival_unix": 1000 + 600, "scheduled_arrival": "15:53:00", "scheduled_arrival_unix": 1000},
            {"line_id": "[YA15B]3001", "headsign": "Almada", "estimated_arrival": None,
             "estimated_arrival_unix": None, "scheduled_arrival": "16:05:00", "scheduled_arrival_unix": 1000 + 300},
            {"line_id": "[YA15B]3005", "headsign": "Passado", "scheduled_arrival_unix": 1},
        ]

    monkeypatch.setattr(mobilidade, "get_json", falso)
    r = await mobilidade.proximas_partidas("020033", agora=1000)
    assert [p["linha"] for p in r["partidas"]] == ["3001", "3011"]
    assert r["partidas"][0]["minutos"] == 5 and not r["partidas"][0]["tempo_real"]


async def test_carris_paragens_e_alertas(monkeypatch):
    async def falso(url, params=None):
        if url.endswith("/stops"):
            return [{"id": "020033", "long_name": "CACILHAS AV 25 ABRIL 45C", "line_ids": ["3001"], "lat": 1, "lon": 2},
                    {"id": "999", "long_name": "OUTRA", "line_ids": []}]
        return [{"header_text": {"translation": [{"language": "pt", "text": "1528 | Alteração de Horário"}]},
                 "description_text": {"translation": [{"language": "pt", "text": "A partir de 2 de dezembro…"}]},
                 "effect": "ADDITIONAL_SERVICE",
                 "informed_entity": [{"agency_id": "LA77N", "route_id": "[LA77N]1528_0"}]}]

    monkeypatch.setattr(mobilidade, "get_json", falso)
    mobilidade._cache_paragens = None
    assert (await mobilidade.paragens("cacilhas"))["paragens"][0]["id"] == "020033"
    assert (await mobilidade.alertas_transportes("1528"))["total"] == 1
    assert (await mobilidade.alertas_transportes("9999"))["total"] == 0


async def test_sns_urgencias(monkeypatch):
    async def falso(url, params=None):
        assert params["where"] == 'search(instituicao, "Coimbra")' and params["order_by"] == "tempo desc"
        return {"total_count": 164, "results": [
            {"tempo": "2026-08", "periodoformat2": "2026/08/01", "instituicao": "ULS de Coimbra, EPE",
             "localizacao_geografica": {"lon": -8.4, "lat": 40.2}, "total_urgencias": 158345}]}

    monkeypatch.setattr(sns, "get_json", falso)
    r = await sns.urgencias("Coimbra", 1)
    assert r["registos"][0]["total_urgencias"] == 158345 and "localizacao_geografica" not in r["registos"][0]


async def test_incendios_limite(monkeypatch):
    from dadospt_mcp.http import LimitePedidos

    async def falso(url, params=None, headers=None):
        raise LimitePedidos("429")

    monkeypatch.setattr(mobilidade, "get_json", falso)
    mobilidade._cache_fogos = None
    with pytest.raises(LimitePedidos, match="FOGOS_API_KEY"):
        await mobilidade.incendios_ativos()


async def test_incendios_chave(monkeypatch):
    vistos = {}

    async def falso(url, params=None, headers=None):
        vistos["headers"] = headers
        return {"data": []}

    monkeypatch.setattr(mobilidade, "get_json", falso)
    monkeypatch.setenv("FOGOS_API_KEY", "abc")
    mobilidade._cache_fogos = None
    await mobilidade.incendios_ativos()
    assert vistos["headers"] == {"X-API-Key": "abc"}
