"""Veb sahifadagi JavaScript funksiyalari Python bilan bir xil natija berişini tekşiradi.

Node.js örnatilmagan bölsa, bu test ötkazib yuboriladi.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from kimyo_kalkulyator import buffer, gas, molar_mass, ph, solutions, titration

JS = Path(__file__).resolve().parent.parent / "docs" / "kalkulyator.js"

CASES = [
    ("molarMass", ["H2SO4"], molar_mass("H2SO4")),
    ("molarMass", ["K4[Fe(CN)6]"], molar_mass("K4[Fe(CN)6]")),
    ("molarMass", ["CuSO4.5H2O"], molar_mass("CuSO4.5H2O")),
    ("molarMass", ["CaSO4·0.5H2O"], molar_mass("CaSO4·0.5H2O")),
    ("strongAcidPh", [1e-8, 1], ph.strong_acid_ph(1e-8)),
    ("strongBasePh", [0.005, 2], ph.strong_base_ph(0.005, 2)),
    ("weakAcid.ph", [0.1, None, 4.76], ph.weak_acid(0.1, pka=4.76)["ph"]),
    ("weakBase.ph", [0.1, 1.8e-5, None], ph.weak_base(0.1, kb=1.8e-5)["ph"]),
    ("bufferPh", [4.76, 0.2, 0.1], buffer.buffer_ph(4.76, 0.2, 0.1)),
    ("basicBufferPh", [4.75, 0.2, 0.1], buffer.basic_buffer_ph(4.75, 0.2, 0.1)),
    ("prepareBuffer.acid_mol", [4.76, 5.0, 0.1, 1.0], buffer.prepare_buffer(4.76, 5.0, 0.1, 1.0)["acid_mol"]),
    ("dilution.value", [18, None, 0.5, 1000], solutions.dilution(18, None, 0.5, 1000)),
    ("mixingRatio.m1", [0.4, 0, 0.1, 500], solutions.mixing_ratio(0.4, 0, 0.1, 500)["m1"]),
    ("idealGas.value", [101.325, None, 1, 298.15], gas.ideal_gas(101.325, None, 1, 298.15)),
    ("equivalence.value", [0.1, 25, None, 20], titration.equivalence(0.1, 25, None, 20)),
    ("strongTitrationPh", [0.1, 25, 0.1, 24.9], titration.strong_titration_ph(0.1, 25, 0.1, 24.9)),
]

SCRIPT = """
const K = require(process.argv[1]);
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = cases.map(([name, args]) => {
  const [fn, field] = name.split('.');
  const r = K[fn](...args);
  return field ? r[field] : r;
});
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js örnatilmagan")
def test_js_matches_python():
    payload = json.dumps([[name, args] for name, args, _ in CASES])
    res = subprocess.run(["node", "-e", SCRIPT, str(JS)], input=payload,
                         capture_output=True, text=True, check=True)
    got = json.loads(res.stdout)
    for (name, args, expected), value in zip(CASES, got):
        assert value == pytest.approx(expected, rel=1e-9), name


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js örnatilmagan")
@pytest.mark.parametrize("bad", ["H2So4", "Ca(OH", "()2", ""])
def test_js_rejects_bad_formulas(bad):
    script = ("const K=require(process.argv[1]);"
              "try{K.molarMass(process.argv[2]);console.log('ok')}"
              "catch(e){console.log(e.name)}")
    res = subprocess.run(["node", "-e", script, str(JS), bad], capture_output=True, text=True, check=True)
    assert res.stdout.strip() == "ChemError"
