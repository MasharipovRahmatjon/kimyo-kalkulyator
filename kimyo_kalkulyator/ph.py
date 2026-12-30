"""Suvli eritmalarning pH qiymati (25 °C, Kw = 1·10⁻¹⁴).

Hisob aniq tenglamalar bilan bajariladi: suvning öz ionlaniši ham hisobga
olinadi, şuning uçun juda suyultirilgan eritmalarda ham pH töğri çiqadi
(masalan, 1·10⁻⁸ M HCl uçun pH ≈ 6,98, 8 emas).
"""

import math

from .errors import ChemError, require_positive

KW = 1e-14


def _k_from(k=None, pk=None, name="K"):
    if (k is None) == (pk is None):
        raise ChemError(f"{name} yoki p{name} dan faqat bittasini kiriting.")
    if pk is not None:
        return 10 ** (-float(pk))
    return require_positive(k, name)


def ph_from_h(h):
    """pH = −lg[H⁺]."""
    return -math.log10(require_positive(h, "[H⁺]"))


def h_from_ph(ph):
    """[H⁺] = 10^(−pH), mol/L."""
    return 10 ** (-float(ph))


def poh(ph):
    """pOH = 14 − pH."""
    return 14 - float(ph)


def strong_acid_ph(concentration, protons=1):
    """Kuçli kislota (HCl, HNO₃, H₂SO₄ ni töla dissotsilangan deb) pH."""
    ca = require_positive(concentration, "Konsentratsiya") * require_positive(protons, "H⁺ soni")
    h = (ca + math.sqrt(ca * ca + 4 * KW)) / 2
    return ph_from_h(h)


def strong_base_ph(concentration, hydroxides=1):
    """Kuçli asos (NaOH, KOH, Ba(OH)₂) pH."""
    cb = require_positive(concentration, "Konsentratsiya") * require_positive(hydroxides, "OH⁻ soni")
    oh = (cb + math.sqrt(cb * cb + 4 * KW)) / 2
    return 14 - ph_from_h(oh)


def _solve_weak(c, k):
    """x³ + K·x² − (K·c + Kw)·x − K·Kw = 0 tenglamaning musbat ildizi.

    Bu kuçsiz bir negizli kislota uçun zaryad balansidan kelib çiqadi
    (x = [H⁺]); kuçsiz asos uçun x = [OH⁻], K = Kb.
    """
    def f(x):
        return x ** 3 + k * x ** 2 - (k * c + KW) * x - k * KW

    lo, hi = 0.0, max(c, 1e-7) + 1e-7
    while f(hi) < 0:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def weak_acid(concentration, ka=None, pka=None):
    """Kuçsiz bir negizli kislota (CH₃COOH, HF, HCN …).

    Qaytaradi: ``{"ph": pH, "alpha": dissotsilaniş darajasi, "h": [H⁺]}``.
    """
    c = require_positive(concentration, "Konsentratsiya")
    k = _k_from(ka, pka, "Ka")
    h = _solve_weak(c, k)
    a_minus = c * k / (k + h)
    return {"ph": ph_from_h(h), "alpha": a_minus / c, "h": h}


def weak_base(concentration, kb=None, pkb=None):
    """Kuçsiz bir negizli asos (NH₃, piridin, anilin …).

    Qaytaradi: ``{"ph": pH, "alpha": ionlaniş darajasi, "oh": [OH⁻]}``.
    """
    c = require_positive(concentration, "Konsentratsiya")
    k = _k_from(kb, pkb, "Kb")
    oh = _solve_weak(c, k)
    bh = c * k / (k + oh)
    return {"ph": 14 - ph_from_h(oh), "alpha": bh / c, "oh": oh}
