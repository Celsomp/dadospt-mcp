"""Testa BPstat e Parlamento com respostas reais capturadas em dezembro de 2026 (sem rede)."""

from dadospt_mcp import bportugal, parlamento


async def test_bportugal_serie(monkeypatch):
    async def falso(url, params=None):
        if url.endswith("/series/"):
            return [{"id": 12519805, "label": "Taxa de juro (TAA) de novos depósitos a prazo até 1 ano dos particulares",
                     "description": "…", "obs_updated_at": "2026-12-02T10:30:00Z",
                     "dataset_id": "ec7b2a0f066656833f1013b3a2f9f189", "domain_ids": [21]}]
        assert "/domains/21/datasets/ec7b2a0f066656833f1013b3a2f9f189/" in url
        assert params["series_ids"] == 12519805 and params["obs_last_n"] == 3
        return {"value": [1.62, 1.83, 2.01],
                "dimension": {"reference_date": {"category": {"index": ["2026-08-31", "2026-09-30", "2026-10-31"]}}}}

    monkeypatch.setattr(bportugal, "get_json", falso)
    r = await bportugal.serie(12519805, 3)
    assert r["valores"][-1] == {"data": "2026-10-31", "valor": 2.01}
    assert r["fonte"].startswith("Banco de Portugal")


def test_bportugal_jsonstat_indice_objeto():
    dados = {"value": {"0": 1.0, "1": 2.0},
             "dimension": {"reference_date": {"category": {"index": {"2026-02-28": 1, "2026-01-31": 0}}}}}
    assert bportugal._observacoes(dados) == [{"data": "2026-01-31", "valor": 1.0}, {"data": "2026-02-28", "valor": 2.0}]


async def test_parlamento_deputados(monkeypatch):
    async def falso(url, params=None):
        assert url.endswith("/deputados/") and params == {"q": "costa", "limit": 1}
        return {"data": [{"legislatura": "L17", "dep_cad_id": 8159.0, "nome_parlamentar": "Ana Carla Costa",
                          "circulo_atual": "Lisboa", "partido_atual": "PS", "situacao_atual": "Suplente"}],
                "pagination": {"limit": 1, "offset": 0, "total": 162}}

    monkeypatch.setattr(parlamento, "get_json", falso)
    r = await parlamento.deputados(nome="costa", limite=1)
    assert r["total"] == 162 and r["resultados"][0]["partido_atual"] == "PS"


async def test_parlamento_votacao(monkeypatch):
    async def falso(url, params=None):
        return {"vot_id": "193352", "ini_id": "377443", "ini_titulo": "Profissionalização…",
                "fase": "Votação final", "data": "2026-12-02", "resultado": "Rejeitado", "unanime": None,
                "detalhe_parsed": {"a_favor": ["PS", "IL", "L", "BE", "JPP"], "contra": ["PSD"],
                                   "abstencao": ["CH", "PCP"], "ausencia": []}}

    monkeypatch.setattr(parlamento, "get_json", falso)
    r = await parlamento.votacao("193352")
    assert r["resultado"] == "Rejeitado" and r["votos_por_partido"]["contra"] == ["PSD"]
