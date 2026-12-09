"""Clientes das fontes de dados públicas (rede). Ver FONTES.md para condições de uso."""

from __future__ import annotations

import unicodedata
from typing import Any
from urllib.parse import quote

from .http import ErroFonte, get_json, post_json

GEOAPI = "https://json.geoapi.pt"
IPMA = "https://api.ipma.pt/open-data"
INE = "https://www.ine.pt/ine/json_indicador/pindica.jsp"
BCE = "https://data-api.ecb.europa.eu/service/data"
VIES = "https://ec.europa.eu/taxation_customs/vies/rest-api/check-vat-number"
DADOS_GOV = "https://dados.gov.pt/api/1"


def _sem_acentos(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"
    ).strip()


def _encurtar(obj: Any, max_itens: int = 25, profundidade: int = 0) -> Any:
    """Corta listas muito longas para não encher o contexto do modelo."""
    if profundidade > 6:
        return obj
    if isinstance(obj, list):
        cortada = [_encurtar(x, max_itens, profundidade + 1) for x in obj[:max_itens]]
        if len(obj) > max_itens:
            cortada.append(f"... (+{len(obj) - max_itens} itens omitidos)")
        return cortada
    if isinstance(obj, dict):
        return {k: _encurtar(v, max_itens, profundidade + 1) for k, v in obj.items()}
    return obj


# ---------------------------------------------------------------- GeoAPI.pt
_CAMPOS_PESADOS = {"geojson", "geojsons", "poligono", "censos2011"}


def _sem_geometria(obj: Any) -> Any:
    """Remove polígonos (GeoJSON) e campos pesados que enchem o contexto do modelo."""
    if isinstance(obj, dict):
        return {k: _sem_geometria(v) for k, v in obj.items() if k not in _CAMPOS_PESADOS}
    if isinstance(obj, list):
        return [_sem_geometria(x) for x in obj]
    return obj


async def _geo(caminho: str) -> Any:
    return _encurtar(_sem_geometria(await get_json(f"{GEOAPI}/{caminho}")))


async def geo_codigo_postal(cp: str) -> Any:
    return await _geo(f"cp/{cp}")


async def geo_coordenadas(lat: float, lon: float) -> Any:
    return await _geo(f"gps/{lat},{lon}")


async def geo_municipio(nome: str) -> Any:
    return await _geo(f"municipio/{quote(nome.lower())}")


async def geo_freguesia(freguesia: str, municipio: str | None = None) -> Any:
    if municipio:
        return await _geo(f"municipio/{quote(municipio.lower())}/freguesia/{quote(freguesia.lower())}")
    return await _geo(f"freguesia/{quote(freguesia.lower())}")


# --------------------------------------------------------------------- IPMA
async def _locais_ipma() -> list[dict]:
    dados = await get_json(f"{IPMA}/distrits-islands.json")
    return dados.get("data", [])


async def ipma_locais() -> list[dict]:
    return [{"local": l.get("local"), "globalIdLocal": l.get("globalIdLocal")} for l in await _locais_ipma()]


async def ipma_previsao(local: str) -> dict:
    alvo = _sem_acentos(local)
    locais = await _locais_ipma()
    escolhido = next((l for l in locais if _sem_acentos(l.get("local", "")) == alvo), None)
    if escolhido is None:
        escolhido = next((l for l in locais if alvo in _sem_acentos(l.get("local", ""))), None)
    if escolhido is None:
        nomes = ", ".join(sorted(l.get("local", "") for l in locais))
        raise ErroFonte(f"Local '{local}' não existe no IPMA. Locais disponíveis: {nomes}")

    gid = escolhido["globalIdLocal"]
    previsao = await get_json(f"{IPMA}/forecast/meteorology/cities/daily/{gid}.json")
    try:
        tipos = await get_json(f"{IPMA}/weather-type-classe.json")
        desc = {t["idWeatherType"]: t.get("descWeatherTypePT") for t in tipos.get("data", [])}
    except ErroFonte:
        desc = {}
    dias = [
        {
            "data": d.get("forecastDate"),
            "temp_min": d.get("tMin"),
            "temp_max": d.get("tMax"),
            "prob_precipitacao": d.get("precipitaProb"),
            "tempo": desc.get(d.get("idWeatherType"), d.get("idWeatherType")),
            "vento_direcao": d.get("predWindDir"),
            "vento_classe": d.get("classWindSpeed"),
        }
        for d in previsao.get("data", [])
    ]
    return {"local": escolhido["local"], "atualizado": previsao.get("dataUpdate"), "dias": dias,
            "fonte": "IPMA — Instituto Português do Mar e da Atmosfera"}


async def ipma_avisos(area: str | None = None) -> list[dict]:
    avisos = await get_json(f"{IPMA}/forecast/warnings/warnings_www.json")
    ativos = [a for a in avisos if a.get("awarenessLevelID") != "green"]
    if area:
        ativos = [a for a in ativos if a.get("idAreaAviso", "").upper() == area.upper()]
    return [
        {
            "area": a.get("idAreaAviso"),
            "tipo": a.get("awarenessTypeName"),
            "nivel": a.get("awarenessLevelID"),
            "inicio": a.get("startTime"),
            "fim": a.get("endTime"),
            "texto": a.get("text"),
        }
        for a in ativos
    ]


# ---------------------------------------------------------------------- INE
async def ine_indicador(codigo: str, dimensoes: dict[str, str] | None = None) -> Any:
    params = {"op": "2", "varcd": codigo, "lang": "PT"}
    params.update(dimensoes or {})
    dados = await get_json(INE, params=params)
    return _encurtar(dados, max_itens=40)


async def ine_metadados(codigo: str) -> Any:
    return _encurtar(await get_json(INE, params={"op": "1", "varcd": codigo, "lang": "PT"}))


# ------------------------------------------------------- BCE (Euribor)
PRAZOS_EURIBOR = {"1m": "EURIBOR1MD_", "3m": "EURIBOR3MD_", "6m": "EURIBOR6MD_", "12m": "EURIBOR1YD_"}


async def euribor(prazo: str = "12m", ultimos_meses: int = 12) -> dict:
    chave = PRAZOS_EURIBOR.get(prazo.lower().replace(" ", ""))
    if chave is None:
        raise ErroFonte(f"Prazo inválido. Use um de: {', '.join(PRAZOS_EURIBOR)}")
    url = f"{BCE}/FM/M.U2.EUR.RT.MM.{chave}.HSTA"
    dados = await get_json(url, params={"lastNObservations": ultimos_meses, "format": "jsondata"})
    periodos = [v["id"] for v in dados["structure"]["dimensions"]["observation"][0]["values"]]
    serie = next(iter(dados["dataSets"][0]["series"].values()))
    obs = serie["observations"]
    valores = [{"mes": periodos[int(i)], "taxa_pct": round(v[0], 3)} for i, v in sorted(obs.items(), key=lambda x: int(x[0]))]
    return {"prazo": prazo, "tipo": "Média mensal", "valores": valores,
            "fonte": "Banco Central Europeu (European Money Markets Institute)"}


# --------------------------------------------------------------------- VIES
async def vies(pais: str, numero: str) -> dict:
    dados = await post_json(VIES, {"countryCode": pais.upper(), "vatNumber": numero})
    return {
        "pais": pais.upper(),
        "numero": numero,
        "valido": dados.get("valid"),
        "nome": dados.get("name"),
        "morada": dados.get("address"),
        "data_consulta": dados.get("requestDate"),
        "erro": dados.get("userError") if dados.get("userError") not in (None, "VALID", "INVALID") else None,
        "fonte": "VIES — Comissão Europeia",
    }


# ------------------------------------------------------------ dados.gov.pt
async def dados_gov_pesquisar(termo: str, limite: int = 10) -> list[dict]:
    dados = await get_json(f"{DADOS_GOV}/datasets/", params={"q": termo, "page_size": min(limite, 50)})
    return [
        {
            "titulo": d.get("title"),
            "organizacao": (d.get("organization") or {}).get("name"),
            "licenca": d.get("license"),
            "atualizado": d.get("last_update") or d.get("last_modified"),
            "recursos": len(d.get("resources") or []),
            "url": d.get("page"),
            "descricao": (d.get("description") or "")[:300],
        }
        for d in dados.get("data", [])
    ]
