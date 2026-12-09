"""Servidor MCP dadospt — ferramentas de dados públicos portugueses."""

from __future__ import annotations

import argparse
import os
from datetime import date

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import __version__, feriados as fer, fontes, validacao as val

LEITURA = ToolAnnotations(readOnlyHint=True, openWorldHint=True)
OFFLINE = ToolAnnotations(readOnlyHint=True, openWorldHint=False)

mcp = MCPServer(
    name="dadospt",
    title="Dados Públicos de Portugal",
    version=__version__,
    instructions=(
        "Ferramentas com dados públicos de Portugal: validação de NIF, IBAN e telefone; "
        "feriados e dias úteis; códigos postais, moradas e municípios (GeoAPI.pt); tempo e "
        "avisos (IPMA); estatísticas (INE); Euribor (BCE); validação de IVA europeu (VIES); "
        "e pesquisa no dados.gov.pt. Responde sempre em português de Portugal e cita a fonte."
    ),
)


# ------------------------------------------------------------- Validação
@mcp.tool(annotations=OFFLINE)
def validar_nif(nif: str) -> dict:
    """Valida um NIF/NIPC português e indica o tipo de entidade (singular, empresa, etc.).
    Só verifica o formato e o dígito de controlo; não confirma que a entidade existe."""
    return val.validar_nif(nif)


@mcp.tool(annotations=OFFLINE)
def validar_iban(iban: str) -> dict:
    """Valida um IBAN (verificação módulo 97). Para IBAN portugueses devolve o código do banco."""
    return val.validar_iban(iban)


@mcp.tool(annotations=OFFLINE)
def validar_telefone(numero: str) -> dict:
    """Valida um número de telefone português, diz se é telemóvel ou fixo e devolve-o
    normalizado (+351…) e no formato usado pelo WhatsApp (351…)."""
    return val.validar_telefone(numero)


# ------------------------------------------------------------- Feriados
@mcp.tool(annotations=OFFLINE)
def feriados_nacionais(ano: int, incluir_carnaval: bool = False) -> list[dict]:
    """Lista os feriados nacionais de Portugal num ano (inclui os móveis: Sexta-feira Santa,
    Páscoa e Corpo de Deus). Os feriados municipais não estão incluídos."""
    return fer.feriados(ano, incluir_carnaval)


@mcp.tool(annotations=OFFLINE)
def verificar_data(data: str) -> dict:
    """Diz se uma data (AAAA-MM-DD) é feriado nacional, fim de semana ou dia útil em Portugal."""
    d = date.fromisoformat(data)
    f = fer.e_feriado(d)
    return {
        "data": d.isoformat(),
        "dia_semana": ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"][d.weekday()],
        "feriado": f["nome"] if f else None,
        "fim_de_semana": d.weekday() >= 5,
        "dia_util": fer.e_dia_util(d),
    }


@mcp.tool(annotations=OFFLINE)
def somar_dias_uteis(data_inicio: str, dias: int) -> dict:
    """Soma (ou subtrai, com valor negativo) dias úteis a uma data, saltando fins de semana e
    feriados nacionais. Útil para prazos de entrega, respostas e marcações."""
    resultado = fer.somar_dias_uteis(date.fromisoformat(data_inicio), dias)
    return {"data_inicio": data_inicio, "dias_uteis": dias, "resultado": resultado.isoformat()}


# ------------------------------------------------------------- Geografia
@mcp.tool(annotations=LEITURA)
async def codigo_postal(codigo: str) -> dict:
    """Informação de um código postal português (0000-000): localidade, concelho, distrito,
    freguesias e ruas. Fonte: GeoAPI.pt (CTT/INE/DGT)."""
    cp = val.formatar_codigo_postal(codigo)
    if cp is None:
        return {"erro": "Código postal inválido. Use o formato 0000-000."}
    return await fontes.geo_codigo_postal(cp)


@mcp.tool(annotations=LEITURA)
async def localizar_coordenadas(latitude: float, longitude: float) -> dict:
    """Diz a que freguesia, concelho e distrito pertencem umas coordenadas GPS. Fonte: GeoAPI.pt."""
    return await fontes.geo_coordenadas(latitude, longitude)


@mcp.tool(annotations=LEITURA)
async def municipio(nome: str) -> dict:
    """Dados de um município português (concelho): distrito, freguesias, população, contactos
    da câmara, etc. Fonte: GeoAPI.pt."""
    return await fontes.geo_municipio(nome)


@mcp.tool(annotations=LEITURA)
async def freguesia(nome: str, municipio: str | None = None) -> dict:
    """Dados de uma freguesia. Indique o município para evitar ambiguidades (há freguesias
    com o mesmo nome em vários concelhos). Fonte: GeoAPI.pt."""
    return await fontes.geo_freguesia(nome, municipio)


# ------------------------------------------------------------------ IPMA
@mcp.tool(annotations=LEITURA)
async def previsao_tempo(local: str) -> dict:
    """Previsão do tempo até 5 dias para uma capital de distrito ou ilha (ex.: Lisboa, Porto,
    Aveiro, Funchal). Fonte: IPMA."""
    return await fontes.ipma_previsao(local)


@mcp.tool(annotations=LEITURA)
async def avisos_meteorologicos(area: str | None = None) -> list[dict]:
    """Avisos meteorológicos ativos (amarelo, laranja, vermelho) para os próximos 3 dias.
    Opcionalmente filtra por código de área do IPMA (ex.: LSB, PTO, AVR, FAR)."""
    return await fontes.ipma_avisos(area)


@mcp.tool(annotations=LEITURA)
async def locais_ipma() -> list[dict]:
    """Lista os locais (capitais de distrito e ilhas) com previsão do IPMA."""
    return await fontes.ipma_locais()


# ------------------------------------------------------------------- INE
@mcp.tool(annotations=LEITURA)
async def ine_indicador(codigo: str, periodo: str | None = None, geografia: str | None = None) -> list:
    """Obtém os dados de um indicador do INE pelo código (7 dígitos, ex.: '0008273').
    'periodo' corresponde à dimensão Dim1 (ex.: 'S7A2021') e 'geografia' à Dim2 (código
    geográfico). Os códigos encontram-se em ine.pt > Base de Dados."""
    dims = {}
    if periodo:
        dims["Dim1"] = periodo
    if geografia:
        dims["Dim2"] = geografia
    return await fontes.ine_indicador(codigo, dims)


@mcp.tool(annotations=LEITURA)
async def ine_metadados(codigo: str) -> list:
    """Metadados de um indicador do INE: nome, unidade, periodicidade e dimensões disponíveis."""
    return await fontes.ine_metadados(codigo)


# ----------------------------------------------------------- Financeiro
@mcp.tool(annotations=LEITURA)
async def euribor(prazo: str = "12m", ultimos_meses: int = 12) -> dict:
    """Taxa Euribor (média mensal) a 1m, 3m, 6m ou 12m. Fonte: Banco Central Europeu.
    Útil para simuladores de crédito habitação."""
    return await fontes.euribor(prazo, ultimos_meses)


@mcp.tool(annotations=LEITURA)
async def validar_iva_europeu(numero: str, pais: str = "PT") -> dict:
    """Confirma no VIES (Comissão Europeia) se um número de IVA está ativo para operações
    intracomunitárias e devolve o nome e morada registados, quando o país os disponibiliza."""
    numero = numero.replace(" ", "").upper()
    if numero[:2].isalpha():
        pais, numero = numero[:2], numero[2:]
    return await fontes.vies(pais, numero)


# --------------------------------------------------------- dados.gov.pt
@mcp.tool(annotations=LEITURA)
async def pesquisar_dados_abertos(termo: str, limite: int = 10) -> list[dict]:
    """Pesquisa conjuntos de dados no portal de dados abertos do Estado (dados.gov.pt)."""
    return await fontes.dados_gov_pesquisar(termo, limite)


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor MCP com dados públicos de Portugal")
    parser.add_argument("--http", action="store_true", help="Servir por HTTP (streamable-http) em vez de stdio")
    parser.add_argument("--host", default=os.getenv("HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    args = parser.parse_args()
    if args.http or os.getenv("MCP_TRANSPORT") == "http":
        mcp.run("streamable-http", host=args.host, port=args.port, stateless_http=True)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
