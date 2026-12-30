import pytest

from kimyo_kalkulyator import solutions as s
from kimyo_kalkulyator.errors import ChemError


def test_molarity_naoh():
    # 4 g NaOH 250 mL da -> 0.4 M
    assert s.molarity(4.0, 0.25, "NaOH") == pytest.approx(0.4, rel=1e-3)


def test_mass_for_molarity_nacl():
    assert s.mass_for_molarity(0.1, 0.5, "NaCl") == pytest.approx(2.922, abs=1e-3)


def test_normality_and_back():
    m = s.mass_for_normality(0.1, 1.0, 2, "H2SO4")
    assert m == pytest.approx(4.9036, abs=1e-3)
    assert s.normality(m, 1.0, 2, "H2SO4") == pytest.approx(0.1)


def test_mass_fraction():
    assert s.mass_fraction(10, 200) == pytest.approx(0.05)
    assert s.mass_for_fraction(0.05, 300) == pytest.approx({"solute": 15, "water": 285})
    with pytest.raises(ChemError):
        s.mass_fraction(300, 200)


def test_concentrated_sulfuric_acid():
    # 96 % H2SO4, ρ = 1,84 g/mL -> ≈ 18 M
    c = s.fraction_to_molarity(0.96, 1.84, "H2SO4")
    assert c == pytest.approx(18.01, abs=0.01)
    assert s.molarity_to_fraction(c, 1.84, "H2SO4") == pytest.approx(0.96)


def test_molality():
    # 5.844 g NaCl 500 g suvda -> 0.2 mol/kg
    assert s.molality(5.844, 0.5, "NaCl") == pytest.approx(0.2, rel=1e-3)


@pytest.mark.parametrize("kwargs, expected", [
    ({"c1": 2, "v1": 50, "c2": 0.5}, 200),
    ({"c1": 18, "c2": 0.5, "v2": 1000}, 27.7778),
    ({"v1": 10, "c2": 0.1, "v2": 100}, 1.0),
    ({"c1": 1, "v1": 25, "v2": 250}, 0.1),
])
def test_dilution(kwargs, expected):
    assert s.dilution(**kwargs) == pytest.approx(expected, rel=1e-4)


def test_dilution_needs_exactly_one_unknown():
    with pytest.raises(ChemError):
        s.dilution(c1=1, v1=2)
    with pytest.raises(ChemError):
        s.dilution(c1=0.1, v1=10, c2=1)  # konsentrlaş emas


def test_mixing():
    assert s.mix_fraction(100, 0.2, 300, 0.1) == pytest.approx(0.125)
    r = s.mixing_ratio(0.4, 0.0, 0.1, total_g=500)
    assert r["ratio"] == pytest.approx(1 / 3)
    assert r["m1"] == pytest.approx(125)
    assert r["m2"] == pytest.approx(375)
    # Aralaştiriş natijasi kerakli uluşni bersin
    assert s.mix_fraction(r["m1"], 0.4, r["m2"], 0.0) == pytest.approx(0.1)
    with pytest.raises(ChemError):
        s.mixing_ratio(0.1, 0.2, 0.3)
