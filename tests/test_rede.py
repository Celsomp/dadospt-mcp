"""Testes com pedidos reais às APIs. Correr com:  pytest -m rede"""

import pytest

from dadospt_mcp import fontes

pytestmark = pytest.mark.rede


async def test_codigo_postal():
    r = await fontes.geo_codigo_postal("1000-001")
    assert r


async def test_coordenadas():
    r = await fontes.geo_coordenadas(38.7223, -9.1393)
    assert r


async def test_ipma_previsao():
    r = await fontes.ipma_previsao("Lisboa")
    assert r["dias"]


async def test_ipma_avisos():
    assert isinstance(await fontes.ipma_avisos(), list)


async def test_ine():
    assert await fontes.ine_indicador("0008273")


async def test_euribor():
    r = await fontes.euribor("12m", 3)
    assert r["valores"]


async def test_vies():
    r = await fontes.vies("PT", "500697256")
    assert r["valido"] is not None


async def test_dados_gov():
    assert isinstance(await fontes.dados_gov_pesquisar("ambiente", 3), list)


async def test_bportugal_taeg_habitacao():
    from dadospt_mcp import bportugal
    r = await bportugal.serie(12533714, 3)
    assert r["valores"]


async def test_parlamento_deputados():
    from dadospt_mcp import parlamento
    r = await parlamento.deputados(limite=2)
    assert r["resultados"]


async def test_parlamento_votacoes():
    from dadospt_mcp import parlamento
    r = await parlamento.votacoes(limite=2)
    assert r["resultados"]


async def test_combustiveis():
    from dadospt_mcp import mobilidade
    r = await mobilidade.combustiveis_mais_baratos("gasoleo", distrito="Lisboa", limite=3)
    assert r["postos"]


async def test_incendios():
    from dadospt_mcp import mobilidade
    from dadospt_mcp.http import LimitePedidos
    try:
        assert "ocorrencias" in await mobilidade.incendios_ativos(so_incendios=False)
    except LimitePedidos:
        pytest.skip("Fogos.pt limitou pedidos anónimos (429); defina FOGOS_API_KEY")


async def test_carris_metropolitana():
    from dadospt_mcp import mobilidade
    p = await mobilidade.paragens("cacilhas", 1)
    assert p["paragens"]
    assert "partidas" in await mobilidade.proximas_partidas(p["paragens"][0]["id"], 3)


async def test_sns():
    from dadospt_mcp import sns
    assert (await sns.urgencias("Coimbra", 1))["registos"]
    assert (await sns.pesquisar("cirurgias", 2))["conjuntos"]


async def test_ipma_extra():
    from dadospt_mcp import ipma_extra
    assert (await ipma_extra.indice_uv("Lisboa"))["dias"]
    assert "sismos" in await ipma_extra.sismos("continente")
    assert (await ipma_extra.estado_mar("Lisboa"))["ondulacao_m"]
    assert (await ipma_extra.risco_incendio("Almada"))["risco"]
    assert (await ipma_extra.observacoes("Lisboa"))["leituras"]


async def test_economia():
    from dadospt_mcp import economia
    assert (await economia.cambios(["USD", "GBP"]))["taxas"]
    assert (await economia.inflacao(2))["valores"]
    for nome in economia.INDICADORES_EUROSTAT:
        assert (await economia.indicador(nome, 2))["valores"], nome
