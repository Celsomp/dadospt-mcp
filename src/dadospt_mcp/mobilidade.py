"""Combustíveis (DGEG), incêndios (fogos.pt) e autocarros da Carris Metropolitana."""

from __future__ import annotations

import os
import time
import unicodedata
from typing import Any

from .http import ErroFonte, LimitePedidos, get_json

DGEG = "https://precoscombustiveis.dgeg.gov.pt/api/PrecoComb"
FOGOS = "https://api.fogos.pt/v2"
CARRIS_MET = "https://api.carrismetropolitana.pt/v2"

COMBUSTIVEIS = {
    "gasoleo": 2101, "gasoleo simples": 2101, "gasoleo especial": 2105, "gasoleo colorido": 2150,
    "gasolina 95": 3201, "gasolina simples 95": 3201, "gasolina especial 95": 3205,
    "gasolina 98": 3400, "gasolina especial 98": 3405, "gpl": 1120, "gpl auto": 1120,
    "biodiesel": 2115,
}


def _norm(texto: str | None) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", (texto or "").lower()) if unicodedata.category(c) != "Mn"
    ).strip()


# ------------------------------------------------------------------ DGEG
async def _dgeg(caminho: str, **params: Any) -> Any:
    r = await get_json(f"{DGEG}/{caminho}", params=params or None)
    if not r.get("status"):
        raise ErroFonte(r.get("mensagem") or "A DGEG não devolveu resultados.")
    return r["resultado"]


async def _id_por_nome(lista: list[dict], nome: str, tipo: str) -> int:
    alvo = _norm(nome)
    for item in lista:
        if _norm(item["Descritivo"]) == alvo:
            return item["Id"]
    for item in lista:
        if alvo in _norm(item["Descritivo"]):
            return item["Id"]
    raise ErroFonte(f"{tipo} '{nome}' não encontrado. Opções: " + ", ".join(i["Descritivo"] for i in lista))


async def combustiveis_mais_baratos(combustivel: str = "gasoleo", distrito: str | None = None,
                                    municipio: str | None = None, marca: str | None = None,
                                    limite: int = 10) -> dict:
    id_comb = COMBUSTIVEIS.get(_norm(combustivel))
    if id_comb is None:
        raise ErroFonte(f"Combustível desconhecido. Use um de: {', '.join(sorted(set(COMBUSTIVEIS)))}")
    params: dict[str, Any] = {"idsTiposComb": id_comb, "idMarca": "", "idTipoPosto": "",
                              "idDistrito": "", "idsMunicipios": "", "qtdPorPagina": 200, "pagina": 1}
    if distrito:
        params["idDistrito"] = await _id_por_nome(await _dgeg("GetDistritos"), distrito, "Distrito")
    if municipio:
        if not distrito:
            raise ErroFonte("Indique também o distrito para filtrar por município.")
        lista = await _dgeg("GetMunicipios", idDistrito=params["idDistrito"])
        params["idsMunicipios"] = await _id_por_nome(lista, municipio, "Município")
    if marca:
        params["idMarca"] = await _id_por_nome(await _dgeg("GetMarcas"), marca, "Marca")
    postos = await _dgeg("PesquisarPostos", **params)

    def preco(p: dict) -> float:
        try:
            return float(p["Preco"].replace("€", "").replace(",", ".").strip())
        except (KeyError, ValueError):
            return float("inf")

    postos.sort(key=preco)
    return {
        "combustivel": postos[0]["Combustivel"] if postos else combustivel,
        "total_postos": postos[0].get("Quantidade") if postos else 0,
        "postos": [
            {"nome": p["Nome"], "marca": p["Marca"], "preco_eur_litro": preco(p),
             "morada": f'{p["Morada"]}, {p["CodPostal"]} {p["Localidade"]}', "municipio": p["Municipio"],
             "atualizado": p["DataAtualizacao"], "lat": p["Latitude"], "lon": p["Longitude"]}
            for p in postos[: max(1, min(limite, 50))]
        ],
        "fonte": "DGEG — Preços dos Combustíveis Online (precoscombustiveis.dgeg.gov.pt)",
    }


# ------------------------------------------------------------- fogos.pt
_cache_fogos: tuple[float, dict] | None = None


async def _ocorrencias_fogos() -> dict:
    """Cache de 3 minutos: a API pública do Fogos.pt limita pedidos anónimos."""
    global _cache_fogos
    if _cache_fogos and time.time() - _cache_fogos[0] < 180:
        return _cache_fogos[1]
    chave = os.getenv("FOGOS_API_KEY")
    try:
        r = await get_json(f"{FOGOS}/incidents/active", headers={"X-API-Key": chave} if chave else None)
    except LimitePedidos as e:
        raise LimitePedidos(
            "O Fogos.pt limitou os pedidos anónimos. Tente daqui a alguns minutos ou defina a variável "
            "FOGOS_API_KEY com uma chave pedida em https://api.fogos.pt/api/request-access"
        ) from e
    _cache_fogos = (time.time(), r)
    return r


async def incendios_ativos(distrito: str | None = None, concelho: str | None = None,
                           so_incendios: bool = True) -> dict:
    r = await _ocorrencias_fogos()
    ocorrencias = r.get("data", [])
    if so_incendios:
        ocorrencias = [o for o in ocorrencias if o.get("isFire")]
    if distrito:
        ocorrencias = [o for o in ocorrencias if _norm(o.get("district")) == _norm(distrito)]
    if concelho:
        ocorrencias = [o for o in ocorrencias if _norm(o.get("concelho")) == _norm(concelho)]
    return {
        "total": len(ocorrencias),
        "ocorrencias": [
            {"local": o.get("location"), "natureza": o.get("natureza"), "estado": o.get("status"),
             "inicio": f'{o.get("date")} {o.get("hour")}', "operacionais": o.get("man"),
             "meios_terrestres": o.get("terrain"), "meios_aereos": o.get("aerial"),
             "lat": o.get("lat"), "lon": o.get("lng"), "id": o.get("id")}
            for o in ocorrencias
        ],
        "fonte": "Fogos.pt (dados da ANEPC — Autoridade Nacional de Emergência e Proteção Civil)",
    }


# -------------------------------------------------- Carris Metropolitana
_cache_paragens: tuple[float, list[dict]] | None = None


async def _paragens() -> list[dict]:
    global _cache_paragens
    if _cache_paragens and time.time() - _cache_paragens[0] < 6 * 3600:
        return _cache_paragens[1]
    dados = await get_json(f"{CARRIS_MET}/stops")
    _cache_paragens = (time.time(), dados)
    return dados


async def paragens(nome: str, limite: int = 15) -> dict:
    alvo = _norm(nome)
    encontradas = [p for p in await _paragens() if alvo in _norm(p.get("long_name"))]
    return {
        "total": len(encontradas),
        "paragens": [
            {"id": p["id"], "nome": p.get("long_name"), "linhas": p.get("line_ids", []),
             "lat": p.get("lat"), "lon": p.get("lon")}
            for p in encontradas[: max(1, min(limite, 50))]
        ],
        "fonte": "Carris Metropolitana (API aberta)",
    }


async def proximas_partidas(paragem_id: str, limite: int = 10, agora: float | None = None) -> dict:
    chegadas = await get_json(f"{CARRIS_MET}/arrivals/by_stop/{paragem_id}")
    agora = agora or time.time()

    def hora(c: dict) -> float:
        return c.get("estimated_arrival_unix") or c.get("scheduled_arrival_unix") or 0

    futuras = sorted((c for c in chegadas if hora(c) >= agora - 60), key=hora)
    return {
        "paragem": paragem_id,
        "partidas": [
            {"linha": (c.get("line_id") or "").split("]")[-1], "destino": c.get("headsign"),
             "previsto": c.get("estimated_arrival") or c.get("scheduled_arrival"),
             "horario": c.get("scheduled_arrival"), "tempo_real": c.get("estimated_arrival") is not None,
             "minutos": max(0, round((hora(c) - agora) / 60))}
            for c in futuras[: max(1, min(limite, 30))]
        ],
        "fonte": "Carris Metropolitana (API aberta)",
    }


async def alertas_transportes(linha: str | None = None) -> dict:
    alertas = await get_json(f"{CARRIS_MET}/alerts")

    def texto(campo: dict | None) -> str:
        traducoes = (campo or {}).get("translation", [])
        return next((t["text"] for t in traducoes if t.get("language") == "pt"), traducoes[0]["text"] if traducoes else "")

    resultado = []
    for a in alertas:
        linhas = {(e.get("route_id") or e.get("line_id") or "").split("]")[-1].split("_")[0]
                  for e in a.get("informed_entity", [])}
        if linha and linha not in linhas:
            continue
        resultado.append({"titulo": texto(a.get("header_text")), "descricao": texto(a.get("description_text")),
                          "efeito": a.get("effect"), "linhas": sorted(l for l in linhas if l)})
    return {"total": len(resultado), "alertas": resultado[:50], "fonte": "Carris Metropolitana (API aberta)"}
