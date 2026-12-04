# -*- coding: utf-8 -*-
"""
Skript 3: Generátor prezentace (pptx) – doporučení pro trenéry.

Prezentace je postavená kolem doporučení: každý obsahový slide = jedno zjištění, jeden graf,
síla důkazu a co z toho plyne pro trenéra. Statistické metody jsou důkaz, ne kostra.

Všechna čísla se berou z vystupy/vysledky.json (zapisuje ho kody/02_analyza.py), grafy z vystupy/.
Pokud existuje prezentace/scenar_prezentace.md, vloží se text ke každému slidu do poznámek řečníka.

Spuštění (po skriptu 2):
    python kody/vytvor_prezentaci.py
"""
import json
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
VYSTUPY = ROOT / 'vystupy'
PPTX = ROOT / 'prezentace' / 'prezentace_strelecka_uspesnost.pptx'
SCENAR = ROOT / 'prezentace' / 'scenar_prezentace.md'
D = json.loads((VYSTUPY / 'vysledky.json').read_text(encoding='utf-8'))

CERNA = RGBColor(0x19, 0x19, 0x19)
SEDA = RGBColor(0x66, 0x66, 0x66)
SVETLA = RGBColor(0xE6, 0xE6, 0xE6)
PODKLAD = RGBColor(0xF4, 0xF6, 0xF8)
MODRA = RGBColor(0x25, 0x7D, 0xE0)
SILA = {'silný': RGBColor(0x00, 0x8A, 0x17), 'střední': RGBColor(0xC9, 0x7A, 0x00),
        'nedoloženo': RGBColor(0x8C, 0x8C, 0x8C)}

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
CELKEM = 12


# ------------------------------------------------------------------------------------------- formát
def cz(x, m=1):
    return ('{:.%df}' % m).format(float(x)).replace('.', ',')


def pp(p):
    return 'p < 0,001' if p < 0.001 else 'p = %s' % cz(p, 3)


def orr(r, m=2):
    return '%s× [%s–%s]' % (cz(r['pomer'], m), cz(r['IS_low'], m), cz(r['IS_high'], m))


# ------------------------------------------------------------------------------------------- prvky
def slide():
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    return s


def text(s, l, t, w, h, odstavce, velikost=16, barva=CERNA, tucne=False, zarovnani=PP_ALIGN.LEFT,
         kotva=MSO_ANCHOR.TOP, mezera=6):
    """odstavce: řetězec nebo seznam; položka může být (text, {'bold':..., 'size':..., 'color':...})."""
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = kotva
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, od in enumerate([odstavce] if isinstance(odstavce, (str, tuple)) else odstavce):
        txt, st = od if isinstance(od, tuple) else (od, {})
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = zarovnani
        p.space_after = Pt(mezera)
        # **tučně** uvnitř textu
        for j, kus in enumerate(re.split(r'\*\*', txt)):
            if not kus:
                continue
            r = p.add_run()
            r.text = kus
            r.font.size = Pt(st.get('size', velikost))
            r.font.bold = st.get('bold', tucne) or (j % 2 == 1)
            r.font.color.rgb = st.get('color', barva)
            r.font.name = 'Calibri'
    return tb


def obdelnik(s, l, t, w, h, barva):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = barva
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def zahlavi(s, n, nadpis, podnadpis=None):
    text(s, 0.6, 0.35, 12.1, 0.7, nadpis, velikost=28, tucne=True)
    if podnadpis:
        text(s, 0.6, 1.0, 12.1, 0.45, podnadpis, velikost=15, barva=SEDA)
    obdelnik(s, 0.6, 1.48, 12.13, 0.02, SVETLA)
    text(s, 11.9, 7.05, 0.9, 0.3, '%d / %d' % (n, CELKEM), velikost=10, barva=SEDA, zarovnani=PP_ALIGN.RIGHT)


def obrazek(s, soubor, l, t, max_w, max_h):
    cesta = VYSTUPY / soubor
    with Image.open(cesta) as im:
        w, h = im.size
    pomer = h / w
    sirka, vyska = (max_w, max_w * pomer) if max_w * pomer <= max_h else (max_h / pomer, max_h)
    s.shapes.add_picture(str(cesta), Inches(l + (max_w - sirka) / 2), Inches(t + (max_h - vyska) / 2),
                         Inches(sirka), Inches(vyska))


def panel(s, l, t, w, h, sila, data, doporuceni):
    """Pravý panel: síla důkazu, co říkají data, co dělat."""
    obdelnik(s, l, t, w, h, PODKLAD)
    stitek = obdelnik(s, l + 0.25, t + 0.25, 2.3, 0.4, SILA[sila])
    stitek.text_frame.text = 'důkaz: %s' % sila
    for r in stitek.text_frame.paragraphs[0].runs:
        r.font.size, r.font.bold, r.font.color.rgb = Pt(13), True, RGBColor(0xFF, 0xFF, 0xFF)
    text(s, l + 0.25, t + 0.85, w - 0.5, 0.35, 'Co říkají data', velikost=14, tucne=True, barva=SEDA)
    text(s, l + 0.25, t + 1.2, w - 0.5, h * 0.45, data, velikost=14, mezera=5)
    text(s, l + 0.25, t + 1.25 + h * 0.45, w - 0.5, 0.35, 'Pro trenéra', velikost=14, tucne=True, barva=MODRA)
    text(s, l + 0.25, t + 1.6 + h * 0.45, w - 0.5, h * 0.4, doporuceni, velikost=14, mezera=5)


# ------------------------------------------------------------------------------------------- data
V, CH, SH, ZK, MD, ST, HR, RB = (D[k] for k in ('vzorek', 'chybi', 'shluky', 'zakonceni', 'modely', 'struktura',
                                                'strelci', 'robustnost'))
GOL = MD['gol']
TAB = SH['tabulka']
VAR = {(r['varianta'], r['efekt']): r for r in RB['varianty']}
BEZ, MI, KONS = 'bez Rosse Barkleyho', 'všechny střely, vícenásobná imputace polohy', 'úplná data, konzervativní SE'
d10 = SH['prahy']['0.1']

# 1 ---------------------------------------------------------------------------------------- titul
s = slide()
obdelnik(s, 0, 0, 0.35, 7.5, MODRA)
text(s, 1.0, 2.0, 11, 1.2, 'Odkud střílet a odkud raději přihrát', velikost=40, tucne=True)
text(s, 1.0, 3.1, 11, 0.8, 'Doporučení pro trenéry z %s střel hráčů Aston Villy' % cz(V['n_vse'], 0),
     velikost=22, barva=SEDA)
text(s, 1.0, 5.4, 11, 1.2, ['Semestrální projekt – Vícerozměrné statistické metody (VMM), VUT v Brně, 2026/27',
                            'Data: understat.com'], velikost=14, barva=SEDA)

# 2 ---------------------------------------------------------------------------------------- data
s = slide()
zahlavi(s, 2, 'Co máme v datech', 'Kariérní střely 12 hráčů kádru Aston Villy 2020/21, roky %d–%d' % tuple(V['roky']))
text(s, 0.6, 1.8, 6.0, 5.0, [
    ('Vzorek', {'bold': True, 'color': SEDA, 'size': 15}),
    '**%s** střel, z toho **%s** gólů (vlastní góly vyřazeny)' % (cz(CH['n_celkem'], 0), cz(CH['goly_celkem'], 0)),
    'Pro každou střelu: poloha, xG understatu, typ zakončení, akce před střelou, herní situace, hráč',
    'Kluby, za které hráči stříleli: %s' % ', '.join('%s %d' % kv for kv in V['tymy'].items()),
    ('Odvozené proměnné', {'bold': True, 'color': SEDA, 'size': 15}),
    'Hřiště 105 × 68 m → **vzdálenost** od středu branky, **úhel**, pod kterým střelec vidí branku, a **boční '
    'odchylka** od osy',
    'Penalty (%d) vyřazeny – jiný typ zakončení' % V['penalty'],
], velikost=16)
obdelnik(s, 7.0, 1.8, 5.73, 4.9, PODKLAD)
text(s, 7.25, 2.0, 5.3, 4.6, [
    ('Problém: chybějící souřadnice', {'bold': True, 'size': 17}),
    '**%s** střel nemá X nebo Y – mezi nimi **%s** z %s gólů (30 %%)' % (cz(CH['n'], 0), cz(CH['goly'], 0),
                                                                        cz(CH['goly_celkem'], 0)),
    'Chybění nezávisí na výsledku střely (%s), ale mírně na hráči (%s)' % (pp(CH['p']['result']), pp(CH['p']['player'])),
    'U %s z %s chybí jen jedna souřadnice a xG mají všechny' % (cz(CH['n'] - CH['chybi_obe'], 0), cz(CH['n'], 0)),
    ('Řešení', {'bold': True, 'size': 17}),
    'Prostorové metody na **%s** střelách se souřadnicemi; závěry ověřené na **všech %s** střelách po vícenásobné '
    'imputaci polohy (chyba odhadu vzdálenosti %s–%s m)' % (cz(V['n_op'], 0), cz(RB['n_vse'], 0),
                                                           cz(CH['validace']['Y']['mae_m']),
                                                           cz(CH['validace']['X']['mae_m'])),
], velikost=15)

# 3 ---------------------------------------------------------------------------------------- postup
s = slide()
zahlavi(s, 3, 'Jak jsme postupovali', 'Každá metoda odpovídá na jednu otázku – a vede k doporučení')
radky = [
    ('Diagnostika', 'Shapiro-Wilk, Henze-Zirkler, Levene', 'Normalita ani shoda rozptylů neplatí → robustní metody'),
    ('Struktura polohy', 'Spearman, PCA, faktorová analýza', 'Hloubka, nebo šířka?'),
    ('Typy pozic', 'Wardovo shlukování, K-means', 'Odkud se vyplatí střílet?'),
    ('Typ zakončení', 'Boxův M, MANOVA, Games-Howell', 'Liší se hlava a noha?'),
    ('Model gólu', 'Logistická regrese, křížová validace', 'Co rozhoduje ze stejného místa?'),
    ('Střelci', 'Kruskal-Wallis uvnitř rolí', 'Komu dát zpětnou vazbu?'),
    ('Robustnost', 'Imputace, bez Barkleyho, Holm', 'Platí to i jinak?'),
]
for i, (krok, met, ot) in enumerate(radky):
    y = 1.8 + i * 0.72
    obdelnik(s, 0.6, y, 12.13, 0.62, PODKLAD if i % 2 == 0 else RGBColor(0xFF, 0xFF, 0xFF))
    text(s, 0.75, y + 0.1, 2.6, 0.5, krok, velikost=16, tucne=True)
    text(s, 3.4, y + 0.1, 4.6, 0.5, met, velikost=15, barva=SEDA)
    text(s, 8.1, y + 0.1, 4.6, 0.5, ot, velikost=15)
text(s, 0.6, 6.95, 11, 0.4, 'xG (model understatu) slouží jen ke srovnání – doporučení stojí na skutečných gólech.',
     velikost=13, barva=SEDA)

# 4 ---------------------------------------------------------------------------------------- vzdálenost
s = slide()
zahlavi(s, 4, 'Hlavní zjištění: rozhoduje vzdálenost',
        'Skutečná konverze v pásmech vzdálenosti a logistická regrese gólu')
obrazek(s, 'graf_vzdalenost.png', 0.5, 1.65, 7.9, 5.3)
panel(s, 8.6, 1.7, 4.13, 5.3, 'silný', [
    'Každý metr navíc (při stejném úhlu a zakončení): šance na gól **%s×** (%s)'
    % (cz(VAR[(KONS, 'vzdálenost (+1 m)')]['pomer'], 2), pp(VAR[(KONS, 'vzdálenost (+1 m)')]['p'])),
    'Pod **10 %%** ve %s m, pod **5 %%** ve %s m' % (cz(d10), cz(SH['prahy']['0.05'])),
    'Platí i bez Barkleyho a po imputaci',
], ['Pravidlo do plánu: **střílet do %s m**' % cz(d10, 0)])

# 5 ---------------------------------------------------------------------------------------- typy pozic
s = slide()
zahlavi(s, 5, 'Doporučení 1: vybírejte pozici', 'Wardovo shlukování podle vzdálenosti, úhlu a boční odchylky')
obrazek(s, 'graf_typy_pozic.png', 0.5, 1.65, 7.9, 5.3)
b = TAB['blízko']
panel(s, 8.6, 1.7, 4.13, 5.3, 'silný', [
    '„Blízko“ (%s m): **%s %%** gólů' % (cz(b['prum_vzdalenost_m']), cz(b['konverze_pct'])),
    'Ostatní pozice: %s–%s %%' % (cz(min(TAB[k]['konverze_pct'] for k in TAB if k != 'blízko')),
                                  cz(max(TAB[k]['konverze_pct'] for k in TAB if k != 'blízko'))),
    '**%s %%** střel jde z podprůměrných pozic' % cz(SH['podil_slabe'], 0),
], ['Z „dálky – bok“ přihrávat', 'Hra 6 na 5: gól do %s m = 3 body' % cz(d10, 0),
    'Páka: až +%s %% gólů (horní mez)' % cz(100 * (SH['presun20'] / SH['prumer'] - 1), 0)])

# 6 ---------------------------------------------------------------------------------------- hloubka/šířka
s = slide()
F = ST['faktory']
zahlavi(s, 6, 'Doporučení 2: na osu – ale hlavně blíž', 'PCA a faktorová analýza (Varimax) polohy střely')
obrazek(s, 'graf_hloubka_sirka.png', 0.5, 1.9, 7.9, 4.5)
u, ub = VAR[(KONS, 'úhel (+10°)')], VAR[(BEZ, 'úhel (+10°)')]
panel(s, 8.6, 1.7, 4.13, 5.3, 'střední', [
    'Poloha má 2 osy: **hloubka** a **šířka** (%s %% rozptylu)' % cz(sum(ST['var'][:2]), 0),
    'Hloubka: **%s×** na 1 SD; šířka %s' % (cz(F['hloubka']['OR_na_1SD'], 2), pp(F['sirka']['p'])),
    'Úhel +10°: %s, bez Barkleyho %s' % (orr(u), pp(ub['p'])),
], ['Z ostrého úhlu stáhnout míč před branku', 'Úhel pomáhá, ale až po přiblížení'])

# 7 ---------------------------------------------------------------------------------------- hlava
s = slide()
H = GOL['hlava (vs. pravá noha)']
T4 = ZK['tabulka']
zahlavi(s, 7, 'Doporučení 4: hlavička jako speciál, ne hlavní plán', 'MANOVA polohy a model gólu podle typu zakončení')
obrazek(s, 'graf_zakonceni.png', 0.5, 1.9, 7.9, 4.5)
panel(s, 8.6, 1.7, 4.13, 5.3, 'střední', [
    'Hlavičky jdou z %s m, nohy z %s–%s m (Pillai %s)' % (
        cz(T4['Head']['prum_vzdalenost_m']), cz(T4['LeftFoot']['prum_vzdalenost_m']),
        cz(T4['RightFoot']['prum_vzdalenost_m']), pp(ZK['pillai'][1])),
    'Ze stejného místa: **%s** (%s)' % (orr(H), pp(H['p'])),
    'Bez Barkleyho %s; hlaviček jen %d' % (pp(VAR[(BEZ, 'hlava (vs. pravá noha)')]['p']), T4['Head']['pocet']),
], ['Když to jde, zakončit nohou', '15 min hlavičkový speciál', 'Hodnotit až po ~100 hlavičkách'])

# 8 ---------------------------------------------------------------------------------------- akce a situace
s = slide()
zahlavi(s, 8, 'Doporučení 3 a 5: přihrávky a standardky – data nerozhodují',
        'Ze stejného místa: skutečné góly (modře) vs. model understatu (oranžově)')
obrazek(s, 'graf_akce_situace.png', 0.5, 1.65, 7.9, 5.3)
roh = GOL['po rohu (vs. otevřená hra)']
panel(s, 8.6, 1.7, 4.13, 5.3, 'nedoloženo', [
    'Žádný efekt akce ani situace nepřežije Holmovu korekci',
    'Understat centry „trestá“, góly to nepotvrzují',
    'Rohy: %s gólů z %s střel – nejspíš série' % (cz(MD['situace']['FromCorner']['goly'], 0),
                                                 cz(MD['situace']['FromCorner']['pocet'], 0)),
], ['Centr hodnotit podle toho, kam dostane střelce', 'Cut-back zkoušet jako pokus a zapisovat'])

# 9 ---------------------------------------------------------------------------------------- střelci
s = slide()
U = HR['uvnitr']
zahlavi(s, 9, 'Doporučení 6: zpětná vazba uvnitř role', 'Kruskal-Wallis, jen otevřená hra')
obrazek(s, 'graf_strelci.png', 0.5, 1.65, 7.9, 5.3)
panel(s, 8.6, 1.7, 4.13, 5.3, 'střední', [
    'Velkou část rozdílů dělá role (%s)' % pp(HR['p_role']),
    'Křídla se neliší (%s)' % pp(U['křídlo']['p']),
    'Střední záložníci ano (**%s**)' % pp(U['střední záložník']['p']),
], ['Po zápase 1 řádek na hráče: střely, podíl zpoza vápna, xG, góly', 'Srovnávat se stejnou rolí'])

# 10 --------------------------------------------------------------------------------------- robustnost
s = slide()
zahlavi(s, 10, 'Platí to i jinak?', 'Tři klíčové efekty ve čtyřech variantách analýzy')
obrazek(s, 'graf_robustnost.png', 0.5, 1.75, 12.3, 3.9)
text(s, 0.6, 5.85, 12.1, 1.2, [
    '**Konzervativní chyby:** u každého koeficientu větší z klasické a shlukované podle hráče (12 hráčů, Barkley '
    '%s %% střel).' % cz(V['barkley_pct'], 0),
    '**Vzdálenost** drží všude → silný důkaz.  **Úhel a hlava** mají stabilní směr, ale bez Barkleyho ztrácejí '
    'průkaznost → střední.',
], velikost=15)

# 11 --------------------------------------------------------------------------------------- shrnutí
s = slide()
zahlavi(s, 11, 'Shrnutí pro trenéra')
obdelnik(s, 0.6, 1.8, 5.95, 4.95, RGBColor(0xEA, 0xF6, 0xEC))
text(s, 0.85, 1.95, 5.5, 4.7, [
    ('Dělat', {'bold': True, 'size': 22, 'color': SILA['silný']}),
    '**Střílet do %s m**, z dálky jen při volném prostoru' % cz(d10, 0),
    'Z ostrého úhlu stáhnout míč **před branku**',
    'Když to jde, zakončit **nohou**; hlavičky trénovat jako speciál',
    'Po zápase **1 řádek na hráče**, srovnání uvnitř role',
    'Sledovat **podíl střel z pozice „blízko“**',
], velikost=17, mezera=10)
obdelnik(s, 6.78, 1.8, 5.95, 4.95, RGBColor(0xFB, 0xEE, 0xE8))
text(s, 7.03, 1.95, 5.5, 4.7, [
    ('Nedělat', {'bold': True, 'size': 22, 'color': RGBColor(0xC5, 0x30, 0x30)}),
    'Střílet z **„dálky – bok“** (%s %% gólů)' % cz(TAB['dálka – bok']['konverze_pct']),
    'Stavět plán na **sérii z rohů**',
    'Měnit typ přihrávky jen proto, že to říká **model xG**',
    'Srovnávat **stopera se záložníkem**',
    'Hodnotit hlavičky na **48 pokusech**',
], velikost=17, mezera=10)

# 12 --------------------------------------------------------------------------------------- meze
s = slide()
zahlavi(s, 12, 'Meze a závěr')
text(s, 0.6, 1.8, 7.2, 5.0, [
    ('Co data neumí', {'bold': True, 'size': 17, 'color': SEDA}),
    '**Asociace, ne příčina** – nevíme, kde stáli obránci ani co by se stalo bez střely',
    '**Málo gólů** (%d se souřadnicemi, %d celkem) → slabší efekty jen „nedoloženo“' % (V['goly_op'], RB['goly_vse']),
    '**12 hráčů**, ne jeden tým v jedné sezóně',
    '**xG je cizí model** – jen pro srovnání',
    'Shluky jsou praktická typologie (silueta %s), ne přírodní skupiny' % cz(SH['silueta']['4'], 2),
], velikost=16, mezera=8)
obdelnik(s, 8.2, 1.8, 4.53, 5.0, PODKLAD)
text(s, 8.45, 2.0, 4.1, 4.6, [
    ('Hlavní sdělení', {'bold': True, 'size': 18}),
    'Góly se dávají **zblízka**. Největší rezerva týmu není v zakončení – hráči dávají %s gólu na 1 xG – ale ve '
    '**výběru místa**, odkud se střílí.' % cz(V['goly_op'] / V['xg_op'], 2),
    ('Děkujeme za pozornost', {'bold': True, 'size': 18, 'color': MODRA}),
], velikost=16, mezera=12)


# ------------------------------------------------------------------------------------------- poznámky
def poznamky():
    if not SCENAR.exists():
        return 0
    bloky = re.split(r'^## Slide (\d+)[^\n]*\n', SCENAR.read_text(encoding='utf-8'), flags=re.M)
    n = 0
    for cislo, telo in zip(bloky[1::2], bloky[2::2]):
        i = int(cislo) - 1
        if 0 <= i < len(prs.slides):
            cisty = re.sub(r'^\*.*?\*$', '', telo.strip(), flags=re.M).replace('**', '').strip()
            prs.slides[i].notes_slide.notes_text_frame.text = cisty.split('\n---')[0].strip()
            n += 1
    return n


if __name__ == '__main__':
    n_pozn = poznamky()
    PPTX.parent.mkdir(exist_ok=True)
    prs.save(PPTX)
    print('Prezentace uložena: %s (%d slidů, poznámky řečníka u %d)' % (PPTX, len(prs.slides), n_pozn))
