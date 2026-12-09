"""Cliente HTTP partilhado, com timeouts e mensagens de erro em português."""

from __future__ import annotations

from typing import Any

import httpx

from . import __version__

USER_AGENT = f"dadospt-mcp/{__version__} (projeto open-source)"
TIMEOUT = httpx.Timeout(15.0, connect=5.0)


class ErroFonte(Exception):
    """Erro ao consultar uma fonte de dados externa."""


async def get_json(url: str, params: dict[str, Any] | None = None) -> Any:
    return await _pedido("GET", url, params=params)


async def post_json(url: str, corpo: dict[str, Any]) -> Any:
    return await _pedido("POST", url, json=corpo)


async def _pedido(metodo: str, url: str, **kwargs: Any) -> Any:
    try:
        async with httpx.AsyncClient(
            timeout=TIMEOUT, headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            follow_redirects=True,
        ) as cliente:
            r = await cliente.request(metodo, url, **kwargs)
    except httpx.TimeoutException as e:
        raise ErroFonte(f"A fonte não respondeu a tempo ({url}).") from e
    except httpx.HTTPError as e:
        raise ErroFonte(f"Não foi possível contactar a fonte ({url}): {e}") from e
    if r.status_code == 404:
        raise ErroFonte("Não encontrado na fonte (404).")
    if r.status_code >= 400:
        raise ErroFonte(f"A fonte devolveu erro {r.status_code}: {r.text[:200]}")
    try:
        return r.json()
    except ValueError as e:
        raise ErroFonte("A fonte não devolveu JSON válido.") from e
