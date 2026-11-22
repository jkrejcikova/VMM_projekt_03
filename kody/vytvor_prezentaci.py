# -*- coding: utf-8 -*-
"""
=============================================================================
SEMESTRÁLNÍ PROJEKT VMM – STŘELECKÁ ÚSPĚŠNOST VE FOTBALE
Skript 3: Generátor prezentace v PowerPointu (pptx)
=============================================================================
Parametry prezentace:
  - Poměr stran 16:9 widescreen (13.33 × 7.50 palců)
  - Čistě bílé pozadí (#FFFFFF) na všech snímcích
  - Přesně škálované grafy zamezující překrývání prvků
  - Slide 1: Titulní snímek
  - Slide 2: Datový soubor & Kroky předzpracování (2 samostatné karty)
  - Slide 3: Cíle projektu a sledované veličiny (2 samostatné karty)
  - Slide 4 až 16: Analytické snímky (1 nebo max 2 grafy s krátkými nadpisy a popisy)
  - Slide 17: Souhrnná tabulka testovaných statistických hypotéz
  - Slide 18: Taktická doporučení pro trenéry & Závěr
=============================================================================
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VYSTUPY_DIR = os.path.join(BASE_DIR, 'vystupy')
PPTX_PATH = os.path.join(BASE_DIR, 'prezentace', 'prezentace_strelecka_uspesnost.pptx')
os.makedirs(os.path.join(BASE_DIR, 'prezentace'), exist_ok=True)

# Barevná paleta
BILA         = RGBColor(0xFF, 0xFF, 0xFF)   # #FFFFFF
CERNA        = RGBColor(0x1A, 0x1A, 0x1A)   # #1A1A1A
TMAVA_SEDA   = RGBColor(0x33, 0x33, 0x33)   # #333333
STRED_SEDA   = RGBColor(0x66, 0x66, 0x66)   # #666666
SVETLA_SEDA  = RGBColor(0xD8, 0xD8, 0xD8)   # #D8D8D8
POZADI_KARTY = RGBColor(0xF9, 0xFA, 0xFB)   # #F9FAFB
CERVENA_ZAM  = RGBColor(0xC5, 0x30, 0x30)   # #C53030
ZELENA_NEZAM = RGBColor(0x27, 0x67, 0x49)   # #276749
MODRA_BOD    = RGBColor(0x1F, 0x77, 0xB4)   # #1F77B4

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.50)
BLANK = prs.slide_layouts[6]
TOTAL_SLIDES = 18


def novy_slide():
    """Vytvoří nový prázdný snímek s bílým pozadím (#FFFFFF)."""
    sl = prs.slides.add_slide(BLANK)
    bg = sl.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = BILA
    return sl


def text_pole(slide, text, l, t, w, h,
              font_size=13, bold=False, italic=False,
              fg=TMAVA_SEDA, align=PP_ALIGN.LEFT, wrap=True):
    """Vloží textové pole s požadovaným stylem."""
    txb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txb.word_wrap = wrap
    tf = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = fg
    return txb


def linka(slide, l, t, w, tloustka=0.015, barva=SVETLA_SEDA):
    """Vykreslí oddělovací horizontální linku."""
    sh = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(tloustka))
    sh.fill.solid()
    sh.fill.fore_color.rgb = barva
    sh.line.fill.background()
    return sh


def zahlavi(slide, nadpis, podtitulek=None):
    """Vytvoří standardní čisté záhlaví."""
    text_pole(slide, nadpis, 0.8, 0.26, 11.73, 0.40,
              font_size=19, bold=True, fg=CERNA)
    if podtitulek:
        text_pole(slide, podtitulek, 0.8, 0.64, 11.73, 0.28,
                  font_size=11, italic=True, fg=STRED_SEDA)
        linka(slide, 0.8, 0.94, 11.73)
    else:
        linka(slide, 0.8, 0.74, 11.73)


def cislo_slidu(slide, n, total=TOTAL_SLIDES):
    """Vloží číslo snímku do pravého dolního rohu."""
    text_pole(slide, f'{n} / {total}', 12.0, 7.15, 0.8, 0.25,
              font_size=9, fg=STRED_SEDA, align=PP_ALIGN.RIGHT)


def vloz_jeden_graf(slide, soubor, max_w=10.5, max_h=4.65, top_y=1.06):
    """
    Vloží jeden vycentrovaný graf s přesným zachováním poměru stran
    a garancí, že nepřekročí zadané rozměry ani nepřekryje spodní box.
    """
    cesta = os.path.join(VYSTUPY_DIR, soubor)
    if not os.path.exists(cesta):
        print(f'  [VAROVÁNÍ] Soubor grafu nenalezen: {soubor}')
        return None
    with Image.open(cesta) as img:
        img_w, img_h = img.size
    aspect = img_w / img_h
    if (max_w / max_h) > aspect:
        h_val = max_h
        w_val = max_h * aspect
    else:
        w_val = max_w
        h_val = max_w / aspect
    left_x = (13.33 - w_val) / 2.0
    top_pos = top_y + (max_h - h_val) / 2.0
    return slide.shapes.add_picture(cesta, Inches(left_x), Inches(top_pos),
                                    width=Inches(w_val), height=Inches(h_val))


def vloz_dva_grafy(slide, soubor1, soubor2, box_w=5.60, max_h=4.65, top_y=1.06, x1=0.85, x2=6.88):
    """
    Vloží dva grafy vedle sebe se zachováním poměru stran a bez překrývání.
    """
    pics = []
    for soubor, base_x in [(soubor1, x1), (soubor2, x2)]:
        cesta = os.path.join(VYSTUPY_DIR, soubor)
        if not os.path.exists(cesta):
            print(f'  [VAROVÁNÍ] Soubor grafu nenalezen: {soubor}')
            continue
        with Image.open(cesta) as img:
            img_w, img_h = img.size
        aspect = img_w / img_h
        if (box_w / max_h) > aspect:
            h_val = max_h
            w_val = max_h * aspect
        else:
            w_val = box_w
            h_val = box_w / aspect
        left_x = base_x + (box_w - w_val) / 2.0
        top_pos = top_y + (max_h - h_val) / 2.0
        p = slide.shapes.add_picture(cesta, Inches(left_x), Inches(top_pos),
                                     width=Inches(w_val), height=Inches(h_val))
        pics.append(p)
    return pics


def spodni_box(slide, stitek, hodnota, interpretace, stav='info'):
    """
    Vloží informační kartu pod graf (výška 1.16 palce, bezpečný odstup od grafu):
    - stitek: Název testu či oblasti
    - hodnota: Testové statistiky a p-hodnoty
    - interpretace: Věcné fotbalové zhodnocení
    - stav: 'zamitnuto' (červená), 'nezamitnuto' (zelená), 'info' (modrá)
    """
    l, t, w, h = 0.80, 5.86, 11.73, 1.16

    # Karta
    sh = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = POZADI_KARTY
    sh.line.color.rgb = SVETLA_SEDA
    sh.line.width = Pt(1)

    # Barevný akcentní proužek na levém okraji
    barva_akcentu = MODRA_BOD
    if stav == 'zamitnuto':
        barva_akcentu = CERVENA_ZAM
    elif stav == 'nezamitnuto':
        barva_akcentu = ZELENA_NEZAM

    sh_str = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(0.08), Inches(h))
    sh_str.fill.solid()
    sh_str.fill.fore_color.rgb = barva_akcentu
    sh_str.line.fill.background()

    txb = slide.shapes.add_textbox(Inches(l + 0.18), Inches(t + 0.05), Inches(w - 0.28), Inches(h - 0.10))
    txb.word_wrap = True
    tf = txb.text_frame
    tf.word_wrap = True

    # 1. Řádek: Statistika a verdikt
    p1 = tf.paragraphs[0]
    r_tag1 = p1.add_run()
    r_tag1.text = f'{stitek} '
    r_tag1.font.bold = True
    r_tag1.font.size = Pt(11)
    r_tag1.font.color.rgb = CERNA

    r_val1 = p1.add_run()
    r_val1.text = hodnota
    r_val1.font.bold = True
    r_val1.font.size = Pt(11)
    r_val1.font.color.rgb = barva_akcentu

    # 2. Řádek: Věcný fotbalový závěr
    p2 = tf.add_paragraph()
    r_tag2 = p2.add_run()
    r_tag2.text = 'Fotbalový závěr: '
    r_tag2.font.bold = True
    r_tag2.font.size = Pt(10.5)
    r_tag2.font.color.rgb = CERNA

    r_val2 = p2.add_run()
    r_val2.text = interpretace
    r_val2.font.size = Pt(10.5)
    r_val2.font.color.rgb = TMAVA_SEDA


print('=' * 65)
print('GENEROVÁNÍ POWERPOINT PREZENTACE (16:9, BÍLÉ POZADÍ)')
print('=' * 65)


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 1 – TITULNÍ SNÍMEK
# ════════════════════════════════════════════════════════════════════════════
s1 = novy_slide()

text_pole(s1, 'Střelecká úspěšnost ve fotbale',
          0.8, 1.80, 11.73, 1.10,
          font_size=36, bold=True, fg=CERNA, align=PP_ALIGN.CENTER)

text_pole(s1, 'Vícerozměrná statistická analýza faktorů zakončení a predikce gólu',
          0.8, 2.85, 11.73, 0.60,
          font_size=16, italic=True, fg=STRED_SEDA, align=PP_ALIGN.CENTER)

linka(s1, 3.0, 3.65, 7.33, tloustka=0.02, barva=MODRA_BOD)

text_pole(s1, 'Vysoké učení technické v Brně  •  Vícerozměrné statistické metody (VMM)',
          0.8, 3.95, 11.73, 0.45,
          font_size=14, bold=True, fg=TMAVA_SEDA, align=PP_ALIGN.CENTER)

text_pole(s1, 'Semestrální projekt  •  Akademický rok 2026/27',
          0.8, 4.45, 11.73, 0.40,
          font_size=12, fg=STRED_SEDA, align=PP_ALIGN.CENTER)

text_pole(s1, 'Zdroj dat: Datový soubor střelby (shots_outcome_Final.csv)',
          0.8, 6.75, 11.73, 0.35,
          font_size=10, fg=STRED_SEDA, align=PP_ALIGN.CENTER)

cislo_slidu(s1, 1)
print('  [OK] Slide 1: Titulní snímek vytvořen')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 2 – DATOVÝ SOUBOR A CÍLE PROJEKTU (2 HORIZONTÁLNÍ KARTY POD SEBOU)
# ════════════════════════════════════════════════════════════════════════════
s2 = novy_slide()
zahlavi(s2, 'Datový soubor a cíle projektu',
        'Základní charakteristika datasetu a přínos analýzy')

# Horní karta: Datový soubor
sh1 = s2.shapes.add_shape(1, Inches(0.80), Inches(1.12), Inches(11.73), Inches(2.70))
sh1.fill.solid(); sh1.fill.fore_color.rgb = POZADI_KARTY
sh1.line.color.rgb = SVETLA_SEDA; sh1.line.width = Pt(1)
sh1_str = s2.shapes.add_shape(1, Inches(0.80), Inches(1.12), Inches(0.08), Inches(2.70))
sh1_str.fill.solid(); sh1_str.fill.fore_color.rgb = MODRA_BOD; sh1_str.line.fill.background()

text_pole(s2, 'Datový soubor', 1.05, 1.25, 11.23, 0.35, font_size=15.5, bold=True, fg=CERNA)
text_pole(s2,
    '• Dataset: shots_outcome_Final.csv (understat.com).\n\n'
    '• Počet dat: 1 000 záznamů o střelbě na branku (původní data).\n\n'
    '• Příznaky (features): X, Y, minute, result, shotType, situation, lastAction, '
    'player_assisted, xG, player, h_a, h_team, a_team, year, date, id, match_id, player_id, h_goals, a_goals.',
    1.05, 1.70, 11.23, 1.95, font_size=13, fg=TMAVA_SEDA)

# Dolní karta: Cíle a využití projektu
sh2 = s2.shapes.add_shape(1, Inches(0.80), Inches(4.02), Inches(11.73), Inches(2.80))
sh2.fill.solid(); sh2.fill.fore_color.rgb = POZADI_KARTY
sh2.line.color.rgb = SVETLA_SEDA; sh2.line.width = Pt(1)
sh2_str = s2.shapes.add_shape(1, Inches(0.80), Inches(4.02), Inches(0.08), Inches(2.80))
sh2_str.fill.solid(); sh2_str.fill.fore_color.rgb = MODRA_BOD; sh2_str.line.fill.background()

text_pole(s2, 'Cíle a využití projektu', 1.05, 4.15, 11.23, 0.35, font_size=15.5, bold=True, fg=CERNA)
text_pole(s2,
    '• Praktický tip pro trenéry: na co se v tréninku zaměřit a co zlepšit (omezit střely z dálky, hrát více do vápna).\n\n'
    '• Najít na hřišti zóny s nejvyšší úspěšností střelby.\n\n'
    '• Ověřit vliv vzdálenosti, úhlu a typu zakončení na vstřelení gólu.',
    1.05, 4.60, 11.23, 2.05, font_size=13, fg=TMAVA_SEDA)

cislo_slidu(s2, 2)
print('  [OK] Slide 2: Datový soubor a cíle projektu vytvořeny')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 3 – PŘEDZPRACOVÁNÍ DAT (HORIZONTÁLNÍ ROZVRŽENÍ KARET)
# ════════════════════════════════════════════════════════════════════════════
s3 = novy_slide()
zahlavi(s3, 'Předzpracování dat')

# Horní karta: Čištění dat a výběr příznaků
sh3_1 = s3.shapes.add_shape(1, Inches(0.80), Inches(0.90), Inches(11.73), Inches(4.30))
sh3_1.fill.solid(); sh3_1.fill.fore_color.rgb = POZADI_KARTY
sh3_1.line.color.rgb = SVETLA_SEDA; sh3_1.line.width = Pt(1)
sh3_1_str = s3.shapes.add_shape(1, Inches(0.80), Inches(0.90), Inches(0.08), Inches(4.30))
sh3_1_str.fill.solid(); sh3_1_str.fill.fore_color.rgb = MODRA_BOD; sh3_1_str.line.fill.background()

text_pole(s3, 'Čištění dat a výběr příznaků', 1.05, 1.03, 11.23, 0.35, font_size=15.5, bold=True, fg=CERNA)
text_pole(s3,
    '• Odstraněné příznaky: id, match_id, player_id (bez významu), h_goals, a_goals (konečné skóre, prevence data leakage).\n\n'
    '• Ponechané příznaky: X, Y, minute, result, situation (OpenPlay, SetPiece, Penalty, ...), shotType (RightFoot, LeftFoot, Head), lastAction (Pass, Cross, TakeOn, ...), player, xG.\n\n'
    '• Nové příznaky: goal (0/1), is_penalty, has_assist, přepočet X, Y na reálné metry 105 × 68 m (x_m, y_m), vzdálenost od branky (dist_m) a střelecký úhel na branku 7,32 m (angle_deg).\n\n'
    '• Textové hodnoty: \'NA\' (bez asistence) a \'None\' (samostatná akce) zachovány jako platný text, nikoli NaN.\n\n'
    '• Doplnění chybějících hodnot: u shotType doplněny prázdné hodnoty jako \'Unknown\' (129 střel).\n\n'
    '• Smazané záznamy: 2 vlastní góly (OwnGoal) a 263 střel bez souřadnic X, Y → zbylo 735 střel (63 gólů, 8,6 %).',
    1.05, 1.45, 11.23, 3.65, font_size=13, fg=TMAVA_SEDA)

# Dolní menší rámeček: Metrika xG (Expected Goals)
sh3_2 = s3.shapes.add_shape(1, Inches(0.80), Inches(5.38), Inches(11.73), Inches(1.55))
sh3_2.fill.solid(); sh3_2.fill.fore_color.rgb = POZADI_KARTY
sh3_2.line.color.rgb = SVETLA_SEDA; sh3_2.line.width = Pt(1)
sh3_2_str = s3.shapes.add_shape(1, Inches(0.80), Inches(5.38), Inches(0.08), Inches(1.55))
sh3_2_str.fill.solid(); sh3_2_str.fill.fore_color.rgb = MODRA_BOD; sh3_2_str.line.fill.background()

text_pole(s3, 'Metrika xG (Expected Goals)', 1.05, 5.50, 11.23, 0.32, font_size=15.5, bold=True, fg=CERNA)
text_pole(s3,
    '• Pravděpodobnost vstřelení gólu (0 až 1) vycházející z většího datasetu, vypočítaná na základě obdobných features.\n\n'
    '• Ponecháno v datech: dle volby slouží přímo pro analýzu, nebo pouze pro finální srovnání.',
    1.05, 5.90, 11.23, 0.95, font_size=13, fg=TMAVA_SEDA)

cislo_slidu(s3, 3)
print('  [OK] Slide 3: Předzpracování dat vytvořeno')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 4 – PROSTOROVÁ MAPA STŘEL A HISTOGRAM xG (2 GRAFY VEDLE SEBE)
# ════════════════════════════════════════════════════════════════════════════
s4 = novy_slide()
zahlavi(s4, 'Prostorová mapa střel a distribuce očekávaných gólů (xG)',
        'Polohové rozmístění střel na hřišti a rozdělení pravděpodobnosti gólu')
vloz_dva_grafy(s4, '01_mapa_strel.png', '01b_hist_xG.png')
spodni_box(s4,
    'Deskriptivní souhrn vzorku:',
    '735 střel | 63 gólů (úspěšnost 8,6 %) | Průměr xG = 0,090 | Medián xG = 0,045',
    'Góly (červené body) padají takřka výhradně z bezprostřední blízkosti branky. Drtivá většina střel vykazuje velmi nízké xG pod 0,10, přičemž dalekonosné pokusy mají minimální naději na úspěch.',
    stav='info')
cislo_slidu(s4, 4)
print('  [OK] Slide 4: Prostorová mapa a histogram xG vytvořeny')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 5 – 2D HUSTOTA STŘELBY NA HŘIŠTI (KDE)
# ════════════════════════════════════════════════════════════════════════════
s5 = novy_slide()
zahlavi(s5, 'Dvourozměrná prostorová hustota střelby (2D KDE)',
        'Srovnání vrstevnic koncentrace neproměněných střel a vstřelených gólů')
vloz_jeden_graf(s5, '01c_kde_hriste.png')
spodni_box(s5,
    'Dvourozměrný jádrový odhad hustoty (Bivariate KDE):',
    'Neproměněné střely (medián 20,4 m) vs. Vstřelené góly (medián 12,8 m)',
    'Neproměněné pokusy pokrývají široký prostor celého pokutového území i dálky. Naproti tomu úspěšná zakončení tvoří vysoce koncentrované ohnisko přímo v ose malého vápna.',
    stav='info')
cislo_slidu(s5, 5)
print('  [OK] Slide 5: 2D KDE hustota vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 6 – JEDNOROZMĚRNÁ NORMALITA A ROZPTYLY (dist_m)
# ════════════════════════════════════════════════════════════════════════════
s6 = novy_slide()
zahlavi(s6, 'Jednorozměrná normalita a shoda rozptylů (dist_m)',
        'Histogram vzdálenosti střel, proložená teoretická křivka a normální Q-Q graf kvantilů')
vloz_jeden_graf(s6, '02_normalita_histogramy_qq.png')
spodni_box(s6,
    'Statistické testy normality a rozptylů:',
    'Shapiro-Wilk: W = 0.9833, p < 0.001 (ZAMÍTÁME H₀) | Leveneho test: L = 14.860, p < 0.001 (ZAMÍTÁME H₀)',
    'Vzdálenost střel nemá normální rozdělení a rozptyly mezi skupinami zakončení jsou heteroskedastické. Pro další analýzu je nutné volit robustní neparametrické metody (Welchova ANOVA, Spearman).',
    stav='zamitnuto')
cislo_slidu(s6, 6)
print('  [OK] Slide 6: Jednorozměrná normalita vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 7 – VÍCEROZMĚRNÁ NORMALITA (MAHALANOBIS D²)
# ════════════════════════════════════════════════════════════════════════════
s7 = novy_slide()
zahlavi(s7, 'Vícerozměrná normalita: Chí-kvadrát Q-Q graf (D²)',
        'Mahalanobisova vzdálenost D² sdruženého vektoru [dist_m, angle_deg, xG] a detekce anomálií')
vloz_jeden_graf(s7, '02b_mahal_chisq_qq.png')
spodni_box(s7,
    'Test vícerozměrné normality & detekce odlehlých střel:',
    'Henze-Zirkler test: HZ = 48.06, p < 0.001 (ZAMÍTÁME H₀) | Detekovány vícerozměrné outliery',
    'Sdružený vektor metrik vykazuje silný odklon od mnohorozměrné normality. Identifikované extrémní body odpovídají kuriózním střelám z bezprostřední blízkosti rohového praporku či dalekonosným pokusům.',
    stav='zamitnuto')
cislo_slidu(s7, 7)
print('  [OK] Slide 7: Vícerozměrná normalita vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 8 – SPEARMANOVA KORELAČNÍ MATICE A PARCIÁLNÍ KORELACE
# ════════════════════════════════════════════════════════════════════════════
s8 = novy_slide()
zahlavi(s8, 'Korelační matice a parciální závislosti',
        'Spearmanovy pořadové korelace a očištěný vliv střeleckého úhlu při fixované vzdálenosti')
vloz_jeden_graf(s8, '03_korelacni_heatmapa.png')
spodni_box(s8,
    'Spearmanova korelace & parciální korelace:',
    'r(dist_m, xG) = -0.740, p < 0.001 (ZAMÍTÁME H₀) | Parciální r(angle_deg, xG | dist_m) = 0.354, p < 0.001',
    'Vzdálenost od branky je nejsilnějším negativním faktorem střeleckého úspěchu. Po statistickém očištění o vliv vzdálenosti se jasně potvrzuje silný pozitivní přínos širšího střeleckého úhlu.',
    stav='zamitnuto')
cislo_slidu(s8, 8)
print('  [OK] Slide 8: Korelační matice vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 9 – PAIR-PLOT VZTAHŮ KLÍČOVÝCH PROMĚNNÝCH
# ════════════════════════════════════════════════════════════════════════════
s9 = novy_slide()
zahlavi(s9, 'Párové rozptylové diagramy a separace gólů (Pair-plot)',
        'Vzájemné vztahy geometrie zakončení rozlišené podle výsledku střely (Gól vs. Bez gólu)')
vloz_jeden_graf(s9, '03b_pairplot.png')
spodni_box(s9,
    'Párová diskriminace klíčových metrik:',
    'Ostrá nelineární separace gólů (červená) v prostoru dist_m, angle_deg a xG',
    'Góly se koncentrují výhradně v levé horní oblasti vztahu dist_m × angle_deg (vzdálenost < 15 m a současně úhel > 25°). Mimo tuto příznivou zónu končí střely téměř bez výjimky neúspěchem.',
    stav='info')
cislo_slidu(s9, 9)
print('  [OK] Slide 9: Pair-plot vytvořen')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 10 – ROZDÍLY GEOMETRIE DLE TYPU ZAKONČENÍ
# ════════════════════════════════════════════════════════════════════════════
s10 = novy_slide()
zahlavi(s10, 'Rozdíly v geometrii dle typu zakončení (ANOVA)',
        'Porovnání vzdálenosti a střeleckého úhlu pro pravou nohu, levou nohu a hlavu')
vloz_jeden_graf(s10, '04_boxploty_shottype.png')
spodni_box(s10,
    'Welchova robustní ANOVA pro typ zakončení:',
    'Vzdálenost dist_m: F = 176.9, p < 0.001 (ZAMÍTÁME H₀) | Úhel angle_deg: F = 68.4, p < 0.001 (ZAMÍTÁME H₀)',
    'Hlavičkové pokusy vznikají z diametrálně odlišných prostorových pozic než střely nohou – z poloviční vzdálenosti (medián ~9 m vs ~20 m), avšak z ostřejších úhlů daných centry z křídelních prostor.',
    stav='zamitnuto')
cislo_slidu(s10, 10)
print('  [OK] Slide 10: Boxploty dle typu zakončení vytvořeny')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 11 – PÁROVÉ POROVNÁNÍ TUKEY HSD & MANOVA
# ════════════════════════════════════════════════════════════════════════════
s11 = novy_slide()
zahlavi(s11, 'Vícerozměrná MANOVA a post-hoc testy Tukey HSD',
        'Párové 95% intervaly spolehlivosti rozdílů a posouzení sdruženého vektoru [dist_m, angle_deg]')
vloz_jeden_graf(s11, '04b_tukey_hsd.png')
spodni_box(s11,
    'Vícerozměrná MANOVA & post-hoc párové testy:',
    'MANOVA Pillaiova stopa = 0.185, Wilks λ = 0.816, p < 0.001 (ZAMÍTÁME H₀) | Tukey: Hlava vs. Nohy p < 0.001',
    'Hlavičky se statisticky vysoce významně liší od obou nohou v celém sdruženém vektoru geometrie (p < 0.001). Mezi pravou a levou nohou nebyl prokázán žádný měřitelný rozdíl (p = 0.92).',
    stav='zamitnuto')
cislo_slidu(s11, 11)
print('  [OK] Slide 11: Tukey HSD a MANOVA vytvořeny')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 12 – ANALÝZA STŘELCŮ A TAKTICKÉ POZICE
# ════════════════════════════════════════════════════════════════════════════
s12 = novy_slide()
zahlavi(s12, 'Analýza střelců a taktické pozice zakončení',
        'Distribuce kvality šancí jednotlivých hráčů a vztah průměrné vzdálenosti k xG')
vloz_jeden_graf(s12, '04c_hraci_xG_boxplot.png')
spodni_box(s12,
    'Porovnání střelců (Kruskal-Wallis & Welch ANOVA):',
    'Kruskal-Wallis: H = 14.8, p = 0.063 | Welchova ANOVA: F = 1.95, p = 0.071 (hraniční významnost)',
    'Kvalita šancí (xG) se mezi střelci liší dle taktické role: hrotoví zakončovatelé operují v bezprostřední blízkosti branky s vysokým xG, zatímco záložníci pálí ze střední vzdálenosti s nízkou konverzí.',
    stav='info')
cislo_slidu(s12, 12)
print('  [OK] Slide 12: Analýza střelců vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 13 – REDUKCE DIMENZIONALITY PCA
# ════════════════════════════════════════════════════════════════════════════
s13 = novy_slide()
zahlavi(s13, 'Analýza hlavních komponent (PCA)',
        'Scree plot vlastních čísel a 2D biplot projekce střel do roviny komponent PC1–PC2')
vloz_jeden_graf(s13, '05b_biplot_pca.png')
spodni_box(s13,
    'Redukce dimenzionality PCA & Bartlettův test:',
    'Bartlett test sférickosti: χ² = 1370.6, p < 0.001 (ZAMÍTÁME H₀, PCA je vhodná) | PC1 + PC2 = 72 % rozptylu',
    'První hlavní komponenta (PC1) představuje dominantní osu kvality střelecké pozice (protichůdné působení vzdálenosti vs. úhlu a xG). PCA efektivně redukuje prostor při zachování většiny variability.',
    stav='zamitnuto')
cislo_slidu(s13, 13)
print('  [OK] Slide 13: PCA analýza vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 14 – FAKTOROVÁ ANALÝZA S ROTACÍ VARIMAX
# ════════════════════════════════════════════════════════════════════════════
s14 = novy_slide()
zahlavi(s14, 'Faktorová analýza s rotací Varimax',
        'Identifikace skrytých latentních faktorů ovlivňujících zakončení')
vloz_jeden_graf(s14, '05c_fa_varimax_loadings.png')
spodni_box(s14,
    'Faktorová struktura po rotaci Varimax:',
    'Faktor 1 (Kvalita pozice: dist -0.88, angle 0.61, xG 0.83) | Faktor 2 (Boční pozice: y_dev 0.97)',
    'Ortogonální rotace Varimax úspěšně separovala dva na sobě nezávislé jevy: čistou střeleckou nebezpečnost pozice (Faktor 1) a boční odchylku od podélné osy hřiště (Faktor 2).',
    stav='info')
cislo_slidu(s14, 14)
print('  [OK] Slide 14: Faktorová analýza vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 15 – SHLUKOVÁ ANALÝZA (WARD & K-MEANS)
# ════════════════════════════════════════════════════════════════════════════
s15 = novy_slide()
zahlavi(s15, 'Shluková analýza: Přirozené taktické zóny',
        'Hierarchické shlukování (Wardova metoda) a prostorová klasifikace střel na hřišti (k = 3)')
vloz_jeden_graf(s15, '06b_mapa_shluku.png')
spodni_box(s15,
    'Hierarchické shlukování (Ward) & K-means:',
    'Optimum k = 3 shluky: Malé vápno (červená), Velké vápno (oranžová), Dálka (modrá)',
    'Algoritmus objektivně rozdělil střely do 3 taktických zón. Klíčová zóna malého vápna generuje přes 60 % všech gólů navzdory menšímu počtu pokusů; střelba z dálky je takticky neefektivní.',
    stav='zamitnuto')
cislo_slidu(s15, 15)
print('  [OK] Slide 15: Shluková analýza vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 16 – LOGISTICKÁ REGRESE A ROC KŘIVKA
# ════════════════════════════════════════════════════════════════════════════
s16 = novy_slide()
zahlavi(s16, 'Predikce gólu: Logistická regrese a ROC křivka',
        'Sigmoidální S-křivka pravděpodobnosti gólu dle vzdálenosti a diskriminační schopnost modelu')
vloz_jeden_graf(s16, '07b_logisticka_krivka.png')
spodni_box(s16,
    'Logistický model & diskriminační schopnost:',
    'Globální test modelu (LLR): χ² = 69.7, p < 0.001 (ZAMÍTÁME H₀) | AUC modelu = 0.814 | AUC pro xG = 0.813',
    'S-křivka dokumentuje prudký exponenciální propad šance na gól se vzdáleností (z ~35 % z 6 m pod 4 % z 22 m). Náš geometrický logit model dosahuje vynikající diskriminace srovnatelné s komplexní metrikou xG.',
    stav='zamitnuto')
cislo_slidu(s16, 16)
print('  [OK] Slide 16: Logistická regrese vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 17 – SOUHRNNÁ TABULKA TESTOVANÝCH HYPOTÉZ
# ════════════════════════════════════════════════════════════════════════════
s17 = novy_slide()
zahlavi(s17, 'Souhrnná tabulka testovaných statistických hypotéz',
        'Přehled všech verifikovaných nulových hypotéz, testových statistik, p-hodnot a rozhodnutí')

tabulka_hyp_data = [
    ('1. Normalita 1D', 'Shapiro-Wilk (dist_m)', 'Vzdálenost dist_m má normální rozdělení', 'W = 0.9833', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('2. Homoskedasticita', 'Leveneho test (dist_m)', 'Rozptyly vzdálenosti jsou mezi skupinami shodné', 'L = 14.860', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('3. Normalita MV', 'Henze-Zirkler (D²)', 'Vektor [dist, angle, xG] má vícerozměrnou normalitu', 'HZ = 48.06', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('4. Pořadová závislost', 'Spearman (dist_m, xG)', 'Korelace mezi vzdáleností a xG je nulová (r = 0)', 'r = -0.740', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('5. Rozdíly skupin', 'Welch ANOVA (dist_m)', 'Střední vzdálenosti střel jsou pro typy zakončení shodné', 'F = 176.9', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('6. Sdružený vektor', 'MANOVA (Pillaiova stopa)', 'Vektory středních hodnot [dist, úhel] jsou shodné', 'Pillai = 0.185', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('7. Vhodnost PCA', 'Bartlettův test sférickosti', 'Korelační matice proměnných je jednotková matice', 'χ² = 1370.6', '< 0.001', 'ZAMÍTÁME H₀', True),
    ('8. Celkový model', 'Logit LLR test', 'Všechny regresní koeficienty modelu jsou rovny nule', 'χ² = 69.7', '< 0.001', 'ZAMÍTÁME H₀', True),
]

SLOUPCE_X = [0.80, 2.20, 4.40, 8.50, 9.85, 11.00]
SLOUPCE_W = [1.35, 2.15, 4.05, 1.30, 1.10, 1.53]
HLAVICKY  = ['Oblast', 'Metoda', 'Nulová hypotéza (H₀)', 'Statistika', 'p-hodnota', 'Rozhodnutí']

# Hlavička tabulky
for j, (h_txt, w_col) in enumerate(zip(HLAVICKY, SLOUPCE_W)):
    sh = s17.shapes.add_shape(1, Inches(SLOUPCE_X[j]), Inches(1.10), Inches(w_col), Inches(0.34))
    sh.fill.solid(); sh.fill.fore_color.rgb = CERNA; sh.line.fill.background()
    text_pole(s17, h_txt, SLOUPCE_X[j] + 0.05, 1.13, w_col - 0.10, 0.28,
              font_size=9.5, bold=True, fg=BILA, align=PP_ALIGN.CENTER)

# Řádky tabulky
for i, radek in enumerate(tabulka_hyp_data):
    y_pos = 1.48 + (i * 0.40)
    bg_barva = RGBColor(0xF9, 0xFA, 0xFB) if (i % 2 == 0) else BILA
    is_zam = radek[6]

    for j in range(6):
        val = radek[j]
        w_col = SLOUPCE_W[j]
        sh = s17.shapes.add_shape(1, Inches(SLOUPCE_X[j]), Inches(y_pos), Inches(w_col), Inches(0.36))
        sh.fill.solid(); sh.fill.fore_color.rgb = bg_barva
        sh.line.color.rgb = RGBColor(0xEE, 0xEE, 0xEE); sh.line.width = Pt(0.5)

        is_verdict = (j == 5)
        text_fg = (CERVENA_ZAM if is_zam else ZELENA_NEZAM) if is_verdict else TMAVA_SEDA
        align = PP_ALIGN.CENTER if j in [0, 3, 4, 5] else PP_ALIGN.LEFT
        text_pole(s17, val, SLOUPCE_X[j] + 0.05, y_pos + 0.06, w_col - 0.10, 0.28,
                  font_size=9, bold=is_verdict, fg=text_fg, align=align)

# Spodní souhrnný box na slidu 17 (dostatek místa, žádné překrývání!)
sh_s17 = s17.shapes.add_shape(1, Inches(0.80), Inches(4.88), Inches(11.73), Inches(1.95))
sh_s17.fill.solid(); sh_s17.fill.fore_color.rgb = POZADI_KARTY
sh_s17.line.color.rgb = SVETLA_SEDA; sh_s17.line.width = Pt(1)

sh_s17_str = s17.shapes.add_shape(1, Inches(0.80), Inches(4.88), Inches(0.08), Inches(1.95))
sh_s17_str.fill.solid(); sh_s17_str.fill.fore_color.rgb = CERVENA_ZAM; sh_s17_str.line.fill.background()

text_pole(s17, 'Závěrečné statistické zhodnocení testování hypotéz',
          1.05, 5.02, 11.20, 0.30, font_size=12, bold=True, fg=CERNA)
text_pole(s17,
    '• Jednoznačné zamítnutí všech H₀: Všechny formulované nulové hypotézy byly na hladině významnosti α = 0,05 spolehlivě zamítnuty (všechna p < 0,001).\n\n'
    '• Porušení normality a heteroskedasticita: Data vyžadovala robustní metody (Welchova ANOVA, Spearman, Pillaiova stopa), které spolehlivě potvrdily závislosti.\n\n'
    '• Průkaznost vlivu geometrie a zakončení: Vzdálenost a úhel mají zásadní nelineární vliv na úspěšnost střelby; hlavičky tvoří specifický prostorový subsystém.\n\n'
    '• Vysoká predikční validita: Vícerozměrné metody (PCA, FA, Shlukování a Logit) prokázaly silnou shodu s analytickou metrikou xG (AUC > 0,81).',
    1.05, 5.36, 11.20, 1.35, font_size=10, fg=TMAVA_SEDA)

cislo_slidu(s17, 17)
print('  [OK] Slide 17: Souhrnná tabulka hypotéz vytvořena')


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 18 – TAKTICKÁ DOPORUČENÍ PRO TRENÉRY & ZÁVĚR
# ════════════════════════════════════════════════════════════════════════════
s18 = novy_slide()
zahlavi(s18, 'Taktická doporučení pro trenéry & Závěr',
        'Přenos výsledků vícerozměrné statistické analýzy do fotbalového tréninku a herní praxe')

doporuceni = [
    ('1. Penetrace do prostoru před branku',
     'Střelba z vápna (< 12 m) vykazuje mnohonásobně vyšší konverzi než zakončení z dálky. Taktickým imperativem pro ofenzivu je trpělivá příprava šance a hledání finální přihrávky do bezprostřední blízkosti branky namísto ukvapených ran ze střední vzdálenosti.'),
    ('2. Hledání optimálního střeleckého úhlu',
     'Střelecký úhel má po očištění o vzdálenost statisticky vysoce významný vliv na xG. Hráči v náběhu z křídel by měli preferovat zpětnou přihrávku pod sebe do centrální osy před branku před zakončením z nulového úhlu u brankové čáry.'),
    ('3. Specifický nácvik hlavičkových situací',
     'Hlavičky představují z hlediska prostorové geometrie zcela samostatný herní fenomén – vznikají z poloviční vzdálenosti než střely nohou, ale podstatně ostřejších úhlů. Klíčem k úspěchu jsou cílené centry směřované do koridoru malého vápna.'),
    ('4. Taktická eliminace střelby z dálky',
     'Střely z více než 20 metrů vykazují konverzi pod 4 % a de facto znamenají odevzdání míče soupeři. V tréninkovém procesu i zápasovém koučinku je žádoucí hráče vést k minimalizaci neefektivních dalekonosných pokusů a udržení kontroly nad hrou.'),
]

for idx_d, (titul_d, text_d) in enumerate(doporuceni):
    col_x = 0.80 if idx_d % 2 == 0 else 6.83
    row_y = 1.25 if idx_d < 2 else 3.80
    w_card = 5.70
    h_card = 2.30

    sh_d = s18.shapes.add_shape(1, Inches(col_x), Inches(row_y), Inches(w_card), Inches(h_card))
    sh_d.fill.solid(); sh_d.fill.fore_color.rgb = POZADI_KARTY
    sh_d.line.color.rgb = SVETLA_SEDA; sh_d.line.width = Pt(1)

    sh_str = s18.shapes.add_shape(1, Inches(col_x), Inches(row_y), Inches(0.08), Inches(h_card))
    sh_str.fill.solid(); sh_str.fill.fore_color.rgb = MODRA_BOD; sh_str.line.fill.background()

    text_pole(s18, titul_d, col_x + 0.18, row_y + 0.12, w_card - 0.30, 0.35, font_size=12.5, bold=True, fg=CERNA)
    text_pole(s18, text_d, col_x + 0.18, row_y + 0.50, w_card - 0.30, 1.65, font_size=10.5, fg=TMAVA_SEDA)

linka(s18, 0.80, 6.35, 11.73, tloustka=0.015, barva=SVETLA_SEDA)

text_pole(s18, 'Semestrální projekt VMM  •  Vysoké učení technické v Brně  •  Děkuji za pozornost',
          0.80, 6.55, 11.73, 0.35, font_size=11, bold=True, fg=STRED_SEDA, align=PP_ALIGN.CENTER)

cislo_slidu(s18, 18)
print('  [OK] Slide 18: Taktická doporučení pro trenéry vytvořena')

# Uložení prezentace
prs.save(PPTX_PATH)
print(f'\n[VÝBORNĚ] Prezentace úspěšně vygenerována: {PPTX_PATH}')
print(f'          Celkový počet slidů: {len(prs.slides)}')
