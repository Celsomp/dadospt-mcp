"""Feriados nacionais de Portugal e dias úteis, calculados localmente (sem rede).

Inclui os feriados obrigatórios do Código do Trabalho (art. 234.º) e, opcionalmente,
o Carnaval (facultativo). Feriados municipais variam por concelho e não estão incluídos.
"""

from __future__ import annotations

from datetime import date, timedelta


def pascoa(ano: int) -> date:
    """Domingo de Páscoa (algoritmo de Meeus/Jones/Butcher, calendário gregoriano)."""
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes, dia = divmod(h + l - 7 * m + 114, 31)
    return date(ano, mes, dia + 1)


def feriados(ano: int, incluir_carnaval: bool = False) -> list[dict]:
    p = pascoa(ano)
    lista = [
        (date(ano, 1, 1), "Ano Novo"),
        (p - timedelta(days=2), "Sexta-feira Santa"),
        (p, "Páscoa"),
        (date(ano, 4, 25), "Dia da Liberdade"),
        (date(ano, 5, 1), "Dia do Trabalhador"),
        (p + timedelta(days=60), "Corpo de Deus"),
        (date(ano, 6, 10), "Dia de Portugal, de Camões e das Comunidades Portuguesas"),
        (date(ano, 8, 15), "Assunção de Nossa Senhora"),
        (date(ano, 10, 5), "Implantação da República"),
        (date(ano, 11, 1), "Dia de Todos-os-Santos"),
        (date(ano, 12, 1), "Restauração da Independência"),
        (date(ano, 12, 8), "Imaculada Conceição"),
        (date(ano, 12, 25), "Natal"),
    ]
    resultado = [{"data": d.isoformat(), "nome": n, "obrigatorio": True} for d, n in lista]
    if incluir_carnaval:
        carnaval = p - timedelta(days=47)
        resultado.append({"data": carnaval.isoformat(), "nome": "Carnaval", "obrigatorio": False})
    return sorted(resultado, key=lambda x: x["data"])


def e_feriado(dia: date) -> dict | None:
    for f in feriados(dia.year):
        if f["data"] == dia.isoformat():
            return f
    return None


def e_dia_util(dia: date) -> bool:
    return dia.weekday() < 5 and e_feriado(dia) is None


def somar_dias_uteis(inicio: date, dias: int) -> date:
    """Avança (ou recua, se negativo) N dias úteis a partir de uma data."""
    passo = 1 if dias >= 0 else -1
    atual, restantes = inicio, abs(dias)
    while restantes:
        atual += timedelta(days=passo)
        if e_dia_util(atual):
            restantes -= 1
    return atual
