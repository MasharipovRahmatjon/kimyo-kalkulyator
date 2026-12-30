# Kimyo kalkulyatori

Kimyo öqituvçilari va talabalari uçun oçiq kodli kalkulyatorlar töplami: molyar massa, eritmalar, pH, bufer eritmalar, ideal gaz va titrlaş hisoblari.

Ikki xil foydalaniş mumkin:

- **Veb sahifa** (`docs/index.html`): heç narsa örnatmasdan brauzerda, telefonda ham işlaydi.
- **Python paketi va buyruqlar qatori** (`kimyo`): kompyuterda tez hisoblaş, öz skriptlaringizda foydalaniş.

Har bir natija bilan formula va oraliq qadamlar ham çiqadi, şuning uçun talaba hisobni özi tekşira oladi.

## Nimalarni hisoblaydi

| Böl | Hisoblar |
|---|---|
| Molyar massa | Formula böyiça M, element tarkibi va massa uluşlari. Qavslar `( ) [ ] { }` va gidratlar (`CuSO4*5H2O`, `CuSO4·5H2O`, `CuSO4.5H2O`) qabul qilinadi |
| Eritmalar | Molyar va normal konsentratsiya, eritma tayyorlaş uçun modda massasi, massa uluşi, molyallik, uluş ↔ molyarlik (ziçlik orqali), suyultiriş c₁V₁ = c₂V₂, ikki eritmani aralaştiriş («xoç» usuli) |
| pH | Kuçli kislota va asos, kuçsiz kislota va asos (Ka/pKa, Kb/pKb), dissotsilaniş darajasi |
| Bufer | Henderson–Hasselbalx tenglamasi, asosli bufer, berilgan pH li bufer tayyorlaş, kuçli kislota yoki asos qöşilgandan keyingi pH |
| Gaz | pV = nRT dan istalgan kattalik, normal şaroitdagi hajm, ziçlikdan molyar massa |
| Titrlaş | Ekvivalentlar qonuni N₁V₁ = N₂V₂, kuçli kislota – kuçli asos titrlaş egri çiziği |

pH hisoblari aniq tenglamalar bilan bajariladi: suvning öz ionlaniši ham hisobga olinadi. Masalan, 1·10⁻⁸ M HCl uçun oddiy formula pH = 8 (asosli!) beradi, bu kalkulyator esa töğri qiymat 6,98 ni çiqaradi.

## Veb sahifa

`docs/index.html` faylini brauzerda oçing. Internet kerak emas, barça hisob sahifaning özida bajariladi.

GitHub'da Pages yoqilsa (Settings → Pages → Branch: `main`, papka: `/docs`), sahifa `https://<foydalanuvçi>.github.io/kimyo-kalkulyator/` manzilida oçiladi va havolani talabalarga yuboriş mumkin.

## Örnatiş

Python 3.8 yoki yangisi kerak. Boşqa kutubxona talab qilinmaydi.

```bash
git clone https://github.com/<foydalanuvçi>/kimyo-kalkulyator.git
cd kimyo-kalkulyator
pip install .
```

Örnatmasdan ham işlatiş mumkin: papka içida `python -m kimyo_kalkulyator ...`.

## Buyruqlar qatori: misollar

Buyruq va parametr nomlari klaviaturada oson yozilişi uçun maxsus harflarsiz yozilgan (`suyultirish`, `titrlash`). Yangi alifbodagi nomlar ham işlaydi: `suyultiriş`, `titrlaş`, `aralaştiriş`.

```bash
# Molyar massa va tarkib
kimyo massa "CuSO4*5H2O"

# 500 mL 0,1 M NaCl eritmasi uçun qança tuz kerak?
kimyo tayyorla --formula NaCl --molyarlik 0.1 --hajm-ml 500

# 1 L 0,1 N H2SO4 (z = 2)
kimyo tayyorla --formula H2SO4 --normallik 0.1 --z 2 --hajm-ml 1000

# 4 g NaOH 250 mL eritmada: molyarlik
kimyo molyarlik --formula NaOH --massa 4 --hajm-ml 250

# 300 g 5 % li eritma tayyorlaş
kimyo ulush --foiz 5 --eritma 300

# 96 % li H2SO4 (ρ = 1,84 g/mL) ning molyarligi
kimyo otkazish --formula H2SO4 --foiz 96 --zichlik 1.84

# 18 M kislotadan 1000 mL 0,5 M eritma: nimani böş qoldirsangiz, şu hisoblanadi
kimyo suyultirish --c1 18 --c2 0.5 --v2 1000

# 40 % li eritma va suvdan 500 g 10 % li eritma
kimyo aralashtirish --w1 40 --w2 0 --w 10 --jami 500

# 0,1 M sirka kislota (pKa = 4,76)
kimyo ph --tur kuchsiz-kislota --c 0.1 --pk 4.76

# 0,1 M ammiak (Kb = 1,8·10⁻⁵)
kimyo ph --tur kuchsiz-asos --c 0.1 --k 1.8e-5

# Atsetat bufer va unga 0,01 mol NaOH qöşilganda
kimyo bufer --pka 4.76 --kislota 0.1 --tuz 0.1
kimyo bufer --pka 4.76 --kislota 0.1 --tuz 0.1 --kuchli-asos 0.01

# pH = 5,0 li 1 L 0,1 M atsetat bufer tayyorlaş
kimyo bufer-tayyorla --pka 4.76 --ph 5 --c 0.1 --hajm-ml 1000 --m-kislota 60.05 --m-tuz 82.03

# 25 °C va 101,325 kPa da 1 mol gaz hajmi
kimyo gaz --p 101.325 --n 1 --t-c 25

# Titrlaş: 25 mL 0,1 N kislotaga 20 mL asos ketdi, asos normalligi?
kimyo titrlash --n1 0.1 --v1 25 --v2 20

# Titrlaş egri çiziği jadvali
kimyo titrlash-egri --ca 0.1 --va 25 --cb 0.1 --qadam 2.5
```

Har bir buyruq haqida batafsil: `kimyo <buyruq> -h`.

Namuna natija:

```text
$ kimyo tayyorla --formula NaCl --molyarlik 0.1 --hajm-ml 500
m = c · V · M = 0.1 · 0.5 · 58.44 = 2.922 g
2.922 g moddani tortib, 500 mL li ölçov kolbasida ozroq suvda eriting va belgigaça suv qöşing.
```

## Python'da foydalaniş

```python
from kimyo_kalkulyator import molar_mass
from kimyo_kalkulyator import solutions, ph, buffer

molar_mass("K4[Fe(CN)6]")                    # 368.345
solutions.mass_for_molarity(0.1, 0.5, "NaCl") # 2.922 g
ph.weak_acid(0.1, pka=4.76)["ph"]             # 2.88
buffer.buffer_ph(4.76, base=0.2, acid=0.1)    # 5.06
```

Funksiya nomlari inglizça, izohlar va xato xabarlari özbekça. Birliklar: massa — g, hajm — L (buyruqlar qatori va veb sahifada mL), molyar massa — g/mol, ziçlik — g/mL, bosim — kPa, harorat — K.

## Testlar

```bash
pip install ".[test]"
pytest
```

Testlar darslik misollaridagi ma'lum qiymatlar bilan soliştiradi (masalan, 0,1 M CH₃COOH uçun pH 2,88, 96 % H₂SO₄ uçun 18,0 M). Node.js örnatilgan bölsa, veb sahifadagi JavaScript funksiyalari Python bilan bir xil natija berişi ham tekşiriladi.

## Çegaralar

- Hisoblar 25 °C uçun (Kw = 1·10⁻¹⁴).
- Kuçsiz kislota va asoslar bir negizli deb olinadi; köp negizli kislotalar (H₃PO₄ va h.k.) uçun faqat birinçi bosqiç hisobga olinadi.
- Faollik koeffitsiyentlari hisobga olinmaydi (ideal eritma).
- Atom massalari IUPAC standart qiymatlaridan olingan (`kimyo_kalkulyator/elements.py`).

Hisoblar ta'lim maqsadida tayyorlangan. Laboratoriyada muhim natijalarni ma'lumotnoma bilan soliştiring.

## Hissa qöşiş

Xato topsangiz yoki yangi kalkulyator taklif qilmoqçi bölsangiz, Issues böliminda yozing yoki pull request yuboring. Yangi funksiya uçun test qöşiş söraladi.

## Muallif va litsenziya

Muallif: Rahmatjon J. Masharipov, Urganç davlat pedagogika instituti, Tabiiy fanlar kafedrasi.

Litsenziya: MIT (`LICENSE` fayliga qarang).
