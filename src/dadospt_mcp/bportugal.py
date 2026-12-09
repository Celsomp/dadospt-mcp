"""Banco de Portugal — BPstat (bpstat.bportugal.pt/data/v1), respostas em JSON-stat."""

from __future__ import annotations

from typing import Any

from .http import ErroFonte, get_json

BPSTAT = "https://bpstat.bportugal.pt/data/v1"

# Séries úteis, verificadas no BPstat (dezembro 2026). Use bportugal_serie para qualquer outra.
SERIES_UTEIS: dict[str, tuple[int, str]] = {
    "taeg_habitacao": (12533714, "TAEG de novos contratos de crédito à habitação (mensal, %)"),
    "taeg_consumo": (12533713, "TAEG de novos contratos de crédito ao consumo (mensal, %)"),
    "taxa_stock_habitacao_mais_5_anos": (12519759, "Taxa de juro (TAA) do stock de crédito à habitação a mais de 5 anos (%)"),
    "taxa_novos_emprestimos_empresas": (12533748, "Taxa de juro (TAA) de novos empréstimos às empresas não financeiras (%)"),
    "taxa_depositos_prazo_particulares": (12519805, "Taxa de juro (TAA) de novos depósitos a prazo até 1 ano dos particulares (%)"),
}


async def serie(series_id: int, ultimas: int = 12) -> dict:
    meta = await get_json(f"{BPSTAT}/series/", params={"lang": "PT", "series_ids": series_id})
    if not meta:
        raise ErroFonte(f"Série {series_id} não encontrada no BPstat.")
    m = meta[0]
    dominio = (m.get("domain_ids") or [None])[0]
    dataset = m.get("dataset_id")
    if dominio is None or not dataset:
        raise ErroFonte("A série não indica domínio ou dataset.")
    dados = await get_json(
        f"{BPSTAT}/domains/{dominio}/datasets/{dataset}/",
        params={"lang": "PT", "series_ids": series_id, "obs_last_n": max(1, min(ultimas, 240))},
    )
    return {
        "serie_id": series_id,
        "nome": m.get("label"),
        "descricao": m.get("description"),
        "atualizado": m.get("obs_updated_at"),
        "valores": _observacoes(dados),
        "fonte": "Banco de Portugal — BPstat",
    }


def _observacoes(dados: dict[str, Any]) -> list[dict]:
    """Converte um JSON-stat com uma única série numa lista data/valor."""
    datas = dados["dimension"]["reference_date"]["category"]["index"]
    if isinstance(datas, dict):  # JSON-stat permite índice como objeto {data: posição}
        datas = sorted(datas, key=datas.get)
    valores = dados.get("value") or []
    if isinstance(valores, dict):
        valores = [valores.get(str(i)) for i in range(len(datas))]
    return [{"data": d, "valor": v} for d, v in zip(datas, valores)]
