# Histórico de alterações

## v0.4.1 — 2026-12-10
- Publicação no PyPI e no registo oficial de servidores MCP (`io.github.Celsomp/dadospt-mcp`).

## v0.4.0 — 2026-12-09
- IPMA: observações em tempo real (`tempo_agora`), índice UV, estado do mar, risco de incêndio por concelho e sismos.
- BCE: câmbios de referência (`cambios`) e inflação em Portugal (`inflacao_portugal`).
- Eurostat: `indicador_economico` (desemprego, PIB, preços da habitação, dívida, salário mínimo, turismo, população) e `eurostat_dados`.
- GeoAPI: as respostas deixam de incluir polígonos GeoJSON.
- Pedidos às APIs identificam-se com o link do repositório (User-Agent).
- Testes automáticos no GitHub Actions (Linux e Windows, Python 3.10–3.13).

## v0.3.0 — 2026-12-09
- Combustíveis mais baratos (DGEG), incêndios ativos (Fogos.pt), Carris Metropolitana (paragens, partidas em tempo real, alertas) e Portal da Transparência do SNS.
- Fogos.pt: cache de 3 minutos e chave opcional `FOGOS_API_KEY`.

## v0.2.0 — 2026-12-09
- Banco de Portugal (taxas de juro, qualquer série do BPstat) e Parlamento (deputados, iniciativas, votações, partidos).
- 5 prompts prontos: `qualificar_lead`, `ficha_municipio`, `prazo_entrega`, `simulacao_credito`, `tema_parlamento`.

## v0.1.0 — 2026-12-09
- Primeira versão: validação de NIF, IBAN e telefone; feriados e dias úteis; GeoAPI.pt; IPMA; INE; Euribor; VIES; dados.gov.pt.
