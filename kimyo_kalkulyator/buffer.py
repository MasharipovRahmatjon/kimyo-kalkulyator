"""Bufer eritmalar: Henderson–Hasselbalx tenglamasi.

pH = pKa + lg( n(A⁻) / n(HA) )

Tenglama ikkala komponent ham yetarliça (taxminan 0,01 M dan yuqori)
va nisbat 0,1…10 oraliğida bölganda yaxşi işlaydi.
"""

import math

from .errors import ChemError, require_positive


def buffer_ph(pka, base, acid):
    """Kislotali bufer pH (masalan, CH₃COOH / CH₃COONa).

    ``base`` va ``acid`` — tuz (A⁻) va kislota (HA) miqdori: mol yoki mol/L,
    ikkalasi bir xil birlikda.
    """
    return float(pka) + math.log10(require_positive(base, "Tuz (A⁻)") / require_positive(acid, "Kislota (HA)"))


def basic_buffer_ph(pkb, base, salt):
    """Asosli bufer pH (masalan, NH₃ / NH₄Cl): pH = 14 − pKb − lg(tuz/asos)."""
    return 14 - float(pkb) - math.log10(require_positive(salt, "Tuz (BH⁺)") / require_positive(base, "Asos (B)"))


def buffer_ratio(pka, ph):
    """Kerakli pH uçun n(A⁻)/n(HA) nisbati."""
    return 10 ** (float(ph) - float(pka))


def prepare_buffer(pka, ph, total_concentration, volume_l, acid_molar_mass=None, salt_molar_mass=None):
    """Bufer tayyorlaş: umumiy konsentratsiya va hajm böyiça har bir komponent miqdori.

    Qaytaradi: mol (va molyar massalar berilsa, gramm) qiymatlari.
    """
    ratio = buffer_ratio(pka, ph)
    c = require_positive(total_concentration, "Umumiy konsentratsiya")
    v = require_positive(volume_l, "Hajm")
    n_total = c * v
    n_acid = n_total / (1 + ratio)
    n_salt = n_total - n_acid
    result = {"ratio": ratio, "acid_mol": n_acid, "salt_mol": n_salt}
    if acid_molar_mass is not None:
        result["acid_g"] = n_acid * require_positive(acid_molar_mass, "Kislota molyar massasi")
    if salt_molar_mass is not None:
        result["salt_g"] = n_salt * require_positive(salt_molar_mass, "Tuz molyar massasi")
    if abs(float(ph) - float(pka)) > 1:
        result["warning"] = "pH pKa ± 1 oraliğidan taşqarida: bufer siğimi kiçik böladi."
    return result


def buffer_after_addition(pka, acid_mol, base_mol, strong_acid_mol=0.0, strong_base_mol=0.0):
    """Buferga kuçli kislota yoki kuçli asos qöşilgandan keyingi pH.

    HA + OH⁻ → A⁻ + H₂O;  A⁻ + H⁺ → HA. Barça miqdorlar molda.
    """
    ha = require_positive(acid_mol, "Kislota (HA)")
    a = require_positive(base_mol, "Tuz (A⁻)")
    sa = float(strong_acid_mol)
    sb = float(strong_base_mol)
    if sa < 0 or sb < 0:
        raise ChemError("Qöşilgan miqdor manfiy böla olmaydi.")
    ha_new = ha + sa - sb
    a_new = a - sa + sb
    if ha_new <= 0 or a_new <= 0:
        raise ChemError("Qöşilgan kislota yoki asos bufer siğimidan oşib ketdi: bufer buzildi.")
    return {"ph": float(pka) + math.log10(a_new / ha_new), "acid_mol": ha_new, "salt_mol": a_new}
