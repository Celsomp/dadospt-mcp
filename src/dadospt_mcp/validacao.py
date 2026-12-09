"""Validações offline: NIF, IBAN português, telefone e código postal.

Não fazem pedidos à rede — funcionam sempre, mesmo sem internet.
"""

from __future__ import annotations

import re

# Prefixos de NIF/NIPC e respetivo tipo de entidade (Autoridade Tributária).
_PREFIXOS_NIF: dict[str, str] = {
    "1": "Pessoa singular",
    "2": "Pessoa singular",
    "3": "Pessoa singular",
    "45": "Pessoa singular não residente",
    "5": "Pessoa coletiva (empresa)",
    "6": "Administração pública",
    "70": "Herança indivisa",
    "71": "Pessoa coletiva não residente",
    "72": "Fundo de investimento",
    "74": "Herança indivisa",
    "75": "Herança indivisa",
    "77": "Atribuição oficiosa de NIF",
    "78": "Atribuição oficiosa a não residentes",
    "79": "Regime excecional",
    "8": "Empresário em nome individual (extinto)",
    "90": "Condomínio / sociedade irregular",
    "91": "Condomínio / sociedade irregular",
    "98": "Não residente sem estabelecimento estável",
    "99": "Sociedade civil sem personalidade jurídica",
}


def _limpar(valor: str) -> str:
    return re.sub(r"[\s.\-]", "", valor or "").upper()


def validar_nif(nif: str) -> dict:
    """Valida um NIF/NIPC português (9 dígitos, dígito de controlo módulo 11)."""
    n = _limpar(nif)
    if n.startswith("PT"):
        n = n[2:]
    if not re.fullmatch(r"\d{9}", n):
        return {"nif": n, "valido": False, "motivo": "O NIF tem de ter exatamente 9 dígitos."}

    tipo = _PREFIXOS_NIF.get(n[:2]) or _PREFIXOS_NIF.get(n[0])
    if tipo is None:
        return {"nif": n, "valido": False, "motivo": f"Prefixo '{n[0]}' não é usado pela AT."}

    soma = sum(int(d) * (9 - i) for i, d in enumerate(n[:8]))
    resto = soma % 11
    controlo = 0 if resto < 2 else 11 - resto
    if controlo != int(n[8]):
        return {"nif": n, "valido": False, "tipo": tipo, "motivo": "Dígito de controlo inválido."}
    return {"nif": n, "valido": True, "tipo": tipo}


def validar_iban(iban: str) -> dict:
    """Valida um IBAN (qualquer país, módulo 97). Para PT indica o código do banco."""
    i = _limpar(iban)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", i):
        return {"iban": i, "valido": False, "motivo": "Formato de IBAN inválido."}
    if i.startswith("PT") and len(i) != 25:
        return {"iban": i, "valido": False, "motivo": "Um IBAN português tem 25 caracteres."}
    rearranjado = i[4:] + i[:4]
    numerico = "".join(str(int(c, 36)) for c in rearranjado)
    if int(numerico) % 97 != 1:
        return {"iban": i, "valido": False, "motivo": "Dígitos de controlo inválidos."}
    resultado = {"iban": i, "valido": True, "pais": i[:2]}
    if i.startswith("PT"):
        resultado["codigo_banco"] = i[4:8]
    return resultado


def validar_telefone(numero: str) -> dict:
    """Valida e normaliza um número de telefone português (formato E.164)."""
    n = re.sub(r"[^\d+]", "", numero or "")
    if n.startswith("+351"):
        n = n[4:]
    elif n.startswith("00351"):
        n = n[5:]
    elif n.startswith("351") and len(n) == 12:
        n = n[3:]
    if not re.fullmatch(r"\d{9}", n):
        return {"numero": numero, "valido": False, "motivo": "Um número português tem 9 dígitos."}
    if n[:2] in {"91", "92", "93", "96"}:
        tipo = "Telemóvel"
    elif n[0] == "2":
        tipo = "Fixo"
    elif n[:3] in {"800", "808", "707", "708", "760", "761", "762"}:
        tipo = "Número de serviço (verde/azul/valor acrescentado)"
    elif n[:2] == "30":
        tipo = "VoIP"
    else:
        return {"numero": numero, "valido": False, "motivo": f"Prefixo '{n[:2]}' não reconhecido."}
    return {
        "numero": numero,
        "valido": True,
        "tipo": tipo,
        "e164": f"+351{n}",
        "whatsapp": f"351{n}",
        "pode_ter_whatsapp": tipo == "Telemóvel",
    }


def formatar_codigo_postal(codigo: str) -> str | None:
    """Devolve o código postal no formato 0000-000, ou None se inválido."""
    d = re.sub(r"\D", "", codigo or "")
    if len(d) != 7 or d[0] == "0":
        return None
    return f"{d[:4]}-{d[4:]}"
