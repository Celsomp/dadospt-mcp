from datetime import date

from dadospt_mcp import feriados as fer
from dadospt_mcp import validacao as val


def test_nif_valido():
    r = val.validar_nif("123 456 789")
    assert r["valido"] and r["tipo"] == "Pessoa singular"


def test_nif_com_prefixo_pt():
    assert val.validar_nif("PT123456789")["valido"]


def test_nif_controlo_errado():
    assert not val.validar_nif("123456780")["valido"]


def test_nif_tamanho():
    assert not val.validar_nif("12345")["valido"]


def test_nif_prefixo_invalido():
    assert not val.validar_nif("400000000")["valido"]


def test_iban_pt():
    r = val.validar_iban("PT50 0002 0123 1234 5678 9015 4")
    assert r["valido"] and r["codigo_banco"] == "0002"


def test_iban_errado():
    assert not val.validar_iban("PT50000201231234567890155")["valido"]


def test_telefone_telemovel():
    r = val.validar_telefone("+351 912 345 678")
    assert r["valido"] and r["tipo"] == "Telemóvel" and r["whatsapp"] == "351912345678"


def test_telefone_fixo():
    r = val.validar_telefone("21 234 5678")
    assert r["valido"] and r["tipo"] == "Fixo" and not r["pode_ter_whatsapp"]


def test_telefone_invalido():
    assert not val.validar_telefone("12345")["valido"]


def test_codigo_postal():
    assert val.formatar_codigo_postal("3730901") == "3730-901"
    assert val.formatar_codigo_postal("0123-456") is None


def test_pascoa():
    assert fer.pascoa(2025) == date(2025, 4, 20)
    assert fer.pascoa(2026) == date(2026, 4, 5)
    assert fer.pascoa(2027) == date(2027, 3, 28)


def test_feriados_2026():
    lista = fer.feriados(2026)
    datas = {f["data"]: f["nome"] for f in lista}
    assert len(lista) == 13
    assert datas["2026-04-03"] == "Sexta-feira Santa"
    assert datas["2026-06-04"] == "Corpo de Deus"
    assert "2026-02-17" not in datas  # Carnaval só se pedido
    assert any(f["nome"] == "Carnaval" for f in fer.feriados(2026, incluir_carnaval=True))


def test_dias_uteis():
    # Sexta 4 dez 2026 + 1 dia útil -> segunda 7 (8 dez é feriado, por isso +2 -> 9)
    assert fer.somar_dias_uteis(date(2026, 12, 4), 1) == date(2026, 12, 7)
    assert fer.somar_dias_uteis(date(2026, 12, 4), 2) == date(2026, 12, 9)
    assert fer.somar_dias_uteis(date(2026, 12, 9), -2) == date(2026, 12, 4)
    assert not fer.e_dia_util(date(2026, 12, 25))
