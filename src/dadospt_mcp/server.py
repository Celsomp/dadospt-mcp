"""Servidor MCP dadospt — ferramentas de dados públicos portugueses."""

from __future__ import annotations

import argparse
import os
from datetime import date

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import __version__, bportugal, economia, feriados as fer, fontes, ipma_extra, mobilidade, parlamento, sns, validacao as val

LEITURA = ToolAnnotations(readOnlyHint=True, openWorldHint=True)
OFFLINE = ToolAnnotations(readOnlyHint=True, openWorldHint=False)

mcp = MCPServer(
    name="dadospt",
    title="Dados Públicos de Portugal",
    version=__version__,
    instructions=(
        "Ferramentas com dados públicos de Portugal: validação de NIF, IBAN e telefone; "
        "feriados e dias úteis; códigos postais, moradas e municípios (GeoAPI.pt); tempo, avisos, "
        "UV, sismos, mar e risco de incêndio (IPMA); estatísticas (INE e Eurostat); Euribor, câmbios e "
        "inflação (BCE); taxas de juro em Portugal (Banco de "
        "Portugal); deputados, iniciativas e votações (Parlamento); combustíveis mais baratos (DGEG); "
        "incêndios ativos (Fogos.pt); autocarros da Carris Metropolitana; dados do SNS; "
        "validação de IVA europeu (VIES); "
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


# ---------------------------------------------------- Banco de Portugal
@mcp.tool(annotations=LEITURA)
async def taxas_juro_portugal(indicador: str = "taeg_habitacao", ultimos_meses: int = 12) -> dict:
    """Taxas de juro praticadas pelos bancos em Portugal (Banco de Portugal). Indicadores:
    taeg_habitacao, taeg_consumo, taxa_stock_habitacao_mais_5_anos,
    taxa_novos_emprestimos_empresas, taxa_depositos_prazo_particulares."""
    if indicador not in bportugal.SERIES_UTEIS:
        return {"erro": "Indicador desconhecido.", "disponiveis": {k: v[1] for k, v in bportugal.SERIES_UTEIS.items()}}
    serie_id, nome = bportugal.SERIES_UTEIS[indicador]
    r = await bportugal.serie(serie_id, ultimos_meses)
    return {"indicador": indicador, "descricao_curta": nome, **r}


@mcp.tool(annotations=LEITURA)
async def bportugal_serie(serie_id: int, ultimas_observacoes: int = 12) -> dict:
    """Obtém qualquer série estatística do Banco de Portugal (BPstat) pelo ID numérico,
    visível no URL da série em bpstat.bportugal.pt (ex.: 12533714)."""
    return await bportugal.serie(serie_id, ultimas_observacoes)


# ------------------------------------------------------------ Parlamento
@mcp.tool(annotations=LEITURA)
async def parlamento_deputados(nome: str | None = None, partido: str | None = None,
                               circulo: str | None = None, legislatura: str | None = None,
                               limite: int = 20) -> dict:
    """Pesquisa deputados da Assembleia da República por nome, partido (ex.: PS, PSD, CH, IL),
    círculo eleitoral (ex.: Lisboa) ou legislatura (ex.: L17). Por omissão, a atual."""
    return await parlamento.deputados(nome, partido, circulo, legislatura, limite)


@mcp.tool(annotations=LEITURA)
async def parlamento_deputado(deputado_id: int, legislatura: str | None = None) -> dict:
    """Ficha de um deputado (nome completo, círculo, partido, histórico) pelo ID devolvido em
    parlamento_deputados."""
    return await parlamento.deputado(deputado_id, legislatura)


@mcp.tool(annotations=LEITURA)
async def parlamento_iniciativas(texto: str | None = None, partido: str | None = None,
                                 legislatura: str | None = None, desde: str | None = None,
                                 ate: str | None = None, limite: int = 20) -> dict:
    """Pesquisa iniciativas legislativas (projetos de lei, propostas, resoluções) por tema,
    partido autor, legislatura ou datas (AAAA-MM-DD)."""
    return await parlamento.iniciativas(texto, partido, legislatura, desde, ate, limite)


@mcp.tool(annotations=LEITURA)
async def parlamento_iniciativa(iniciativa_id: str) -> dict:
    """Detalhe de uma iniciativa legislativa: autores, tipo, datas e link para o texto."""
    return await parlamento.iniciativa(iniciativa_id)


@mcp.tool(annotations=LEITURA)
async def parlamento_votacoes(texto: str | None = None, resultado: str | None = None,
                              legislatura: str | None = None, desde: str | None = None,
                              ate: str | None = None, partido_favor: str | None = None,
                              partido_contra: str | None = None, limite: int = 20) -> dict:
    """Pesquisa votações de iniciativas: por tema, resultado (Aprovado/Rejeitado), datas ou
    pelo sentido de voto de um partido (ex.: partido_contra='PSD')."""
    return await parlamento.votacoes(texto, resultado, legislatura, desde, ate,
                                     partido_favor, partido_contra, limite)


@mcp.tool(annotations=LEITURA)
async def parlamento_votacao(votacao_id: str) -> dict:
    """Resultado de uma votação com o sentido de voto de cada partido (a favor, contra, abstenção)."""
    return await parlamento.votacao(votacao_id)


@mcp.tool(annotations=LEITURA)
async def parlamento_partidos(legislatura: str | None = None) -> dict:
    """Lista os grupos parlamentares de uma legislatura (por omissão, a atual)."""
    return await parlamento.partidos(legislatura)


# --------------------------------------------------------- IPMA (extra)
@mcp.tool(annotations=LEITURA)
async def indice_uv(local: str) -> dict:
    """Previsão do índice ultravioleta (UV) e nível de risco para uma capital de distrito ou
    ilha, até 3 dias. Fonte: IPMA."""
    return await ipma_extra.indice_uv(local)


@mcp.tool(annotations=LEITURA)
async def sismos_recentes(regiao: str = "continente", magnitude_minima: float = 0.0,
                          limite: int = 20) -> dict:
    """Sismos dos últimos 30 dias registados pelo IPMA. Região: continente, madeira ou açores."""
    return await ipma_extra.sismos(regiao, magnitude_minima, limite)


@mcp.tool(annotations=LEITURA)
async def estado_mar(local: str, dia: int = 0) -> dict:
    """Previsão do estado do mar (ondulação, período, direção e temperatura da água). Locais:
    Viana do Castelo, Porto, Figueira da Foz, Lisboa, Sines, Sagres, Faro, Funchal, Porto Santo,
    Ponta Delgada, Horta, Santa Cruz das Flores. dia: 0 hoje, 1 amanhã, 2 depois de amanhã."""
    return await ipma_extra.estado_mar(local, dia)


@mcp.tool(annotations=LEITURA)
async def risco_incendio(concelho: str, dia: int = 0) -> dict:
    """Risco de incêndio rural previsto para um concelho de Portugal continental
    (Reduzido a Máximo). dia: 0 hoje, 1 amanhã. Fonte: IPMA."""
    return await ipma_extra.risco_incendio(concelho, dia)


@mcp.tool(annotations=LEITURA)
async def tempo_agora(estacao: str) -> dict:
    """Observações meteorológicas mais recentes (temperatura, humidade, vento, chuva, pressão)
    de uma estação do IPMA, pelo nome do local (ex.: 'Lisboa', 'Porto', 'Tavira')."""
    return await ipma_extra.observacoes(estacao)


# --------------------------------------------------------- Economia
@mcp.tool(annotations=LEITURA)
async def cambios(moedas: str = "USD,GBP,BRL", dias: int = 1) -> dict:
    """Taxas de câmbio de referência do euro (BCE). 'moedas' separadas por vírgula, ex.:
    'USD,GBP,BRL,CHF,AOA'. Devolve quanto vale 1 EUR em cada moeda."""
    return await economia.cambios(moedas.split(","), dias)


@mcp.tool(annotations=LEITURA)
async def inflacao_portugal(ultimos_meses: int = 12) -> dict:
    """Inflação homóloga em Portugal (IHPC, %), mensal. Fonte: Eurostat via BCE."""
    return await economia.inflacao(ultimos_meses)


@mcp.tool(annotations=LEITURA)
async def indicador_economico(indicador: str, ultimos_periodos: int = 8, pais: str = "PT") -> dict:
    """Indicadores do Eurostat para Portugal (ou outro país da UE, código de 2 letras):
    desemprego, desemprego_jovens, pib_crescimento, precos_habitacao, divida_publica,
    salario_minimo, dormidas_turisticas, populacao."""
    return await economia.indicador(indicador, ultimos_periodos, pais)


@mcp.tool(annotations=LEITURA)
async def eurostat_dados(dataset: str, filtros: str = "", ultimos_periodos: int = 8, pais: str = "PT") -> dict:
    """Consulta direta a qualquer conjunto do Eurostat (ex.: 'une_rt_m'). 'filtros' no formato
    'dimensao=valor;dimensao=valor' (ex.: 'sex=T;age=TOTAL;unit=PC_ACT;s_adj=SA'). Todas as
    dimensões exceto o tempo têm de ficar fixas."""
    pares = dict(p.split("=", 1) for p in filtros.split(";") if "=" in p)
    return await economia.eurostat(dataset, pares, ultimos_periodos, pais)


# ------------------------------------------------------------ Combustíveis
@mcp.tool(annotations=LEITURA)
async def combustiveis_mais_baratos(combustivel: str = "gasoleo", distrito: str | None = None,
                                   municipio: str | None = None, marca: str | None = None,
                                   limite: int = 10) -> dict:
    """Postos de combustível mais baratos em Portugal continental, com preço, morada e data da
    última atualização (DGEG). Combustíveis: gasoleo, gasoleo especial, gasolina 95,
    gasolina 98, gpl, biodiesel. Filtre por distrito, município (com distrito) e marca."""
    return await mobilidade.combustiveis_mais_baratos(combustivel, distrito, municipio, marca, limite)


# ---------------------------------------------------------------- Incêndios
@mcp.tool(annotations=LEITURA)
async def incendios_ativos(distrito: str | None = None, concelho: str | None = None,
                           so_incendios: bool = True) -> dict:
    """Incêndios e ocorrências de proteção civil ativos agora, com meios no terreno.
    Filtre por distrito ou concelho. Fonte: Fogos.pt (dados da ANEPC)."""
    return await mobilidade.incendios_ativos(distrito, concelho, so_incendios)


# ------------------------------------------------------------- Transportes
@mcp.tool(annotations=LEITURA)
async def transportes_paragens(nome: str, limite: int = 15) -> dict:
    """Procura paragens da Carris Metropolitana (autocarros da Área Metropolitana de Lisboa,
    fora do concelho de Lisboa) pelo nome da rua ou local. Devolve o ID da paragem e as linhas."""
    return await mobilidade.paragens(nome, limite)


@mcp.tool(annotations=LEITURA)
async def transportes_proximas_partidas(paragem_id: str, limite: int = 10) -> dict:
    """Próximos autocarros numa paragem da Carris Metropolitana, em tempo real quando disponível
    (ID obtido em transportes_paragens)."""
    return await mobilidade.proximas_partidas(paragem_id, limite)


@mcp.tool(annotations=LEITURA)
async def transportes_alertas(linha: str | None = None) -> dict:
    """Alertas de serviço da Carris Metropolitana (alterações de horário, desvios, perturbações).
    Opcionalmente filtra por número de linha (ex.: '3011')."""
    return await mobilidade.alertas_transportes(linha)


# ------------------------------------------------------------------- SNS
@mcp.tool(annotations=LEITURA)
async def sns_urgencias(instituicao: str | None = None, meses: int = 3) -> dict:
    """Atendimentos mensais nas urgências hospitalares do SNS (geral, pediátrica, obstétrica,
    psiquiátrica). Sem instituição, devolve todos os hospitais no último mês disponível."""
    return await sns.urgencias(instituicao, meses)


@mcp.tool(annotations=LEITURA)
async def sns_pesquisar_dados(termo: str, limite: int = 15) -> dict:
    """Pesquisa conjuntos de dados no Portal da Transparência do SNS (consultas, cirurgias,
    medicamentos, profissionais, listas de espera…). Devolve o ID e os campos de cada um."""
    return await sns.pesquisar(termo, limite)


@mcp.tool(annotations=LEITURA)
async def sns_dados(conjunto: str, filtro: str | None = None, ordenar: str | None = None,
                    limite: int = 20) -> dict:
    """Lê registos de um conjunto do Portal da Transparência do SNS (ID de sns_pesquisar_dados).
    'filtro' usa ODSQL (ex.: 'tempo >= "2026-01"' ou 'search(instituicao, "Coimbra")');
    'ordenar' ex.: 'tempo desc'."""
    return await sns.registos(conjunto, filtro, ordenar, limite)


# ---------------------------------------------------------------- Prompts
@mcp.prompt(title="Qualificar lead")
def qualificar_lead(nome: str, telefone: str, codigo_postal: str = "", nif: str = "") -> str:
    """Valida os dados de contacto de um lead português e resume o que se sabe sobre ele."""
    return (
        f"Qualifica este lead: nome '{nome}', telefone '{telefone}'"
        + (f", código postal '{codigo_postal}'" if codigo_postal else "")
        + (f", NIF '{nif}'" if nif else "")
        + ". Usa validar_telefone (diz se tem WhatsApp), codigo_postal (concelho e distrito) e, "
        "se houver NIF, validar_nif e validar_iva_europeu. Termina com uma tabela: campo, válido "
        "sim/não, observação, e uma recomendação de próximo passo para o comercial."
    )


@mcp.prompt(title="Ficha de município")
def ficha_municipio(municipio: str) -> str:
    """Resumo de um concelho: dados gerais, tempo e avisos do distrito."""
    return (
        f"Faz uma ficha do município de {municipio}: usa a ferramenta municipio (população, "
        "freguesias, contactos da câmara) e previsao_tempo / avisos_meteorologicos para a capital "
        "de distrito correspondente. Apresenta em secções curtas e cita as fontes."
    )


@mcp.prompt(title="Prazo de entrega")
def prazo_entrega(dias_uteis: int, data_inicio: str = "") -> str:
    """Calcula uma data de entrega em dias úteis, saltando fins de semana e feriados."""
    inicio = data_inicio or "hoje"
    return (
        f"Calcula a data de entrega a {dias_uteis} dias úteis a partir de {inicio} com "
        "somar_dias_uteis. Indica os feriados nacionais que ficaram pelo caminho (feriados_nacionais) "
        "e lembra que feriados municipais podem atrasar a entrega."
    )


@mcp.prompt(title="Simulação de crédito habitação")
def simulacao_credito(montante: float, anos: int, spread: float = 1.0) -> str:
    """Prepara uma simulação de prestação de crédito habitação com a Euribor atual."""
    return (
        f"Simula um crédito habitação de {montante:.0f} € a {anos} anos com spread de {spread}%. "
        "Obtém a Euribor a 6 e 12 meses (euribor) e a TAEG média de novos contratos em Portugal "
        "(taxas_juro_portugal, indicador taeg_habitacao). Calcula a prestação mensal pelo método "
        "francês para cada Euribor e compara com a TAEG média. Avisa que é uma estimativa."
    )


@mcp.prompt(title="Atividade parlamentar sobre um tema")
def tema_parlamento(tema: str) -> str:
    """Resume o que o Parlamento tem feito sobre um tema: iniciativas e votações recentes."""
    return (
        f"Pesquisa no Parlamento as iniciativas e votações sobre '{tema}' "
        "(parlamento_iniciativas e parlamento_votacoes). Resume as 5 mais recentes, quem as "
        "propôs, o resultado e como votou cada partido (parlamento_votacao). Mantém um tom neutro "
        "e factual, sem opinião sobre partidos."
    )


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
