"""Kimyoviy formula böyiça molyar massa va element tarkibi."""

import re

from .elements import ATOMIC_MASSES
from .errors import ChemError

_HYDRATE_SEPARATORS = "·•∙*"
_OPEN = {"(": ")", "[": "]", "{": "}"}
_TOKEN = re.compile(r"([A-Z][a-z]?)|(\d+)|([\(\[\{])|([\)\]\}])|(\s+)|(.)")


def _parse_part(text):
    """Formulaning bir qismini (gidrat ajratgiçisiz) tahlil qiladi."""
    stack = [({}, None)]
    pos = 0
    tokens = list(_TOKEN.finditer(text))
    i = 0

    def read_count(j):
        if j < len(tokens) and tokens[j].group(2):
            num = float(tokens[j].group(2))
            if num <= 0:
                raise ChemError(f"Indeks musbat bölişi kerak: '{tokens[j].group(2)}'.")
            return num, j + 1
        return 1.0, j

    while i < len(tokens):
        m = tokens[i]
        element, number, opening, closing, space, other = m.groups()
        if space:
            i += 1
        elif element:
            if element not in ATOMIC_MASSES:
                raise ChemError(f"Noma'lum element: '{element}'. Katta va kiçik harflarni tekşiring.")
            count, i = read_count(i + 1)
            current = stack[-1][0]
            current[element] = current.get(element, 0) + count
        elif opening:
            stack.append(({}, _OPEN[opening]))
            i += 1
        elif closing:
            if len(stack) == 1 or stack[-1][1] != closing:
                raise ChemError(f"Qavslar mos emas: '{closing}' ortiqça yoki notöğri.")
            group, _ = stack.pop()
            if not group:
                raise ChemError("Böş qavs topildi.")
            count, i = read_count(i + 1)
            current = stack[-1][0]
            for el, n in group.items():
                current[el] = current.get(el, 0) + n * count
        elif number:
            raise ChemError(f"Kutilmagan son: '{number}'. Son element yoki qavsdan keyin yoziladi.")
        else:
            raise ChemError(f"Notöğri belgi: '{other}'.")
    if len(stack) != 1:
        raise ChemError("Qavs yopilmagan.")
    return stack[0][0]


def composition(formula):
    """Formuladagi har bir element atomlari sonini qaytaradi.

    Gidratlar ham qabul qilinadi: ``CuSO4·5H2O`` yoki ``CuSO4*5H2O``.

    >>> composition("Ca(OH)2")
    {'Ca': 1.0, 'O': 2.0, 'H': 2.0}
    """
    if not isinstance(formula, str) or not formula.strip():
        raise ChemError("Formula kiritilmagan.")
    text = formula.strip()
    for sep in _HYDRATE_SEPARATORS:
        text = text.replace(sep, "|")
    total = {}
    pending = text.split("|")
    while pending:
        part = pending.pop(0).strip()
        if not part:
            raise ChemError("Gidrat ajratgiçidan oldin yoki keyin formula yöq.")
        # Boşidagi koeffitsiyent: 5H2O, 0.5H2O
        m = re.match(r"^(\d+(?:\.\d+)?)\s*(?=[A-Z\(\[\{])", part)
        coef = 1.0
        if m:
            coef = float(m.group(1))
            part = part[m.end():]
        # Nuqta ham gidrat ajratgiçi: CuSO4.5H2O
        if "." in part:
            part, rest = part.split(".", 1)
            pending.insert(0, rest)
            if not part.strip():
                raise ChemError("Gidrat ajratgiçidan oldin formula yöq.")
        for el, n in _parse_part(part).items():
            total[el] = total.get(el, 0) + n * coef
    if not total:
        raise ChemError("Formulada element topilmadi.")
    return total


def molar_mass(formula):
    """Molyar massa, g/mol.

    >>> round(molar_mass("H2SO4"), 2)
    98.07
    """
    return sum(ATOMIC_MASSES[el] * n for el, n in composition(formula).items())


def mass_percent(formula):
    """Har bir elementning massa uluşi, foizda."""
    comp = composition(formula)
    total = sum(ATOMIC_MASSES[el] * n for el, n in comp.items())
    return {el: ATOMIC_MASSES[el] * n / total * 100 for el, n in comp.items()}
