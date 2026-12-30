"""Eritmalar: molyar va normal konsentratsiya, massa uluşi, molyallik,
suyultiriş va aralaştiriş.

Birliklar: massa — g, hajm — L (CLI va veb sahifada mL), molyar massa — g/mol,
ziçlik — g/mL.
"""

from .errors import ChemError, require_fraction, require_positive
from .formula import molar_mass as _molar_mass


def _mass_of(formula=None, molar_mass=None):
    if molar_mass is not None:
        return require_positive(molar_mass, "Molyar massa")
    if formula:
        return _molar_mass(formula)
    raise ChemError("Formula yoki molyar massa berilişi kerak.")


def moles(mass_g, formula=None, molar_mass=None):
    """Modda miqdori n = m / M, mol."""
    return require_positive(mass_g, "Massa") / _mass_of(formula, molar_mass)


def molarity(mass_g, volume_l, formula=None, molar_mass=None):
    """Molyar konsentratsiya c = m / (M·V), mol/L."""
    return moles(mass_g, formula, molar_mass) / require_positive(volume_l, "Hajm")


def mass_for_molarity(molarity_mol_l, volume_l, formula=None, molar_mass=None):
    """Berilgan molyar eritmani tayyorlaş uçun kerakli modda massasi, g."""
    c = require_positive(molarity_mol_l, "Molyar konsentratsiya")
    v = require_positive(volume_l, "Hajm")
    return c * v * _mass_of(formula, molar_mass)


def normality(mass_g, volume_l, equivalence, formula=None, molar_mass=None):
    """Normal (ekvivalent) konsentratsiya Cn = z·c, mol-ekv/L.

    ``equivalence`` (z) — ekvivalentlik soni: kislota uçun almaşinadigan H⁺
    soni, asos uçun OH⁻ soni, tuz uçun metall valentligi × atomlar soni.
    """
    z = require_positive(equivalence, "Ekvivalentlik soni (z)")
    return molarity(mass_g, volume_l, formula, molar_mass) * z


def mass_for_normality(normality_n, volume_l, equivalence, formula=None, molar_mass=None):
    """Berilgan normal eritma uçun kerakli modda massasi, g: m = Cn·V·M/z."""
    z = require_positive(equivalence, "Ekvivalentlik soni (z)")
    cn = require_positive(normality_n, "Normal konsentratsiya")
    return cn / z * require_positive(volume_l, "Hajm") * _mass_of(formula, molar_mass)


def mass_fraction(solute_g, solution_g):
    """Massa uluşi ω = m(modda) / m(eritma), 0…1 oraliğida."""
    m1 = require_positive(solute_g, "Modda massasi")
    m2 = require_positive(solution_g, "Eritma massasi")
    if m1 > m2:
        raise ChemError("Modda massasi eritma massasidan katta böla olmaydi.")
    return m1 / m2


def mass_for_fraction(fraction, solution_g):
    """ω uluşli m(eritma) gramm eritma uçun modda va suv massasi, g."""
    w = require_fraction(fraction, "Massa uluşi")
    m = require_positive(solution_g, "Eritma massasi")
    return {"solute": w * m, "water": (1 - w) * m}


def molality(mass_g, solvent_kg, formula=None, molar_mass=None):
    """Molyal konsentratsiya b = n / m(erituvçi), mol/kg."""
    return moles(mass_g, formula, molar_mass) / require_positive(solvent_kg, "Erituvçi massasi")


def fraction_to_molarity(fraction, density_g_ml, formula=None, molar_mass=None):
    """Massa uluşidan molyar konsentratsiyaga: c = 1000·ρ·ω / M."""
    w = require_fraction(fraction, "Massa uluşi")
    rho = require_positive(density_g_ml, "Ziçlik")
    return 1000 * rho * w / _mass_of(formula, molar_mass)


def molarity_to_fraction(molarity_mol_l, density_g_ml, formula=None, molar_mass=None):
    """Molyar konsentratsiyadan massa uluşiga: ω = c·M / (1000·ρ)."""
    c = require_positive(molarity_mol_l, "Molyar konsentratsiya")
    rho = require_positive(density_g_ml, "Ziçlik")
    w = c * _mass_of(formula, molar_mass) / (1000 * rho)
    if w > 1:
        raise ChemError("Bu konsentratsiya va ziçlik bilan massa uluşi 1 dan oşib ketadi.")
    return w


def dilution(c1=None, v1=None, c2=None, v2=None):
    """Suyultiriş qonuni c₁·V₁ = c₂·V₂.

    Törtta qiymatdan aniq bittasini ``None`` qoldiring, u hisoblanadi.
    Konsentratsiya va hajm birliklari ikki tomonda bir xil bölsa bas.
    """
    values = {"c1": c1, "v1": v1, "c2": c2, "v2": v2}
    missing = [k for k, v in values.items() if v is None]
    if len(missing) != 1:
        raise ChemError("Törtta qiymatdan aniq bittasini böş qoldiring.")
    names = {"c1": "c₁", "v1": "V₁", "c2": "c₂", "v2": "V₂"}
    for k, v in values.items():
        if v is not None:
            values[k] = require_positive(v, names[k])
    key = missing[0]
    if key == "c1":
        result = values["c2"] * values["v2"] / values["v1"]
    elif key == "v1":
        result = values["c2"] * values["v2"] / values["c1"]
    elif key == "c2":
        result = values["c1"] * values["v1"] / values["v2"]
    else:
        result = values["c1"] * values["v1"] / values["c2"]
    values[key] = result
    if values["c2"] > values["c1"]:
        raise ChemError("Suyultirişda c₂ boşlanğiç c₁ dan katta böla olmaydi.")
    return result


def mix_fraction(mass1_g, fraction1, mass2_g, fraction2):
    """Ikki eritma aralaşmasining massa uluşi: ω = (m₁ω₁ + m₂ω₂)/(m₁ + m₂)."""
    m1 = require_positive(mass1_g, "1-eritma massasi")
    m2 = require_positive(mass2_g, "2-eritma massasi")
    w1 = require_fraction(fraction1, "1-eritma uluşi")
    w2 = require_fraction(fraction2, "2-eritma uluşi")
    return (m1 * w1 + m2 * w2) / (m1 + m2)


def mixing_ratio(fraction1, fraction2, target, total_g=None):
    """Aralaştiriş qoidasi («xoç» yoki «konvert» usuli).

    ω₁ va ω₂ uluşli eritmalardan ω uluşli eritma olis uçun massa nisbati
    m₁ : m₂ = (ω − ω₂) : (ω₁ − ω). Suv uçun uluş 0 deb olinadi.
    ``total_g`` berilsa, har bir eritmaning massasi ham qaytariladi.
    """
    w1 = require_fraction(fraction1, "1-eritma uluşi")
    w2 = require_fraction(fraction2, "2-eritma uluşi")
    w = require_fraction(target, "Kerakli uluş")
    lo, hi = min(w1, w2), max(w1, w2)
    if w1 == w2 or not lo < w < hi:
        raise ChemError("Kerakli uluş ikki eritma uluşlari oraliğida bölişi kerak.")
    part1 = (w - w2) / (w1 - w)
    result = {"ratio": part1}
    if total_g is not None:
        total = require_positive(total_g, "Umumiy massa")
        m1 = total * part1 / (1 + part1)
        result["m1"] = m1
        result["m2"] = total - m1
    return result
