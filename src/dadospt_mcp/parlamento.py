"""Assembleia da República via api.votoaberto.org (API não oficial, baseada nos dados
abertos oficiais do Parlamento; projeto de Frederico Muñoz)."""

from __future__ import annotations

from typing import Any

from .http import get_json

VOTOABERTO = "https://api.votoaberto.org/api/v1"
FONTE = "Assembleia da República (dados abertos) via api.votoaberto.org"


def _params(**kw: Any) -> dict:
    return {k: v for k, v in kw.items() if v not in (None, "")}


async def _lista(caminho: str, **kw: Any) -> dict:
    r = await get_json(f"{VOTOABERTO}{caminho}", params=_params(**kw))
    return {"total": (r.get("pagination") or {}).get("total"), "resultados": r.get("data", []), "fonte": FONTE}


async def deputados(nome=None, partido=None, circulo=None, legislatura=None, limite=20) -> dict:
    return await _lista("/deputados/", q=nome, partido=partido, circulo=circulo,
                        legislatura=legislatura, limit=limite)


async def deputado(dep_id: int, legislatura=None) -> dict:
    r = await get_json(f"{VOTOABERTO}/deputados/{dep_id}", params=_params(legislatura=legislatura))
    return {**r, "fonte": FONTE}


async def iniciativas(texto=None, partido=None, legislatura=None, desde=None, ate=None, limite=20) -> dict:
    return await _lista("/iniciativas/", q=texto, autor_gp=partido, legislatura=legislatura,
                        data_desde=desde, data_ate=ate, limit=limite)


async def iniciativa(ini_id: str) -> dict:
    r = await get_json(f"{VOTOABERTO}/iniciativas/{ini_id}")
    # Remove listas longas de eventos para poupar contexto
    r.pop("ini_eventos", None)
    return {**r, "fonte": FONTE}


async def votacoes(texto=None, resultado=None, legislatura=None, desde=None, ate=None,
                   partido_favor=None, partido_contra=None, limite=20) -> dict:
    return await _lista("/iniciativas/votacoes/", q=texto, resultado=resultado, legislatura=legislatura,
                        data_desde=desde, data_ate=ate, partido_favor=partido_favor,
                        partido_contra=partido_contra, limit=limite)


async def votacao(vot_id: str) -> dict:
    r = await get_json(f"{VOTOABERTO}/iniciativas/votacoes/{vot_id}")
    return {
        "votacao": r.get("vot_id"),
        "iniciativa": r.get("ini_titulo"),
        "ini_id": r.get("ini_id"),
        "fase": r.get("fase"),
        "data": r.get("data"),
        "resultado": r.get("resultado"),
        "unanime": r.get("unanime"),
        "votos_por_partido": r.get("detalhe_parsed"),
        "fonte": FONTE,
    }


async def partidos(legislatura=None) -> dict:
    return await _lista("/partidos/", legislatura=legislatura, limit=50)
