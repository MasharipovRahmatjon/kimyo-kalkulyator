import pytest

from kimyo_kalkulyator import ph
from kimyo_kalkulyator.errors import ChemError


def test_strong_acid_and_base():
    assert ph.strong_acid_ph(0.01) == pytest.approx(2.0, abs=1e-6)
    assert ph.strong_acid_ph(0.005, protons=2) == pytest.approx(2.0, abs=1e-6)
    assert ph.strong_base_ph(0.01) == pytest.approx(12.0, abs=1e-6)
    assert ph.strong_base_ph(0.005, hydroxides=2) == pytest.approx(12.0, abs=1e-6)


def test_very_dilute_acid_is_not_basic():
    # 1e-8 M HCl: pH ≈ 6.98, oddiy formula xato ravişda 8 beradi
    assert ph.strong_acid_ph(1e-8) == pytest.approx(6.978, abs=1e-3)
    assert ph.strong_base_ph(1e-8) == pytest.approx(7.022, abs=1e-3)


def test_acetic_acid():
    r = ph.weak_acid(0.1, pka=4.76)
    assert r["ph"] == pytest.approx(2.88, abs=0.01)
    assert r["alpha"] == pytest.approx(0.0131, abs=1e-4)
    assert ph.weak_acid(0.1, ka=10 ** -4.76)["ph"] == pytest.approx(r["ph"])


def test_ammonia():
    r = ph.weak_base(0.1, kb=1.8e-5)
    assert r["ph"] == pytest.approx(11.12, abs=0.01)


def test_weak_acid_matches_quadratic_when_water_negligible():
    c, ka = 0.05, 6.8e-4  # HF
    h = (-ka + (ka * ka + 4 * ka * c) ** 0.5) / 2
    assert ph.weak_acid(c, ka=ka)["h"] == pytest.approx(h, rel=1e-6)


def test_very_dilute_weak_acid_approaches_7():
    assert 6.9 < ph.weak_acid(1e-9, pka=4.76)["ph"] < 7.0


def test_conversions():
    assert ph.ph_from_h(1e-3) == pytest.approx(3)
    assert ph.h_from_ph(4) == pytest.approx(1e-4)
    assert ph.poh(3.5) == pytest.approx(10.5)


def test_errors():
    with pytest.raises(ChemError):
        ph.strong_acid_ph(0)
    with pytest.raises(ChemError):
        ph.weak_acid(0.1)  # Ka ham, pKa ham yöq
    with pytest.raises(ChemError):
        ph.weak_acid(0.1, ka=1e-5, pka=5)
