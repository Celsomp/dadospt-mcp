"""Portal da Transparência do SNS (transparencia.sns.gov.pt, API Opendatasoft v2.1)."""

from __future__ import annotations

from typing import Any

from .http import get_json

SNS = "https://transparencia.sns.gov.pt/api/explore/v2.1/catalog/datasets"
FONTE = "Portal da Transparência do SNS (transparencia.sns.gov.pt)"


async def pesquisar(termo: str, limite: int = 15) -> dict:
    r = await get_json(SNS, params={"q": termo, "limit": max(1, min(limite, 50))})
    return {
        "total": r.get("total_count"),
        "conjuntos": [
            {"id": d["dataset_id"], "titulo": d["metas"]["default"].get("title"),
             "atualizado": d["metas"]["default"].get("modified"),
             "campos": [f["name"] for f in d.get("fields", [])][:25]}
            for d in r.get("results", [])
        ],
        "fonte": FONTE,
    }


async def registos(conjunto: str, filtro: str | None = None, ordenar: str | None = None,
                   limite: int = 20) -> dict:
    params: dict[str, Any] = {"limit": max(1, min(limite, 100))}
    if filtro:
        params["where"] = filtro
    if ordenar:
        params["order_by"] = ordenar
    r = await get_json(f"{SNS}/{conjunto}/records", params=params)
    return {"conjunto": conjunto, "total": r.get("total_count"), "registos": r.get("results", []), "fonte": FONTE}


async def urgencias(instituicao: str | None = None, meses: int = 3) -> dict:
    filtro = f'search(instituicao, "{instituicao.replace(chr(34), "")}")' if instituicao else None
    r = await registos("atendimentos-por-tipo-de-urgencia-hospitalar-link", filtro, "tempo desc",
                       limite=meses if instituicao else 100)
    if not instituicao and r["registos"]:
        ultimo = r["registos"][0]["tempo"]
        r["registos"] = [x for x in r["registos"] if x["tempo"] == ultimo]
    for x in r["registos"]:
        x.pop("localizacao_geografica", None)
        x.pop("periodoformat2", None)
    return r
