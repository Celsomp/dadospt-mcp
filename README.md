# dadospt-mcp 🇵🇹

<!-- mcp-name: io.github.Celsomp/dadospt-mcp -->

[![testes](https://github.com/Celsomp/dadospt-mcp/actions/workflows/testes.yml/badge.svg)](https://github.com/Celsomp/dadospt-mcp/actions/workflows/testes.yml)
[![PyPI](https://img.shields.io/pypi/v/dadospt-mcp)](https://pypi.org/project/dadospt-mcp/)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)
[![Glama](https://glama.ai/mcp/servers/Celsomp/dadospt-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Celsomp/dadospt-mcp)

**Servidor MCP com dados públicos de Portugal para agentes de IA.**

> ⚠️ **Uso comercial:** o código é livre (MIT), mas cada fonte tem as suas condições. O **IPMA** (tempo, UV, mar, sismos, risco de incêndio) e o **Fogos.pt** (incêndios) só autorizam uso **sem fins lucrativos**, e as condições da **DGEG** (combustíveis) não são claras. Antes de usar estas ferramentas num produto pago, pede autorização às entidades. Detalhes em [FONTES.md](FONTES.md).

Liga o Claude, o Cursor, o VS Code ou um agente de WhatsApp a dados reais de Portugal: valida NIF e IBAN, confirma códigos postais, calcula prazos com feriados, consulta o tempo, a Euribor e as estatísticas do INE.

> Projeto independente e open-source. Sem ligação oficial ao Estado ou às entidades que publicam os dados. Ver [FONTES.md](FONTES.md) para as condições de uso de cada fonte.

## Ferramentas (44) e prompts (5)

| Área | Ferramenta | Fonte |
|---|---|---|
| Validação | `validar_nif` · `validar_iban` · `validar_telefone` | Cálculo local |
| Calendário | `feriados_nacionais` · `verificar_data` · `somar_dias_uteis` | Cálculo local (Código do Trabalho) |
| Geografia | `codigo_postal` · `localizar_coordenadas` · `municipio` · `freguesia` | GeoAPI.pt |
| Tempo e clima | `previsao_tempo` · `avisos_meteorologicos` · `locais_ipma` · `tempo_agora` · `indice_uv` · `estado_mar` · `risco_incendio` · `sismos_recentes` | IPMA |
| Estatística | `ine_indicador` · `ine_metadados` | INE |
| Financeiro | `euribor` · `cambios` · `inflacao_portugal` · `validar_iva_europeu` | BCE · VIES |
| Economia | `indicador_economico` (desemprego, PIB, preços da habitação, dívida, salário mínimo, turismo, população) · `eurostat_dados` | Eurostat |
| Banca em Portugal | `taxas_juro_portugal` · `bportugal_serie` | Banco de Portugal (BPstat) |
| Parlamento | `parlamento_deputados` · `parlamento_deputado` · `parlamento_iniciativas` · `parlamento_iniciativa` · `parlamento_votacoes` · `parlamento_votacao` · `parlamento_partidos` | Assembleia da República (via api.votoaberto.org) |
| Combustíveis | `combustiveis_mais_baratos` | DGEG |
| Incêndios | `incendios_ativos` | Fogos.pt (dados da ANEPC) |
| Transportes | `transportes_paragens` · `transportes_proximas_partidas` · `transportes_alertas` | Carris Metropolitana |
| Saúde | `sns_urgencias` · `sns_pesquisar_dados` · `sns_dados` | Portal da Transparência do SNS |
| Dados abertos | `pesquisar_dados_abertos` | dados.gov.pt |

Nenhuma ferramenta precisa de chave de API. Opcional: `FOGOS_API_KEY` (chave gratuita do Fogos.pt) aumenta o limite de pedidos dos incêndios.

### Prompts prontos

| Prompt | O que faz |
|---|---|
| `qualificar_lead` | Valida telefone (com WhatsApp?), código postal e NIF de um lead e sugere o próximo passo |
| `ficha_municipio` | Resumo de um concelho com dados gerais, tempo e avisos |
| `prazo_entrega` | Data de entrega em dias úteis, com os feriados pelo caminho |
| `simulacao_credito` | Prestação de crédito habitação com Euribor atual e TAEG média em Portugal |
| `tema_parlamento` | Iniciativas e votações recentes sobre um tema, com o voto de cada partido |

## Instalar

```bash
# com uv (recomendado)
uvx dadospt-mcp

# ou com pip
pip install dadospt-mcp
```

### Claude Code

```bash
claude mcp add dadospt -- uvx dadospt-mcp
```

### Claude Desktop / Cursor

```json
{
  "mcpServers": {
    "dadospt": {
      "command": "uvx",
      "args": ["dadospt-mcp"]
    }
  }
}
```

## Alojar num servidor (Easypanel, Docker)

O servidor também funciona por HTTP (streamable-http), para ligares agentes remotos sem instalar nada:

```bash
docker build -t dadospt-mcp .
docker run -p 8000:8000 dadospt-mcp
# endpoint: http://localhost:8000/mcp
```

No **Easypanel**: cria uma App a partir do repositório Git, usa o `Dockerfile` e expõe a porta `8000`. O endpoint fica em `https://<o-teu-dominio>/mcp`.

> ⚠️ Nesta versão o endpoint HTTP é público. Se o alojares, põe-no atrás de autenticação (por exemplo, Basic Auth no Easypanel) ou num domínio que não divulgues.

## Exemplos de perguntas

- "O NIF 509 442 013 é válido? É de empresa?"
- "Este cliente deu o código postal 3730-901. Em que concelho fica?"
- "Se o pedido entrar hoje, qual é a data de entrega em 5 dias úteis?"
- "Qual foi a Euribor a 12 meses nos últimos 6 meses?"
- "Vai chover em Aveiro este fim de semana? Há avisos?"
- "Confirma no VIES o IVA PT500697256."
- "Qual é a TAEG média do crédito habitação em Portugal?"
- "Como votaram os partidos as últimas iniciativas sobre habitação?"
- "Onde está o gasóleo mais barato em Almada?"
- "Há incêndios ativos no distrito de Viseu?"
- "Quando passa o próximo autocarro em Cacilhas?"
- "Qual é o risco de incêndio hoje em Mação?"
- "Quanto vale hoje 1 euro em reais e dólares?"
- "Como está o mar na Figueira da Foz amanhã?"

## Novidades

Ver [CHANGELOG.md](CHANGELOG.md).

## Desenvolvimento

```bash
pip install -e ".[dev]"
pytest              # testes sem rede
pytest -m rede      # testes com pedidos reais às APIs
dadospt-mcp --http  # servir por HTTP na porta 8000
```

## Licença

Código: MIT © Celso Pereira. Os dados pertencem às respetivas fontes e seguem as licenças delas (ver [FONTES.md](FONTES.md)).

Inspirado no [mcp-brasil](https://github.com/Mcp-Brasil/mcp-brasil).

---

## English summary

**dadospt-mcp** is a [Model Context Protocol](https://modelcontextprotocol.io) server that gives AI assistants (Claude, Cursor, VS Code, custom agents) access to Portuguese public data, with no API keys required.

**44 tools** covering: Portuguese tax ID (NIF), IBAN and phone validation; national holidays and business-day calculations; postal codes, addresses and municipalities (GeoAPI.pt); weather, warnings, UV, sea state, wildfire risk and earthquakes (IPMA); statistics (INE, Eurostat); Euribor, exchange rates and inflation (ECB); bank interest rates (Banco de Portugal); EU VAT validation (VIES); Parliament members, bills and votes; cheapest fuel stations (DGEG); active wildfires (Fogos.pt); Lisbon-area buses in real time (Carris Metropolitana); national health service data (SNS); and the national open data portal (dados.gov.pt). Plus 5 ready-made prompts.

```bash
claude mcp add dadospt -- uvx dadospt-mcp
```

Tool names and answers are in European Portuguese. The code is MIT-licensed; **each data source keeps its own terms** — IPMA and Fogos.pt allow non-commercial use only. See [FONTES.md](FONTES.md) (in Portuguese).
