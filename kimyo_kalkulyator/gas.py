"""Ideal gaz holat tenglamasi pV = nRT (Mendeleyev–Klapeyron)."""

from .errors import ChemError, require_positive

R = 8.314462618  # J/(mol·K) = kPa·L/(mol·K)
MOLAR_VOLUME_STP = 22.414  # L/mol, normal şaroit (0 °C, 101,325 kPa)


def ideal_gas(pressure_kpa=None, volume_l=None, moles=None, temperature_k=None):
    """Törtta kattalikdan bittasini ``None`` qoldiring, u hisoblanadi.

    Birliklar: bosim — kPa, hajm — L, miqdor — mol, harorat — K.
    """
    values = {"p": pressure_kpa, "v": volume_l, "n": moles, "t": temperature_k}
    missing = [k for k, v in values.items() if v is None]
    if len(missing) != 1:
        raise ChemError("p, V, n, T dan aniq bittasini böş qoldiring.")
    names = {"p": "Bosim", "v": "Hajm", "n": "Modda miqdori", "t": "Harorat (K)"}
    for k, v in values.items():
        if v is not None:
            values[k] = require_positive(v, names[k])
    p, v, n, t = values["p"], values["v"], values["n"], values["t"]
    key = missing[0]
    if key == "p":
        return n * R * t / v
    if key == "v":
        return n * R * t / p
    if key == "n":
        return p * v / (R * t)
    return p * v / (n * R)


def celsius_to_kelvin(t_c):
    """°C → K."""
    t = float(t_c) + 273.15
    if t <= 0:
        raise ChemError("Harorat absolyut noldan past böla olmaydi.")
    return t


def stp_volume(moles):
    """Normal şaroitda gaz hajmi V = n · 22,4 L/mol."""
    return require_positive(moles, "Modda miqdori") * MOLAR_VOLUME_STP


def gas_density_molar_mass(density_g_l, pressure_kpa=101.325, temperature_k=273.15):
    """Gaz ziçligidan molyar massa: M = ρRT/p, g/mol."""
    rho = require_positive(density_g_l, "Ziçlik")
    return rho * R * require_positive(temperature_k, "Harorat") / require_positive(pressure_kpa, "Bosim")
