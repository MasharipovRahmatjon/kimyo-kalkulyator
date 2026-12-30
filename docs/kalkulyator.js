/* Kimyo kalkulyatori — veb sahifa uçun hisoblaş funksiyalari.
 * Python paketidagi (kimyo_kalkulyator) funksiyalar bilan bir xil natija beradi.
 * Atom massalari kimyo_kalkulyator/elements.py dan olingan.
 */
(function (root) {
  "use strict";

  var ATOMIC_MASSES = {"H":1.008,"He":4.0026,"Li":6.94,"Be":9.0122,"B":10.81,"C":12.011,"N":14.007,"O":15.999,"F":18.998,"Ne":20.18,"Na":22.99,"Mg":24.305,"Al":26.982,"Si":28.085,"P":30.974,"S":32.06,"Cl":35.45,"Ar":39.948,"K":39.098,"Ca":40.078,"Sc":44.956,"Ti":47.867,"V":50.942,"Cr":51.996,"Mn":54.938,"Fe":55.845,"Co":58.933,"Ni":58.693,"Cu":63.546,"Zn":65.38,"Ga":69.723,"Ge":72.63,"As":74.922,"Se":78.971,"Br":79.904,"Kr":83.798,"Rb":85.468,"Sr":87.62,"Y":88.906,"Zr":91.224,"Nb":92.906,"Mo":95.95,"Tc":98.0,"Ru":101.07,"Rh":102.91,"Pd":106.42,"Ag":107.87,"Cd":112.41,"In":114.82,"Sn":118.71,"Sb":121.76,"Te":127.6,"I":126.9,"Xe":131.29,"Cs":132.91,"Ba":137.33,"La":138.91,"Ce":140.12,"Pr":140.91,"Nd":144.24,"Pm":145.0,"Sm":150.36,"Eu":151.96,"Gd":157.25,"Tb":158.93,"Dy":162.5,"Ho":164.93,"Er":167.26,"Tm":168.93,"Yb":173.05,"Lu":174.97,"Hf":178.49,"Ta":180.95,"W":183.84,"Re":186.21,"Os":190.23,"Ir":192.22,"Pt":195.08,"Au":196.97,"Hg":200.59,"Tl":204.38,"Pb":207.2,"Bi":208.98,"Po":209.0,"At":210.0,"Rn":222.0,"Fr":223.0,"Ra":226.0,"Ac":227.0,"Th":232.04,"Pa":231.04,"U":238.03,"Np":237.0,"Pu":244.0,"Am":243.0,"Cm":247.0,"Bk":247.0,"Cf":251.0,"Es":252.0,"Fm":257.0,"Md":258.0,"No":259.0,"Lr":266.0,"Rf":267.0,"Db":268.0,"Sg":269.0,"Bh":270.0,"Hs":269.0,"Mt":278.0,"Ds":281.0,"Rg":282.0,"Cn":285.0,"Nh":286.0,"Fl":289.0,"Mc":290.0,"Lv":293.0,"Ts":294.0,"Og":294.0};
  var KW = 1e-14;
  var R = 8.314462618;
  var OPEN = { "(": ")", "[": "]", "{": "}" };

  function ChemError(message) {
    this.name = "ChemError";
    this.message = message;
  }
  ChemError.prototype = Object.create(Error.prototype);

  function positive(value, name) {
    if (value === null || value === undefined || value === "") throw new ChemError(name + " berilmagan.");
    var v = Number(value);
    if (!isFinite(v)) throw new ChemError(name + " son bölişi kerak.");
    if (!(v > 0)) throw new ChemError(name + " musbat son bölişi kerak.");
    return v;
  }

  function fraction(value, name) {
    var v = Number(value);
    if (!isFinite(v) || v < 0 || v > 1) throw new ChemError(name + " 0 dan 1 gaça bölişi kerak (foizda 0–100 %).");
    return v;
  }

  function addTo(target, el, n) { target[el] = (target[el] || 0) + n; }

  function parsePart(text) {
    var re = /([A-Z][a-z]?)|(\d+)|([\(\[\{])|([\)\]\}])|(\s+)|(.)/g;
    var tokens = [], m;
    while ((m = re.exec(text)) !== null) tokens.push(m);
    var stack = [{ group: {}, close: null }];
    var i = 0;
    function readCount(j) {
      if (j < tokens.length && tokens[j][2]) {
        var num = Number(tokens[j][2]);
        if (num <= 0) throw new ChemError("Indeks musbat bölişi kerak: '" + tokens[j][2] + "'.");
        return [num, j + 1];
      }
      return [1, j];
    }
    while (i < tokens.length) {
      var t = tokens[i], r;
      if (t[5]) { i++; }
      else if (t[1]) {
        if (!(t[1] in ATOMIC_MASSES)) throw new ChemError("Noma'lum element: '" + t[1] + "'. Katta va kiçik harflarni tekşiring.");
        r = readCount(i + 1); i = r[1];
        addTo(stack[stack.length - 1].group, t[1], r[0]);
      } else if (t[3]) {
        stack.push({ group: {}, close: OPEN[t[3]] }); i++;
      } else if (t[4]) {
        if (stack.length === 1 || stack[stack.length - 1].close !== t[4]) throw new ChemError("Qavslar mos emas: '" + t[4] + "' ortiqça yoki notöğri.");
        var g = stack.pop().group;
        if (Object.keys(g).length === 0) throw new ChemError("Böş qavs topildi.");
        r = readCount(i + 1); i = r[1];
        for (var el in g) addTo(stack[stack.length - 1].group, el, g[el] * r[0]);
      } else if (t[2]) {
        throw new ChemError("Kutilmagan son: '" + t[2] + "'. Son element yoki qavsdan keyin yoziladi.");
      } else {
        throw new ChemError("Notöğri belgi: '" + t[6] + "'.");
      }
    }
    if (stack.length !== 1) throw new ChemError("Qavs yopilmagan.");
    return stack[0].group;
  }

  function composition(formula) {
    if (typeof formula !== "string" || !formula.trim()) throw new ChemError("Formula kiritilmagan.");
    var text = formula.trim().replace(/[·•∙*]/g, "|");
    var pending = text.split("|"), total = {};
    while (pending.length) {
      var part = pending.shift().trim();
      if (!part) throw new ChemError("Gidrat ajratgiçidan oldin yoki keyin formula yöq.");
      var coef = 1, m = /^(\d+(?:\.\d+)?)\s*(?=[A-Z\(\[\{])/.exec(part);
      if (m) { coef = Number(m[1]); part = part.slice(m[0].length); }
      var dot = part.indexOf(".");
      if (dot >= 0) {
        pending.unshift(part.slice(dot + 1));
        part = part.slice(0, dot);
        if (!part.trim()) throw new ChemError("Gidrat ajratgiçidan oldin formula yöq.");
      }
      var g = parsePart(part);
      for (var el in g) addTo(total, el, g[el] * coef);
    }
    if (Object.keys(total).length === 0) throw new ChemError("Formulada element topilmadi.");
    return total;
  }

  function molarMass(formula) {
    var comp = composition(formula), sum = 0;
    for (var el in comp) sum += ATOMIC_MASSES[el] * comp[el];
    return sum;
  }

  function massPercent(formula) {
    var comp = composition(formula), total = molarMass(formula), out = {};
    for (var el in comp) out[el] = ATOMIC_MASSES[el] * comp[el] / total * 100;
    return out;
  }

  function solveOne(values, names) {
    var missing = Object.keys(values).filter(function (k) { return values[k] === null || values[k] === undefined || values[k] === ""; });
    if (missing.length !== 1) throw new ChemError("Törtta qiymatdan aniq bittasini böş qoldiring.");
    var v = {};
    for (var k in values) if (k !== missing[0]) v[k] = positive(values[k], names[k]);
    return { key: missing[0], v: v };
  }

  function dilution(c1, v1, c2, v2) {
    var s = solveOne({ c1: c1, v1: v1, c2: c2, v2: v2 }, { c1: "c₁", v1: "V₁", c2: "c₂", v2: "V₂" }), v = s.v, r;
    if (s.key === "c1") r = v.c2 * v.v2 / v.v1;
    else if (s.key === "v1") r = v.c2 * v.v2 / v.c1;
    else if (s.key === "c2") r = v.c1 * v.v1 / v.v2;
    else r = v.c1 * v.v1 / v.c2;
    v[s.key] = r;
    if (v.c2 > v.c1) throw new ChemError("Suyultirişda c₂ boşlanğiç c₁ dan katta böla olmaydi.");
    return { key: s.key, value: r };
  }

  function mixingRatio(w1, w2, w, total) {
    w1 = fraction(w1, "1-eritma uluşi"); w2 = fraction(w2, "2-eritma uluşi"); w = fraction(w, "Kerakli uluş");
    if (w1 === w2 || !(Math.min(w1, w2) < w && w < Math.max(w1, w2))) throw new ChemError("Kerakli uluş ikki eritma uluşlari oraliğida bölişi kerak.");
    var ratio = (w - w2) / (w1 - w), out = { ratio: ratio };
    if (total !== null && total !== undefined && total !== "") {
      total = positive(total, "Umumiy massa");
      out.m1 = total * ratio / (1 + ratio);
      out.m2 = total - out.m1;
    }
    return out;
  }

  function phFromH(h) { return -Math.log10(positive(h, "[H⁺]")); }

  function strongAcidPh(c, n) {
    var ca = positive(c, "Konsentratsiya") * positive(n === undefined ? 1 : n, "H⁺ soni");
    return phFromH((ca + Math.sqrt(ca * ca + 4 * KW)) / 2);
  }

  function strongBasePh(c, n) {
    var cb = positive(c, "Konsentratsiya") * positive(n === undefined ? 1 : n, "OH⁻ soni");
    return 14 - phFromH((cb + Math.sqrt(cb * cb + 4 * KW)) / 2);
  }

  function solveWeak(c, k) {
    function f(x) { return x * x * x + k * x * x - (k * c + KW) * x - k * KW; }
    var lo = 0, hi = Math.max(c, 1e-7) + 1e-7;
    while (f(hi) < 0) hi *= 2;
    for (var i = 0; i < 200; i++) {
      var mid = (lo + hi) / 2;
      if (f(mid) > 0) hi = mid; else lo = mid;
    }
    return (lo + hi) / 2;
  }

  function kFrom(k, pk, name) {
    var hasK = !(k === null || k === undefined || k === ""), hasPk = !(pk === null || pk === undefined || pk === "");
    if (hasK === hasPk) throw new ChemError(name + " yoki p" + name + " dan faqat bittasini kiriting.");
    return hasPk ? Math.pow(10, -Number(pk)) : positive(k, name);
  }

  function weakAcid(c, ka, pka) {
    c = positive(c, "Konsentratsiya");
    var k = kFrom(ka, pka, "Ka"), h = solveWeak(c, k);
    return { ph: phFromH(h), alpha: (c * k / (k + h)) / c, h: h };
  }

  function weakBase(c, kb, pkb) {
    c = positive(c, "Konsentratsiya");
    var k = kFrom(kb, pkb, "Kb"), oh = solveWeak(c, k);
    return { ph: 14 - phFromH(oh), alpha: (c * k / (k + oh)) / c, oh: oh };
  }

  function bufferPh(pka, base, acid) {
    return Number(pka) + Math.log10(positive(base, "Tuz (A⁻)") / positive(acid, "Kislota (HA)"));
  }

  function basicBufferPh(pkb, base, salt) {
    return 14 - Number(pkb) - Math.log10(positive(salt, "Tuz (BH⁺)") / positive(base, "Asos (B)"));
  }

  function prepareBuffer(pka, ph, c, volumeL) {
    var ratio = Math.pow(10, Number(ph) - Number(pka));
    var nTotal = positive(c, "Umumiy konsentratsiya") * positive(volumeL, "Hajm");
    var nAcid = nTotal / (1 + ratio);
    return { ratio: ratio, acid_mol: nAcid, salt_mol: nTotal - nAcid, warning: Math.abs(ph - pka) > 1 };
  }

  function idealGas(p, v, n, t) {
    var s = solveOne({ p: p, v: v, n: n, t: t }, { p: "Bosim", v: "Hajm", n: "Modda miqdori", t: "Harorat (K)" }), x = s.v, r;
    if (s.key === "p") r = x.n * R * x.t / x.v;
    else if (s.key === "v") r = x.n * R * x.t / x.p;
    else if (s.key === "n") r = x.p * x.v / (R * x.t);
    else r = x.p * x.v / (x.n * R);
    return { key: s.key, value: r };
  }

  function equivalence(n1, v1, n2, v2) {
    var s = solveOne({ n1: n1, v1: v1, n2: n2, v2: v2 }, { n1: "N₁", v1: "V₁", n2: "N₂", v2: "V₂" }), x = s.v, r;
    if (s.key === "n1") r = x.n2 * x.v2 / x.v1;
    else if (s.key === "v1") r = x.n2 * x.v2 / x.n1;
    else if (s.key === "n2") r = x.n1 * x.v1 / x.v2;
    else r = x.n1 * x.v1 / x.n2;
    return { key: s.key, value: r };
  }

  function strongTitrationPh(ca, va, cb, vb) {
    ca = positive(ca, "Kislota konsentratsiyasi"); va = positive(va, "Kislota hajmi"); cb = positive(cb, "Asos konsentratsiyasi");
    vb = Number(vb);
    if (!(vb >= 0)) throw new ChemError("Qöşilgan asos hajmi manfiy böla olmaydi.");
    var ex = (ca * va - cb * vb) / (va + vb);
    return phFromH((ex + Math.sqrt(ex * ex + 4 * KW)) / 2);
  }

  var api = {
    ATOMIC_MASSES: ATOMIC_MASSES, ChemError: ChemError, composition: composition, molarMass: molarMass,
    massPercent: massPercent, dilution: dilution, mixingRatio: mixingRatio, phFromH: phFromH,
    strongAcidPh: strongAcidPh, strongBasePh: strongBasePh, weakAcid: weakAcid, weakBase: weakBase,
    bufferPh: bufferPh, basicBufferPh: basicBufferPh, prepareBuffer: prepareBuffer, idealGas: idealGas,
    equivalence: equivalence, strongTitrationPh: strongTitrationPh, positive: positive, fraction: fraction
  };
  root.Kimyo = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : this);
