"""Titrlaş: ekvivalentlar qonuni va kuçli kislota – kuçli asos titrlaş egri çiziği."""

import math

from .errors import ChemError, require_positive
from .ph import KW, ph_from_h


def equivalence(n1=None, v1=None, n2=None, v2=None):
    """Ekvivalentlar qonuni N₁·V₁ = N₂·V₂ (normal konsentratsiyalar).

    Törtta qiymatdan bittasini ``None`` qoldiring. Hajmlar bir xil birlikda.
    """
    values = {"n1": n1, "v1": v1, "n2": n2, "v2": v2}
    missing = [k for k, v in values.items() if v is None]
    if len(missing) != 1:
        raise ChemError("Törtta qiymatdan aniq bittasini böş qoldiring.")
    names = {"n1": "N₁", "v1": "V₁", "n2": "N₂", "v2": "V₂"}
    for k, v in values.items():
        if v is not None:
            values[k] = require_positive(v, names[k])
    key = missing[0]
    other = {"n1": ("n2", "v2", "v1"), "v1": ("n2", "v2", "n1"),
             "n2": ("n1", "v1", "v2"), "v2": ("n1", "v1", "n2")}[key]
    return values[other[0]] * values[other[1]] / values[other[2]]


def strong_titration_ph(acid_conc, acid_ml, base_conc, base_ml):
    """Kuçli bir negizli kislotani kuçli asos bilan titrlaşdagi pH.

    ``base_ml`` — qöşilgan titrant (asos) hajmi, mL. 0 bölişi mumkin.
    """
    ca = require_positive(acid_conc, "Kislota konsentratsiyasi")
    va = require_positive(acid_ml, "Kislota hajmi")
    cb = require_positive(base_conc, "Asos konsentratsiyasi")
    vb = float(base_ml)
    if vb < 0:
        raise ChemError("Qöşilgan asos hajmi manfiy böla olmaydi.")
    excess = (ca * va - cb * vb) / (va + vb)  # mol/L, musbat — kislota ortiqça
    h = (excess + math.sqrt(excess * excess + 4 * KW)) / 2
    return ph_from_h(h)


def equivalence_volume(acid_conc, acid_ml, base_conc):
    """Ekvivalentlik nuqtasigaça kerak bölgan titrant hajmi, mL."""
    return require_positive(acid_conc, "Kislota konsentratsiyasi") * require_positive(acid_ml, "Kislota hajmi") \
        / require_positive(base_conc, "Asos konsentratsiyasi")


def titration_curve(acid_conc, acid_ml, base_conc, max_ml=None, step_ml=1.0):
    """Titrlaş egri çiziği nuqtalari: [(V asos, pH), ...]."""
    veq = equivalence_volume(acid_conc, acid_ml, base_conc)
    end = float(max_ml) if max_ml is not None else 2 * veq
    step = require_positive(step_ml, "Qadam")
    points = []
    v = 0.0
    while v <= end + 1e-9:
        points.append((round(v, 6), strong_titration_ph(acid_conc, acid_ml, base_conc, v)))
        v += step
    return points
