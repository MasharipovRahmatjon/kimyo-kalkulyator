import pytest

from kimyo_kalkulyator import ChemError, composition, mass_percent, molar_mass


@pytest.mark.parametrize("formula, expected", [
    ("H2O", 18.015),
    ("NaCl", 58.44),
    ("H2SO4", 98.072),
    ("Ca(OH)2", 74.092),
    ("C6H12O6", 180.156),
    ("(NH4)2SO4", 132.134),
    ("K4[Fe(CN)6]", 368.345),
    ("CuSO4*5H2O", 249.677),
    ("CuSO4·5H2O", 249.677),
    ("CuSO4.5H2O", 249.677),
    ("CaSO4·0.5H2O", 145.142),
    ("Al2(SO4)3", 342.131),
])
def test_molar_mass(formula, expected):
    assert molar_mass(formula) == pytest.approx(expected, abs=0.01)


def test_composition_nested():
    assert composition("Al2(SO4)3") == {"Al": 2, "S": 3, "O": 12}
    assert composition("K4[Fe(CN)6]") == {"K": 4, "Fe": 1, "C": 6, "N": 6}
    assert composition("Na2CO3·10H2O") == {"Na": 2, "C": 1, "O": 13, "H": 20}


def test_mass_percent_sums_to_100():
    perc = mass_percent("C6H12O6")
    assert sum(perc.values()) == pytest.approx(100)
    assert perc["C"] == pytest.approx(40.00, abs=0.01)


@pytest.mark.parametrize("bad", ["", "H2So4", "Xx", "Ca(OH", "NaCl)", "()2", "H0", "H2O·", "2", "Na-Cl"])
def test_bad_formulas(bad):
    with pytest.raises(ChemError):
        molar_mass(bad)
