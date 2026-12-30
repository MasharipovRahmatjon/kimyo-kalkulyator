"""Kalkulyator xatolari."""


class ChemError(ValueError):
    """Notöğri kiritilgan ma'lumot uçun xato (xabari özbekça)."""


def require_positive(value, name):
    """Qiymat musbat son ekanini tekşiradi."""
    if value is None:
        raise ChemError(f"{name} berilmagan.")
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ChemError(f"{name} son bölişi kerak.") from None
    if not value > 0:
        raise ChemError(f"{name} musbat son bölişi kerak (berildi: {value:g}).")
    return value


def require_fraction(value, name):
    """Qiymat 0 va 1 oraliğida (çegaralari bilan) ekanini tekşiradi."""
    value = float(value)
    if not 0 <= value <= 1:
        raise ChemError(f"{name} 0 dan 1 gaça bölişi kerak (foizda 0–100 %).")
    return value
