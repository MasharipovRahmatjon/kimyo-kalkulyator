import pytest

from kimyo_kalkulyator import buffer, gas, titration
from kimyo_kalkulyator.errors import ChemError


def test_acetate_buffer():
    assert buffer.buffer_ph(4.76, 0.1, 0.1) == pytest.approx(4.76)
    assert buffer.buffer_ph(4.76, 0.2, 0.1) == pytest.approx(5.061, abs=1e-3)


def test_ammonia_buffer():
    assert buffer.basic_buffer_ph(4.75, 0.1, 0.1) == pytest.approx(9.25)


def test_prepare_buffer_gives_requested_ph():
    r = buffer.prepare_buffer(4.76, 5.0, 0.1, 1.0, 60.05, 82.03)
    assert r["acid_mol"] + r["salt_mol"] == pytest.approx(0.1)
    assert buffer.buffer_ph(4.76, r["salt_mol"], r["acid_mol"]) == pytest.approx(5.0)
    assert r["acid_g"] == pytest.approx(r["acid_mol"] * 60.05)
    assert "warning" not in r
    assert "warning" in buffer.prepare_buffer(4.76, 7.0, 0.1, 1.0)


def test_buffer_after_strong_base():
    r = buffer.buffer_after_addition(4.76, 0.1, 0.1, strong_base_mol=0.01)
    assert r["ph"] == pytest.approx(4.76 + 0.0872, abs=1e-3)
    with pytest.raises(ChemError):
        buffer.buffer_after_addition(4.76, 0.1, 0.1, strong_acid_mol=0.2)


def test_ideal_gas():
    assert gas.ideal_gas(101.325, None, 1, 273.15) == pytest.approx(22.414, abs=1e-3)
    assert gas.ideal_gas(None, 22.414, 1, 273.15) == pytest.approx(101.325, abs=1e-2)
    assert gas.ideal_gas(101.325, 24.465, None, 298.15) == pytest.approx(1.0, abs=1e-3)
    assert gas.ideal_gas(101.325, 22.414, 1, None) == pytest.approx(273.15, abs=0.05)
    with pytest.raises(ChemError):
        gas.ideal_gas(101.325, 22.4, 1, 273.15)
    assert gas.stp_volume(2) == pytest.approx(44.828)
    assert gas.gas_density_molar_mass(1.429) == pytest.approx(32.0, abs=0.1)  # O2
    with pytest.raises(ChemError):
        gas.celsius_to_kelvin(-300)


def test_equivalence_law():
    assert titration.equivalence(0.1, 25, None, 20) == pytest.approx(0.125)
    assert titration.equivalence(None, 10, 0.1, 15) == pytest.approx(0.15)


def test_strong_titration_curve():
    assert titration.strong_titration_ph(0.1, 25, 0.1, 0) == pytest.approx(1.0, abs=1e-6)
    assert titration.strong_titration_ph(0.1, 25, 0.1, 25) == pytest.approx(7.0, abs=1e-6)
    assert titration.strong_titration_ph(0.1, 25, 0.1, 24.9) == pytest.approx(3.70, abs=0.01)
    assert titration.strong_titration_ph(0.1, 25, 0.1, 25.1) == pytest.approx(10.30, abs=0.01)
    curve = titration.titration_curve(0.1, 25, 0.1, step_ml=5)
    assert curve[0][0] == 0 and curve[-1][0] == pytest.approx(50)
    phs = [p for _, p in curve]
    assert phs == sorted(phs)
