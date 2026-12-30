import pytest

from kimyo_kalkulyator.cli import main


def run(capsys, *args):
    code = main(list(args))
    out = capsys.readouterr()
    return code, out.out, out.err


def test_massa(capsys):
    code, out, _ = run(capsys, "massa", "H2SO4")
    assert code == 0
    assert "98.072 g/mol" in out


def test_tayyorla(capsys):
    code, out, _ = run(capsys, "tayyorla", "--formula", "NaCl", "--molyarlik", "0.1", "--hajm-ml", "500")
    assert code == 0 and "2.922 g" in out


def test_ph(capsys):
    code, out, _ = run(capsys, "ph", "--tur", "kuchsiz-kislota", "--c", "0.1", "--pk", "4.76")
    assert code == 0 and "pH = 2.88" in out


def test_alias_with_new_alphabet(capsys):
    code, out, _ = run(capsys, "suyultiriş", "--c1", "2", "--v1", "50", "--c2", "0.5")
    assert code == 0 and "V₂ = 200" in out


def test_gaz_celsius(capsys):
    code, out, _ = run(capsys, "gaz", "--p", "101.325", "--n", "1", "--t-c", "0")
    assert code == 0 and "V = 22.41" in out


@pytest.mark.parametrize("args", [
    ["massa", "H2So4"],
    ["suyultirish", "--c1", "1"],
    ["bufer", "--pka", "4.76"],
    ["tayyorla", "--molyarlik", "0.1", "--hajm-ml", "100"],
])
def test_errors_are_friendly(capsys, args):
    code, out, err = run(capsys, *args)
    assert code == 1
    assert err.startswith("Xato:")
    assert "Traceback" not in err


def test_no_command_prints_help(capsys):
    code, out, _ = run(capsys)
    assert code == 0 and "buyruqlar" in out
