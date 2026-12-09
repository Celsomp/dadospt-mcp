"""IPMA: índice UV, sismos, estado do mar, risco de incêndio e observações das estações."""

from __future__ import annotations

from typing import Any

from .fontes import IPMA, _locais_ipma, _sem_acentos, geo_municipio
from .http import ErroFonte, get_json

NIVEIS_RCM = {1: "Reduzido", 2: "Moderado", 3: "Elevado", 4: "Muito elevado", 5: "Máximo"}
AREAS_SISMOS = {"continente": 7, "madeira": 7, "acores": 3, "açores": 3}


def _escolher(lista: list[dict], nome: str, campo: str = "local") -> dict:
    alvo = _sem_acentos(nome)
    for item in lista:
        if _sem_acentos(item.get(campo, "")) == alvo:
            return item
    for item in lista:
        if alvo in _sem_acentos(item.get(campo, "")):
            return item
    raise ErroFonte(f"'{nome}' não encontrado. Opções: " + ", ".join(sorted(i.get(campo, "") for i in lista)))


def _uv_risco(valor: float) -> str:
    return ("Baixo" if valor < 3 else "Moderado" if valor < 6 else "Alto" if valor < 8
            else "Muito alto" if valor < 11 else "Extremo")


async def indice_uv(local: str) -> dict:
    escolhido = _escolher(await _locais_ipma(), local)
    dados = await get_json(f"{IPMA}/forecast/meteorology/uv/uv.json")
    dias = []
    for d in dados:
        if d.get("globalIdLocal") == escolhido["globalIdLocal"]:
            valor = float(d["iUv"])
            dias.append({"data": d["data"], "indice_uv": valor, "risco": _uv_risco(valor)})
    return {"local": escolhido["local"], "dias": sorted(dias, key=lambda x: x["data"]), "fonte": "IPMA"}


async def sismos(regiao: str = "continente", magnitude_minima: float = 0.0, limite: int = 20) -> dict:
    area = AREAS_SISMOS.get(_sem_acentos(regiao))
    if area is None:
        raise ErroFonte("Região inválida. Use: continente, madeira ou açores.")
    dados = await get_json(f"{IPMA}/observation/seismic/{area}.json")
    eventos = []
    for s in dados.get("data", []):
        try:
            mag = float(s.get("magnitud"))
        except (TypeError, ValueError):
            continue
        if mag < 0 or mag < magnitude_minima:  # -99 = magnitude não determinada
            continue
        eventos.append({"data_hora": s.get("time"), "magnitude": mag, "tipo_magnitude": s.get("magType"),
                        "regiao": s.get("obsRegion"), "local": s.get("local"), "profundidade_km": s.get("depth"),
                        "sentido": s.get("sensed"), "intensidade": s.get("degree"),
                        "lat": s.get("lat"), "lon": s.get("lon")})
    eventos.sort(key=lambda e: e["data_hora"] or "", reverse=True)
    return {"regiao": regiao, "ultimos_30_dias": len(eventos), "sismos": eventos[: max(1, min(limite, 100))],
            "fonte": "IPMA — Instituto Português do Mar e da Atmosfera"}


async def estado_mar(local: str, dia: int = 0) -> dict:
    if dia not in (0, 1, 2):
        raise ErroFonte("dia tem de ser 0 (hoje), 1 (amanhã) ou 2 (depois de amanhã).")
    locais = await get_json(f"{IPMA}/sea-locations.json")
    escolhido = _escolher(locais, local)
    dados = await get_json(f"{IPMA}/forecast/oceanography/daily/hp-daily-sea-forecast-day{dia}.json")
    p = next((x for x in dados.get("data", []) if x.get("globalIdLocal") == escolhido["globalIdLocal"]), None)
    if p is None:
        raise ErroFonte("Sem previsão do mar para este local.")
    return {
        "local": escolhido["local"], "data": dados.get("forecastDate"),
        "ondulacao_m": f'{p.get("waveHighMin")}–{p.get("waveHighMax")}',
        "mar_total_m": f'{p.get("totalSeaMin")}–{p.get("totalSeaMax")}',
        "periodo_onda_s": f'{p.get("wavePeriodMin")}–{p.get("wavePeriodMax")}',
        "direcao_ondulacao": p.get("predWaveDir"),
        "temperatura_agua_c": f'{p.get("sstMin")}–{p.get("sstMax")}',
        "fonte": "IPMA",
    }


async def risco_incendio(concelho: str, dia: int = 0) -> dict:
    if dia not in (0, 1):
        raise ErroFonte("dia tem de ser 0 (hoje) ou 1 (amanhã).")
    municipio = await geo_municipio(concelho)
    dico = str(municipio.get("codigoine") or municipio.get("dtmn") or "")
    if not dico:
        raise ErroFonte(f"Não encontrei o código do concelho '{concelho}'.")
    dados = await get_json(f"{IPMA}/forecast/meteorology/rcm/rcm-d{dia}.json")
    item = dados.get("local", {}).get(dico)
    if item is None:
        raise ErroFonte("Sem previsão de risco de incêndio para este concelho (as ilhas não estão incluídas).")
    nivel = item["data"]["rcm"]
    return {"concelho": municipio.get("nome", concelho), "data": dados.get("dataPrev"), "nivel": nivel,
            "risco": NIVEIS_RCM.get(nivel, str(nivel)), "fonte": "IPMA — Risco de incêndio rural (RCM)"}


async def observacoes(estacao: str) -> dict:
    estacoes = await get_json(f"{IPMA}/observation/meteorology/stations/stations.json")
    lista = [{"local": e["properties"]["localEstacao"], "id": e["properties"]["idEstacao"]} for e in estacoes]
    escolhida = _escolher(lista, estacao)
    obs: dict[str, Any] = await get_json(f"{IPMA}/observation/meteorology/stations/observations.json")
    leituras = []
    for hora in sorted(obs, reverse=True):
        o = (obs[hora] or {}).get(str(escolhida["id"]))
        if not o:
            continue
        limpo = {k: (None if v == -99.0 else v) for k, v in o.items()}
        leituras.append({"hora_utc": hora, "temperatura_c": limpo.get("temperatura"),
                         "humidade_pct": limpo.get("humidade"), "vento_kmh": limpo.get("intensidadeVentoKM"),
                         "precipitacao_mm": limpo.get("precAcumulada"), "pressao_hpa": limpo.get("pressao")})
        if len(leituras) == 6:
            break
    return {"estacao": escolhida["local"], "leituras": leituras, "fonte": "IPMA — rede de estações meteorológicas"}
