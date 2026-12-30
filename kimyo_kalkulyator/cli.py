"""Buyruqlar qatori (CLI): ``kimyo <buyruq> [parametrlar]``.

Buyruq va parametr nomlari klaviaturada oson yozilişi uçun maxsus harflarsiz
(sh, ch, o') yozilgan; har bir buyruqning yangi alifbodagi nomi ham işlaydi.
"""

import argparse
import sys

from . import __version__, buffer, gas, ph, solutions, titration
from .errors import ChemError
from .formula import composition, mass_percent, molar_mass


def fmt(x, digits=4):
    """Sonni qulay köriniş bilan çiqariş."""
    if x == 0:
        return "0"
    ax = abs(x)
    if 1e-3 <= ax < 1e6:
        s = f"{x:.{digits}f}".rstrip("0").rstrip(".")
        return s
    return f"{x:.{digits}g}"


def _mm(args):
    if args.M is not None:
        return args.M
    if args.formula:
        return molar_mass(args.formula)
    raise ChemError("--formula yoki --M (molyar massa) kiriting.")


def cmd_massa(args):
    m = molar_mass(args.formula)
    print(f"M({args.formula}) = {fmt(m, 3)} g/mol")
    comp = composition(args.formula)
    perc = mass_percent(args.formula)
    print("Element   Atomlar   Massa uluşi")
    for el, n in comp.items():
        print(f"{el:<9} {fmt(n, 2):<9} {perc[el]:.2f} %")


def cmd_molyarlik(args):
    M = _mm(args)
    v = args.hajm_ml / 1000
    n = solutions.moles(args.massa, molar_mass=M)
    c = solutions.molarity(args.massa, v, molar_mass=M)
    print(f"n = m / M = {fmt(args.massa)} / {fmt(M, 3)} = {fmt(n)} mol")
    print(f"c = n / V = {fmt(n)} / {fmt(v)} L = {fmt(c)} mol/L")
    if args.z:
        print(f"Cn = z · c = {fmt(args.z, 2)} · {fmt(c)} = {fmt(c * args.z)} mol-ekv/L")


def cmd_tayyorla(args):
    M = _mm(args)
    v = args.hajm_ml / 1000
    if (args.molyarlik is None) == (args.normallik is None):
        raise ChemError("--molyarlik yoki --normallik dan bittasini kiriting.")
    if args.molyarlik is not None:
        m = solutions.mass_for_molarity(args.molyarlik, v, molar_mass=M)
        print(f"m = c · V · M = {fmt(args.molyarlik)} · {fmt(v)} · {fmt(M, 3)} = {fmt(m)} g")
    else:
        if not args.z:
            raise ChemError("Normal eritma uçun --z (ekvivalentlik soni) kerak.")
        m = solutions.mass_for_normality(args.normallik, v, args.z, molar_mass=M)
        print(f"m = Cn · V · M / z = {fmt(args.normallik)} · {fmt(v)} · {fmt(M, 3)} / {fmt(args.z, 2)} = {fmt(m)} g")
    print(f"{fmt(m)} g moddani tortib, {fmt(args.hajm_ml)} mL li ölçov kolbasida "
          "ozroq suvda eriting va belgigaça suv qöşing.")


def cmd_ulush(args):
    if args.modda is not None and args.eritma is not None:
        w = solutions.mass_fraction(args.modda, args.eritma)
        print(f"ω = {fmt(args.modda)} / {fmt(args.eritma)} = {fmt(w)} ({fmt(w * 100, 2)} %)")
    elif args.foiz is not None and args.eritma is not None:
        r = solutions.mass_for_fraction(args.foiz / 100, args.eritma)
        print(f"{fmt(args.eritma)} g {fmt(args.foiz, 2)} % li eritma uçun: "
              f"{fmt(r['solute'])} g modda + {fmt(r['water'])} g suv")
    else:
        raise ChemError("--modda va --eritma, yoki --foiz va --eritma kiriting.")


def cmd_otkazish(args):
    M = _mm(args)
    if (args.foiz is None) == (args.molyarlik is None):
        raise ChemError("--foiz yoki --molyarlik dan bittasini kiriting.")
    if args.foiz is not None:
        c = solutions.fraction_to_molarity(args.foiz / 100, args.zichlik, molar_mass=M)
        print(f"c = 1000 · ρ · ω / M = 1000 · {fmt(args.zichlik)} · {fmt(args.foiz / 100)} / {fmt(M, 3)} = {fmt(c)} mol/L")
    else:
        w = solutions.molarity_to_fraction(args.molyarlik, args.zichlik, molar_mass=M)
        print(f"ω = c · M / (1000 · ρ) = {fmt(w)} ({fmt(w * 100, 2)} %)")


def cmd_molyallik(args):
    M = _mm(args)
    b = solutions.molality(args.massa, args.erituvchi / 1000, molar_mass=M)
    print(f"b = n / m(erituvçi) = {fmt(b)} mol/kg")


def cmd_suyultirish(args):
    r = solutions.dilution(args.c1, args.v1, args.c2, args.v2)
    names = {"c1": "c₁", "v1": "V₁", "c2": "c₂", "v2": "V₂"}
    key = [k for k in names if getattr(args, k) is None][0]
    print(f"c₁·V₁ = c₂·V₂  →  {names[key]} = {fmt(r)}")
    if key == "v1" and args.v2:
        print(f"Boşlanğiç eritmadan {fmt(r)} olib, suv bilan umumiy hajmni {fmt(args.v2)} gaça yetkazing "
              f"(taxminan {fmt(args.v2 - r)} suv; hajm birligi siz kiritgandek).")


def cmd_aralashtirish(args):
    r = solutions.mixing_ratio(args.w1 / 100, args.w2 / 100, args.w / 100, args.jami)
    print(f"m₁ : m₂ = {fmt(r['ratio'])} : 1")
    if "m1" in r:
        def label(w):
            return "suv" if w == 0 else f"{fmt(w, 2)} % li eritma"
        print(f"{label(args.w1)}: {fmt(r['m1'])} g;  {label(args.w2)}: {fmt(r['m2'])} g")


def cmd_ph(args):
    t = args.tur
    if t == "h":
        if args.c is None:
            raise ChemError("--c sifatida [H⁺] ni kiriting.")
        p = ph.ph_from_h(args.c)
        print(f"pH = −lg[H⁺] = {p:.2f};  pOH = {ph.poh(p):.2f}")
        return
    if args.c is None:
        raise ChemError("--c (konsentratsiya, mol/L) kiriting.")
    if t == "kuchli-kislota":
        p = ph.strong_acid_ph(args.c, args.n)
    elif t == "kuchli-asos":
        p = ph.strong_base_ph(args.c, args.n)
    elif t == "kuchsiz-kislota":
        r = ph.weak_acid(args.c, ka=args.k, pka=args.pk)
        p = r["ph"]
        print(f"Dissotsilaniş darajasi α = {fmt(r['alpha'] * 100, 2)} %")
    else:
        r = ph.weak_base(args.c, kb=args.k, pkb=args.pk)
        p = r["ph"]
        print(f"Ionlaniş darajasi α = {fmt(r['alpha'] * 100, 2)} %")
    print(f"pH = {p:.2f};  pOH = {ph.poh(p):.2f}")


def cmd_bufer(args):
    if args.pka is not None:
        if args.kislota is None or args.tuz is None:
            raise ChemError("Kislotali bufer uçun --kislota va --tuz kiriting.")
        if args.kuchli_kislota or args.kuchli_asos:
            r = buffer.buffer_after_addition(args.pka, args.kislota, args.tuz,
                                             args.kuchli_kislota or 0, args.kuchli_asos or 0)
            p0 = buffer.buffer_ph(args.pka, args.tuz, args.kislota)
            print(f"Boşlanğiç pH = {fmt(p0, 2)}")
            print(f"Qöşilgandan keyin: HA = {fmt(r['acid_mol'])} mol, A⁻ = {fmt(r['salt_mol'])} mol, "
                  f"pH = {fmt(r['ph'], 2)} (özgariş {fmt(r['ph'] - p0, 2)})")
            return
        p = buffer.buffer_ph(args.pka, args.tuz, args.kislota)
        print(f"pH = pKa + lg(tuz/kislota) = {fmt(args.pka, 2)} + lg({fmt(args.tuz)}/{fmt(args.kislota)}) = {fmt(p, 2)}")
    elif args.pkb is not None:
        if args.asos is None or args.tuz is None:
            raise ChemError("Asosli bufer uçun --asos va --tuz kiriting.")
        p = buffer.basic_buffer_ph(args.pkb, args.asos, args.tuz)
        print(f"pH = 14 − pKb − lg(tuz/asos) = {fmt(p, 2)}")
    else:
        raise ChemError("--pka yoki --pkb kiriting.")


def cmd_bufer_tayyorla(args):
    r = buffer.prepare_buffer(args.pka, args.ph, args.c, args.hajm_ml / 1000, args.m_kislota, args.m_tuz)
    print(f"n(A⁻)/n(HA) = 10^(pH − pKa) = {fmt(r['ratio'])}")
    line = f"Kislota (HA): {fmt(r['acid_mol'])} mol"
    if "acid_g" in r:
        line += f" = {fmt(r['acid_g'])} g"
    print(line)
    line = f"Tuz (A⁻): {fmt(r['salt_mol'])} mol"
    if "salt_g" in r:
        line += f" = {fmt(r['salt_g'])} g"
    print(line)
    if "warning" in r:
        print("Diqqat: " + r["warning"])


def cmd_gaz(args):
    t = args.t
    if args.t_c is not None:
        if t is not None:
            raise ChemError("--t yoki --t-c dan bittasini kiriting.")
        t = gas.celsius_to_kelvin(args.t_c)
    r = gas.ideal_gas(args.p, args.v, args.n, t)
    labels = {"p": ("p", "kPa"), "v": ("V", "L"), "n": ("n", "mol"), "t": ("T", "K")}
    vals = {"p": args.p, "v": args.v, "n": args.n, "t": t}
    key = [k for k, v in vals.items() if v is None][0]
    name, unit = labels[key]
    print(f"pV = nRT  →  {name} = {fmt(r)} {unit}")
    if key == "t":
        print(f"         ({fmt(r - 273.15, 2)} °C)")


def cmd_titrlash(args):
    r = titration.equivalence(args.n1, args.v1, args.n2, args.v2)
    names = {"n1": "N₁", "v1": "V₁", "n2": "N₂", "v2": "V₂"}
    key = [k for k in names if getattr(args, k) is None][0]
    print(f"N₁·V₁ = N₂·V₂  →  {names[key]} = {fmt(r)}")


def cmd_titrlash_egri(args):
    veq = titration.equivalence_volume(args.ca, args.va, args.cb)
    print(f"Ekvivalentlik nuqtasi: V(asos) = {fmt(veq)} mL, pH = 7.00")
    print("V(asos), mL   pH")
    for v, p in titration.titration_curve(args.ca, args.va, args.cb, args.max, args.qadam):
        print(f"{fmt(v):>11}   {p:.2f}")


def _localize(parser):
    parser._positionals.title = "buyruqlar"
    parser._optionals.title = "parametrlar"
    parser.add_argument("-h", "--help", action="help", help="şu yordamni körsatiş")


def build_parser():
    p = argparse.ArgumentParser(
        prog="kimyo",
        description="Kimyo kalkulyatori: molyar massa, eritmalar, pH, bufer, gaz va titrlaş hisoblari.",
        epilog="Har bir buyruq haqida: kimyo <buyruq> -h",
        add_help=False,
    )
    _localize(p)
    p.add_argument("--version", action="version", version=f"kimyo {__version__}", help="versiyani körsatiş")
    sub = p.add_subparsers(dest="command", metavar="<buyruq>")

    def add(name, func, help_text, aliases=()):
        sp = sub.add_parser(name, help=help_text.replace("%", "%%"), description=help_text,
                            aliases=list(aliases), add_help=False)
        _localize(sp)
        sp.set_defaults(func=func)
        return sp

    def mm(sp):
        sp.add_argument("--formula", help="kimyoviy formula, masalan NaOH")
        sp.add_argument("--M", type=float, help="molyar massa, g/mol (formula örniga)")

    sp = add("massa", cmd_massa, "Formula böyiça molyar massa va element tarkibi")
    sp.add_argument("formula", help="masalan H2SO4, Ca(OH)2, CuSO4*5H2O")

    sp = add("molyarlik", cmd_molyarlik, "Massa va hajmdan molyar (va normal) konsentratsiya")
    mm(sp)
    sp.add_argument("--massa", type=float, required=True, help="modda massasi, g")
    sp.add_argument("--hajm-ml", type=float, required=True, help="eritma hajmi, mL")
    sp.add_argument("--z", type=float, help="ekvivalentlik soni (normallik uçun)")

    sp = add("tayyorla", cmd_tayyorla, "Molyar yoki normal eritma tayyorlaş uçun modda massasi")
    mm(sp)
    sp.add_argument("--molyarlik", type=float, help="kerakli konsentratsiya, mol/L")
    sp.add_argument("--normallik", type=float, help="kerakli normallik, mol-ekv/L")
    sp.add_argument("--z", type=float, help="ekvivalentlik soni")
    sp.add_argument("--hajm-ml", type=float, required=True, help="eritma hajmi, mL")

    sp = add("ulush", cmd_ulush, "Massa uluşi (%) va foizli eritma tayyorlaş", ["uluş"])
    sp.add_argument("--modda", type=float, help="erigan modda massasi, g")
    sp.add_argument("--eritma", type=float, help="eritma massasi, g")
    sp.add_argument("--foiz", type=float, help="kerakli massa uluşi, %%")

    sp = add("otkazish", cmd_otkazish, "Massa uluşi ↔ molyar konsentratsiya (ziçlik orqali)", ["ötkaziş"])
    mm(sp)
    sp.add_argument("--zichlik", type=float, required=True, help="eritma ziçligi, g/mL")
    sp.add_argument("--foiz", type=float, help="massa uluşi, %%")
    sp.add_argument("--molyarlik", type=float, help="molyar konsentratsiya, mol/L")

    sp = add("molyallik", cmd_molyallik, "Molyal konsentratsiya, mol/kg")
    mm(sp)
    sp.add_argument("--massa", type=float, required=True, help="modda massasi, g")
    sp.add_argument("--erituvchi", type=float, required=True, help="erituvçi massasi, g")

    sp = add("suyultirish", cmd_suyultirish, "Suyultiriş: c₁V₁ = c₂V₂ (bittasini kiritmang)", ["suyultiriş"])
    for k in ("c1", "v1", "c2", "v2"):
        sp.add_argument(f"--{k}", type=float)

    sp = add("aralashtirish", cmd_aralashtirish, "Ikki eritmani aralaştiriş qoidasi («xoç» usuli)", ["aralaştiriş"])
    sp.add_argument("--w1", type=float, required=True, help="1-eritma uluşi, %% (suv uçun 0)")
    sp.add_argument("--w2", type=float, required=True, help="2-eritma uluşi, %%")
    sp.add_argument("--w", type=float, required=True, help="kerakli uluş, %%")
    sp.add_argument("--jami", type=float, help="kerakli eritmaning umumiy massasi, g")

    sp = add("ph", cmd_ph, "Kislota va asos eritmalarining pH qiymati")
    sp.add_argument("--tur", required=True,
                    choices=["kuchli-kislota", "kuchli-asos", "kuchsiz-kislota", "kuchsiz-asos", "h"],
                    help="eritma turi (h — [H⁺] dan pH)")
    sp.add_argument("--c", type=float, help="konsentratsiya, mol/L")
    sp.add_argument("--n", type=float, default=1, help="H⁺ yoki OH⁻ soni (kuçli kislota/asos uçun)")
    sp.add_argument("--k", type=float, help="Ka yoki Kb")
    sp.add_argument("--pk", type=float, help="pKa yoki pKb")

    sp = add("bufer", cmd_bufer, "Bufer eritma pH (Henderson–Hasselbalx)")
    sp.add_argument("--pka", type=float, help="kislotali bufer uçun pKa")
    sp.add_argument("--pkb", type=float, help="asosli bufer uçun pKb")
    sp.add_argument("--kislota", type=float, help="kislota (HA) miqdori, mol yoki mol/L")
    sp.add_argument("--asos", type=float, help="asos (B) miqdori")
    sp.add_argument("--tuz", type=float, help="tuz (A⁻ yoki BH⁺) miqdori")
    sp.add_argument("--kuchli-kislota", type=float, help="qöşilgan kuçli kislota, mol")
    sp.add_argument("--kuchli-asos", type=float, help="qöşilgan kuçli asos, mol")

    sp = add("bufer-tayyorla", cmd_bufer_tayyorla, "Berilgan pH li bufer tayyorlaş")
    sp.add_argument("--pka", type=float, required=True)
    sp.add_argument("--ph", type=float, required=True, help="kerakli pH")
    sp.add_argument("--c", type=float, required=True, help="umumiy konsentratsiya, mol/L")
    sp.add_argument("--hajm-ml", type=float, required=True, help="hajm, mL")
    sp.add_argument("--m-kislota", type=float, help="kislota molyar massasi, g/mol")
    sp.add_argument("--m-tuz", type=float, help="tuz molyar massasi, g/mol")

    sp = add("gaz", cmd_gaz, "Ideal gaz: pV = nRT (bittasini kiritmang)")
    sp.add_argument("--p", type=float, help="bosim, kPa")
    sp.add_argument("--v", type=float, help="hajm, L")
    sp.add_argument("--n", type=float, help="modda miqdori, mol")
    sp.add_argument("--t", type=float, help="harorat, K")
    sp.add_argument("--t-c", type=float, help="harorat, °C (--t örniga)")

    sp = add("titrlash", cmd_titrlash, "Ekvivalentlar qonuni N₁V₁ = N₂V₂ (bittasini kiritmang)", ["titrlaş"])
    for k in ("n1", "v1", "n2", "v2"):
        sp.add_argument(f"--{k}", type=float)

    sp = add("titrlash-egri", cmd_titrlash_egri, "Kuçli kislota – kuçli asos titrlaş egri çiziği", ["titrlaş-egri"])
    sp.add_argument("--ca", type=float, required=True, help="kislota konsentratsiyasi, mol/L")
    sp.add_argument("--va", type=float, required=True, help="kislota hajmi, mL")
    sp.add_argument("--cb", type=float, required=True, help="titrant (asos) konsentratsiyasi, mol/L")
    sp.add_argument("--qadam", type=float, default=2.5, help="hajm qadami, mL")
    sp.add_argument("--max", type=float, help="oxirgi hajm, mL (asl qiymat: 2·V(ekv))")
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        args.func(args)
    except ChemError as e:
        print(f"Xato: {e}", file=sys.stderr)
        return 1
    except ZeroDivisionError:
        print("Xato: nolga bölib bölmaydi — kiritilgan qiymatlarni tekşiring.", file=sys.stderr)
        return 1
    return 0
