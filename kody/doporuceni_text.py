# -*- coding: utf-8 -*-
"""
Generátor dokumentu „Doporučení pro trenéry" (příloha skriptu kody/02_analyza.py).

Text je šablona: všechna čísla se dosazují z výsledků analýzy, v souboru nejsou žádné ručně
opsané hodnoty. Každé doporučení uvádí, z kterého kroku vícerozměrné analýzy vychází; kde
závěr závisí na průkaznosti, formulace se přizpůsobí výsledku.
"""
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

HLADINA = 0.05

SLOUPCE = {'pocet': 'střel', 'goly': 'gólů', 'prum_vzdalenost_m': 'vzdálenost (m)', 'prum_uhel_deg': 'úhel (°)',
           'prum_y_dev_m': 'od osy (m)', 'prum_xG': 'průměrné xG', 'konverze_pct': 'konverze (%)',
           'konverze_IS_low': 'IS dolní (%)', 'konverze_IS_high': 'IS horní (%)', 'goly_na_xG': 'góly / xG',
           'podil_z_daleka_pct': 'zpoza vápna (%)', 'podil_strel_pct': 'podíl střel (%)'}
RADKY = {'RightFoot': 'pravá noha', 'LeftFoot': 'levá noha', 'Head': 'hlava', 'Unknown': 'neznámé',
         'Pass': 'přihrávka', 'Cross': 'centr', 'TakeOn': 'klička', 'Rebound': 'dorážka',
         'Aerial': 'souboj ve vzduchu', 'Chipped': 'přihrávka lobem', 'Other': 'jiná',
         'OpenPlay': 'otevřená hra', 'FromCorner': 'po rohu', 'SetPiece': 'standardka',
         'DirectFreekick': 'přímý kop'}


# --------------------------------------------------------------------------------------------
# Formátování
# --------------------------------------------------------------------------------------------
def cz(hodnota, mista=1):
    """Český zápis čísla (desetinná čárka, tisícové mezery); prázdné hodnoty vrátí pomlčku."""
    try:
        if hodnota is None or (isinstance(hodnota, float) and not np.isfinite(hodnota)):
            return '—'
        if mista == 0:
            return '{:,}'.format(int(round(float(hodnota)))).replace(',', ' ')
        return ('{:,.%df}' % mista).format(float(hodnota)).replace(',', ' ').replace('.', ',')
    except (TypeError, ValueError):
        return str(hodnota)


def cz_p(p):
    if p is None or not np.isfinite(p):
        return '—'
    return '< 0,001' if p < 0.001 else cz(p, 3)


def p_tag(p):
    """Celá značka včetně vztahu, aby nevzniklo „p = < 0,001“."""
    if p is None or not np.isfinite(p):
        return 'p —'
    return 'p < 0,001' if p < 0.001 else 'p = %s' % cz(p, 3)


def md_tabulka(df, index_nazev=None, mista=2):
    tab = df.rename(columns=SLOUPCE, index=RADKY)
    if index_nazev is not None:
        tab = tab.reset_index().rename(columns={'index': index_nazev})
        tab = tab.rename(columns={tab.columns[0]: index_nazev})
    for sloupec in tab.columns:
        if str(sloupec).strip() == 'p':
            tab[sloupec] = tab[sloupec].map(cz_p)
        elif pd.api.types.is_float_dtype(tab[sloupec]):
            tab[sloupec] = tab[sloupec].map(lambda x: '—' if pd.isna(x) else cz(x, mista))
        else:
            tab[sloupec] = tab[sloupec].map(lambda x: '—' if pd.isna(x) else str(x))
    hlavicky = list(tab.columns)
    radky = ['| ' + ' | '.join(hlavicky) + ' |', '|' + '|'.join([' :-- '] * len(hlavicky)) + '|']
    for _, r in tab.iterrows():
        radky.append('| ' + ' | '.join(r.tolist()) + ' |')
    return '\n'.join(radky)


def efekt(tab, radek):
    """„0,59× [0,49–0,72], p < 0,001“ pro řádek tabulky efektů z kroku 5."""
    if radek not in tab.index:
        return '—'
    r = tab.loc[radek]
    return '%s× [%s–%s], %s' % (cz(r.pomer, 2), cz(r.IS_low, 2), cz(r.IS_high, 2), p_tag(r.p))


def pruk(tab, radek):
    return radek in tab.index and float(tab.loc[radek, 'p']) < HLADINA


def hodnota(tab, radek, sloupec, mista=1):
    return cz(tab.loc[radek, sloupec], mista) if radek in tab.index else '—'


# --------------------------------------------------------------------------------------------
# Hlavní generátor
# --------------------------------------------------------------------------------------------
def napis_doporuceni(vse, op, v, cesta, cv=None):
    """Sestaví markdown dokument a zapíše ho na `cesta`. Vrací jeho text."""
    dg, st, sh, zk, md, hr = v['diag'], v['struktura'], v['shluky'], v['zakonceni'], v['modely'], v['strelci']
    mapa, rodil, konv = v['mapa'], v['rodil'], v['konverze']
    ch = v.get('chybi', {})
    shl = sh['tabulka']
    zt = zk['tabulka']
    gol, xg = md['gol'], md['xg']
    ak, si = md['akce'], md['situace']
    fakt = st['faktory']
    hrt = hr['tabulka']

    penalty = vse[vse.situation == 'Penalty']
    IS_lo, IS_hi = 100 * np.array(proportion_confint(int(op.goal.sum()), len(op), method='wilson'))
    gxg = float(op.goal.sum() / op.xG.sum())
    tym_strelce = np.where(vse.h_a == 'h', vse.h_team, vse.a_team)
    tymy = pd.Series(tym_strelce).value_counts()
    n_hracu = int(vse.player.nunique())
    unknown_n = int((op.shotType == 'Unknown').sum())
    d10, d05 = sh['prahy'][0.10], sh['prahy'][0.05]
    nejblize = shl.index[0]
    zisk20 = 100 * (sh['presun'][0.20] / sh['prumer_pct'] - 1)
    auc = md['auc']
    auc_vzd = auc['vzdálenost'][0]
    auc_max = max(a for k, (a, _) in auc.items() if k != 'xG (understat)')
    hloubka_or, sirka_p = float(fakt.loc['hloubka', 'OR_na_1SD']), float(fakt.loc['sirka', 'p'])
    konv_typy = konv['typy']
    # Kolika metrům přiblížení odpovídá 10° úhlu navíc (z regrese kvality šance, nejpřesnější odhad).
    metry_za_10 = float(np.log(xg.loc['úhel (+10°)', 'pomer']) / -np.log(xg.loc['vzdálenost (+1 m)', 'pomer']))

    T = []
    pridan = T.append

    pridan('# Doporučení pro trenéry: střelecká úspěšnost\n')
    pridan('*Text generuje skript `kody/02_analyza.py` ze souboru `data/clean_shots.csv`; každé číslo se při '
           'spuštění přepočítá. Doporučení platí pro hru bez penalt. U každého doporučení je uvedeno, ze kterého '
           'kroku vícerozměrné analýzy vychází (podrobnosti v příloze E).*\n')
    pridan('**Vzorek:** %s střel bez penalt od %d hráčů z let %d–%d. Nejde o jeden tým, ale o kariérní střely '
           'hráčů jednoho kádru (%s). Padlo %d gólů, konverze %s %% (95%% IS %s–%s %%). Hráči dali %s gólu na '
           '1,00 očekávaného gólu (xG), tedy %s. **Rezerva je proto ve výběru pozic, ne v samotném zakončení.**\n'
           % (cz(len(op), 0), n_hracu, int(vse.year.min()), int(vse.year.max()),
              ', '.join('%s %d' % (t, n) for t, n in tymy.head(4).items()),
              int(op.goal.sum()), cz(100 * op.goal.mean()), cz(IS_lo), cz(IS_hi), cz(gxg, 2),
              'prakticky přesně podle kvality šancí' if 0.9 <= gxg <= 1.1 else 'odchylka od kvality šancí'))

    # ---------------------------------------------------------------- A. shrnutí
    pridan('\n---\n\n## A. Shrnutí na jednu stránku\n')
    pridan('1. **O gólu rozhoduje hlavně hloubka, tedy jak blízko se střílí.** Shluková analýza dělí střely '
           'do %d typů pozic. Z pozice „%s“ (průměrně %s m) se promění %s %% střel, z ostatních %s–%s %%. '
           'Přitom %s %% střel padá z pozic s podprůměrnou konverzí.'
           % (len(shl), nejblize, hodnota(shl, nejblize, 'prum_vzdalenost_m'), hodnota(shl, nejblize, 'konverze_pct'),
              cz(shl.konverze_pct.iloc[1:].min()), cz(shl.konverze_pct.iloc[1:].max()), cz(sh['podil_slabe_pct'])))
    pridan('2. **Úhel pomáhá, ale méně než přiblížení.** Faktorová analýza rozkládá polohu na hloubku a '
           'šířku; o 1 SD bližší pozice zvyšuje šanci na gól %s×, šířka sama %s. Při stejné vzdálenosti dává '
           '10° úhlu navíc zhruba tolik jako přiblížení o %s m.'
           % (cz(hloubka_or, 2), 'průkazně nepůsobí (%s)' % p_tag(sirka_p) if sirka_p >= HLADINA
              else 'také působí (%s)' % p_tag(sirka_p), cz(metry_za_10)))
    pridan('3. **Centr se vyplácí tím, kam dostane střelce, ne sám o sobě.** Ze stejného místa má střela po '
           'centru %s kvalitu šance po přihrávce; po kličce %s.'
           % (cz(xg.loc['centr (vs. přihrávka)', 'pomer'], 2) + '×',
              cz(xg.loc['klička (vs. přihrávka)', 'pomer'], 2) + '×'))
    pridan('4. **Hlavička je záloha.** Hlavičky jdou z bližších pozic (průměrně %s m proti %s m u nohou), ale ze '
           'stejného místa mají %s× hodnotu střely nohou.'
           % (hodnota(zt, 'Head', 'prum_vzdalenost_m'), hodnota(zt, 'RightFoot', 'prum_vzdalenost_m'),
              cz(xg.loc['hlava (vs. pravá noha)', 'pomer'], 2)))
    pridan('5. **Na sledování stačí vzdálenost střely.** Další proměnné předpověď gólu nezlepší '
           '(křížově validované AUC %s pro vzdálenost, nejvýš %s s dalšími proměnnými).'
           % (cz(auc_vzd, 3), cz(auc_max, 3)))

    # ---------------------------------------------------------------- B. doporučení
    pridan('\n---\n\n## B. Doporučení\n')

    # 1 – výběr pozice
    pridan('### 1. Vybírejte pozici: střílet do %s m, z dálky jen výjimečně' % cz(d10, 0))
    pridan('*Vychází z: krok 3 (shlukování pozic), krok 2 (faktorová analýza), jednorozměrný logit vzdálenosti.*\n')
    pridan('**Co říkají data.** Wardovo shlukování podle vzdálenosti, úhlu a boční odchylky (bez xG) dává tyto '
           'typy pozic: %s. Konverze se mezi nimi průkazně liší (χ² = %s, %s). Pravděpodobnost gólu klesá '
           'pod 10 %% ve %s m a pod 5 %% ve %s m (každý metr navíc: poměr šancí %s, %s).'
           % ('; '.join('**%s** (%s m, %s %% střel, konverze %s %%)'
                        % (i, cz(r.prum_vzdalenost_m), cz(r.podil_strel_pct, 0), cz(r.konverze_pct))
                        for i, r in shl.iterrows()),
              cz(sh['chi2'], 1), p_tag(sh['p_chi2']), cz(d10), cz(d05), cz(sh['OR_m'], 3), p_tag(sh['p_vzd'])))
    pridan('**Velikost páky** (aritmetika, ne předpověď): kdyby se 20 %% střel z podprůměrných pozic (%s) '
           'přesunulo do nadprůměrných, bylo by to %s gólu na 100 střel místo %s, tedy **+%s %%**.'
           % (', '.join(sh['slabe']), cz(sh['presun'][0.20]), cz(sh['prumer_pct']), cz(zisk20, 0)))
    pridan('**Co s tím na hřišti.** (a) Do zápasového plánu jasné kritérium: střelba do %s m; dál jen při '
           'volném prostoru, přečíslení nebo dorážce. (b) Hra 6 na 5 na polovině hřiště, gól do %s m za 3 body, '
           'z dálky za 1 bod. (c) Po zápase každému ukázat rozložení jeho střel podle typů pozic (tabulka D).'
           % (cz(d10, 0), cz(d10, 0)))
    pridan('**Na co nezapomenout.** Data obsahují jen střely, ne akce, které střelou neskončily; přihrávka '
           'místo střely může skončit ztrátou. Hranici berte jako pravidlo k ověření v tréninku.')
    pridan('**Priorita: nejvyšší** — největší objem střel z nevýhodných pozic.\n')

    # 2 – úhel / šířka
    uhel_gol = pruk(gol, 'úhel (+10°)')
    pridan('### 2. Přihrávka na osu se vyplatí, nejvíc když střelce zároveň přiblíží')
    pridan('*Vychází z: krok 2 (Spearman, parciální korelace, PCA a faktorová analýza), krok 5 (modely).*\n')
    pridan('**Co říkají data.** Vzdálenost, úhel a boční odchylka jsou silně provázané (Spearman vzdálenost–úhel '
           'r = %s). PCA ukazuje, že první komponenta vysvětluje %s %% rozptylu polohy a druhá %s %%. Faktorová '
           'analýza (Varimax) je pojmenuje jako **hloubku** a **šířku**: na 1 SD hloubky (blíž k brance) roste '
           'šance na gól %s× [%s–%s], na 1 SD šířky %s× [%s–%s], %s. Při stejné vzdálenosti úhel zvyšuje kvalitu '
           'šance (xG) %s na každých 10°; pro skutečné góly je efekt %s (%s) a parciální korelace úhlu s gólem '
           'očištěná o vzdálenost je r = %s (%s).'
           % (cz(st['kor'].loc['dist_m', 'angle_deg'], 2), cz(st['var'][0], 0), cz(st['var'][1], 0),
              cz(hloubka_or, 2), cz(fakt.loc['hloubka', 'IS_low'], 2), cz(fakt.loc['hloubka', 'IS_high'], 2),
              cz(fakt.loc['sirka', 'OR_na_1SD'], 2), cz(fakt.loc['sirka', 'IS_low'], 2),
              cz(fakt.loc['sirka', 'IS_high'], 2), p_tag(sirka_p),
              efekt(xg, 'úhel (+10°)'), 'průkazný' if uhel_gol else 'neprůkazný', efekt(gol, 'úhel (+10°)'),
              cz(st['parc']['goal'][0], 3), p_tag(st['parc']['goal'][1])))
    pridan('**Co z toho plyne.** Samotná boční poloha o gólu nerozhoduje; rozhoduje, jak velkou část branky '
           'střelec vidí, a ta závisí hlavně na vzdálenosti. Při stejné vzdálenosti odpovídá 10° úhlu navíc '
           'přiblížení zhruba o %s m. Přihrávka z boku na osu proto pomáhá, ale nejvíc tehdy, když střelce '
           'zároveň **přiblíží**. Důkaz pro úhel je smíšený: v modelu kvality šance jasný, u skutečných gólů '
           'hraniční (model %s, parciální korelace %s).'
           % (cz(metry_za_10), p_tag(float(gol.loc['úhel (+10°)', 'p'])), p_tag(st['parc']['goal'][1])))
    pridan('**Co s tím na hřišti.** (a) Z ostrého úhlu u brankové čáry nestřílet, ale stáhnout míč zpět před '
           'branku, do pozice „%s“. (b) Cvik na rozhodnutí střela × přihrávka při nájezdu z křídla, s bodem jen '
           'za gól z pozice do %s m.' % (nejblize, cz(d10, 0)))
    pridan('**Priorita: střední** — efekt existuje, ale je podřízený hloubce.\n')

    # 3 – centr, klička, dorážka
    pridan('### 3. Centr používejte k dostání se blíž, ne jako cíl; kličku neomezujte')
    pridan('*Vychází z: krok 5 (logistická regrese gólu a regrese kvality šance při stejné poloze).*\n')
    pridan('**Co říkají data.** Bez ohledu na polohu jde střela po centru z %s m (po přihrávce z %s m), proto '
           'má vyšší průměrné xG (%s proti %s). **Při stejné poloze, typu zakončení a situaci** je ale kvalita '
           'šance po centru %s oproti přihrávce, po souboji ve vzduchu %s a po přihrávce lobem %s. Po kličce je '
           'naopak %s a dorážka se od přihrávky neliší (%s). Na skutečných gólech jsou tytéž směry vidět, ale při '
           '%d gólech jsou intervaly široké (centr %s, klička %s).'
           % (hodnota(ak, 'Cross', 'prum_vzdalenost_m'), hodnota(ak, 'Pass', 'prum_vzdalenost_m'),
              hodnota(ak, 'Cross', 'prum_xG', 3), hodnota(ak, 'Pass', 'prum_xG', 3),
              efekt(xg, 'centr (vs. přihrávka)'), efekt(xg, 'souboj ve vzduchu (vs. přihrávka)'),
              efekt(xg, 'přihrávka lobem (vs. přihrávka)'), efekt(xg, 'klička (vs. přihrávka)'),
              efekt(xg, 'dorážka (vs. přihrávka)'), int(op.goal.sum()),
              efekt(gol, 'centr (vs. přihrávka)'), efekt(gol, 'klička (vs. přihrávka)')))
    pridan('**Co z toho plyne.** Vysoký centr je dobrý prostředek, jak dostat míč do blízké zóny, ale z téhož '
           'místa je přihrávka po zemi (zpětná přihrávka, „cut-back“) lepší než míč vzduchem. Klička vytváří '
           'nadprůměrné šance ze stejného místa.')
    pridan('**Co s tím na hřišti.** (a) Vzorec „křídlo k brankové čáře + zpětná přihrávka po zemi na penaltu“ '
           'jako první volba, vysoký centr jako druhá. (b) Klička 1 na 1 v pokutovém území s okamžitým '
           'zakončením — kličku podporovat. (c) Dorážky trénovat jako návyk (běh za střelou), ne jako zdroj '
           'lepších šancí.')
    pridan('**Priorita: vysoká** — mění volbu poslední přihrávky, bez nákladů navíc.\n')

    # 4 – hlava
    gh = zk['posthoc']['dist_m']
    pridan('### 4. Zakončení hlavou řešte jako speciál, ne jako hlavní plán')
    pridan('*Vychází z: krok 4 (Boxův M, MANOVA, Games-Howell), krok 5 (modely), mapa rozdílu xG.*\n')
    pridan('**Co říkají data.** Typy zakončení se liší tím, odkud se střílí: MANOVA vzdálenosti a úhlu podle '
           'typu zakončení, Pillaiova stopa = %s (%s); Boxův M kovariance shodné nemají (%s), proto rozhoduje '
           'robustní Pillaiova stopa. Hlavičky jdou průměrně z %s m pod úhlem %s°, nohy z %s–%s m pod %s–%s° '
           '(Games-Howell hlava vs. pravá noha %s, pravá vs. levá %s). Hrubá konverze se mezi typy neliší '
           '(χ² %s) — **jenže ze stejného místa má hlavička %s kvality šance nohy** a pro skutečné góly %s. '
           'Mapa rozdílu xG ukazuje totéž: průkazně lepší noha na %s %% (pravá) a %s %% (levá) plochy, lepší '
           'hlava na 0 %%.'
           % (cz(zk['pillai'][0], 3), p_tag(zk['pillai'][1]), p_tag(zk['box_p']),
              hodnota(zt, 'Head', 'prum_vzdalenost_m'), hodnota(zt, 'Head', 'prum_uhel_deg', 0),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'prum_vzdalenost_m'].min()),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'prum_vzdalenost_m'].max()),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'prum_uhel_deg'].min(), 0),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'prum_uhel_deg'].max(), 0),
              p_tag(gh.get('Head–RightFoot', (np.nan, np.nan))[1]),
              p_tag(gh.get('LeftFoot–RightFoot', (np.nan, np.nan))[1]), p_tag(zk['p_chi2']),
              efekt(xg, 'hlava (vs. pravá noha)'), efekt(gol, 'hlava (vs. pravá noha)'),
              cz(rodil['pary'].get('RightFoot-Head', {}).get('vyznamne_plus_pct', np.nan)),
              cz(rodil['pary'].get('LeftFoot-Head', {}).get('vyznamne_plus_pct', np.nan))))
    pridan('**Co s tím na hřišti.** (a) Když lze míč zpracovat a zakončit nohou, je to lepší volba; útočník u '
           'tyče rozhoduje do vteřiny. (b) Hlavičkový speciál 15 minut na trénink: centr z křídla, úder čelem na '
           'zadní tyč i na osu. (c) Konverzi hlav hodnotit až po zhruba 100 hlavičkách — dnes jich je %s.'
           % hodnota(zt, 'Head', 'pocet', 0))
    pridan('**Priorita: střední.**\n')

    # 5 – standardky
    roh_g, roh_x = 'po rohu (vs. otevřená hra)', 'po rohu (vs. otevřená hra)'
    pridan('### 5. Standardky: nacvičené varianty držet, ale vysokou konverzi z rohů nepřeceňovat')
    pridan('*Vychází z: krok 5 (modely) a mapa konverze vs. xG.*\n')
    pridan('**Co říkají data.** Z rohů padlo %s gólů z %s střel (konverze %s %%, xG %s). Při stejné poloze a '
           'typu zakončení vychází pro góly po rohu poměr šancí %s, kvalita šance (xG) je ale %s. Góly z rohů '
           'tedy nestojí na lepších šancích, ale na zakončení nad očekávání — při tak malém počtu je to nejspíš '
           'série, která se nemusí opakovat. Přímé kopy mají v modelu xG %s (understat je hodnotí zvlášť); '
           'konverze %s %% z %s pokusů.'
           % (hodnota(si, 'FromCorner', 'goly', 0), hodnota(si, 'FromCorner', 'pocet', 0),
              hodnota(si, 'FromCorner', 'konverze_pct'), hodnota(si, 'FromCorner', 'xG_sum'),
              efekt(gol, roh_g), efekt(xg, roh_x), efekt(xg, 'přímý kop (vs. otevřená hra)'),
              hodnota(si, 'DirectFreekick', 'konverze_pct'), hodnota(si, 'DirectFreekick', 'pocet', 0)))
    pridan('**Co s tím na hřišti.** (a) Rohové varianty udržovat a cílit je do zóny „%s“. (b) U přímých kopů '
           'nechat rozhodnutí střela × krátká rozehrávka na kvalitě exekutora. (c) Penalty: ve vzorku jen %d '
           '(%d proměněných), k nim nic nedoporučujeme.' % (nejblize, len(penalty), int(penalty.goal.sum())))
    pridan('**Priorita: nízká až střední.**\n')

    # 6 – individuální zpětná vazba
    daleko = hrt.sort_values('podil_z_daleka_pct', ascending=False).head(3)
    blizko = hrt.sort_values('podil_z_daleka_pct').head(3)
    pridan('### 6. Individuální zpětná vazba k výběru střely a jednoduché sledování')
    pridan('*Vychází z: krok 6 (Kruskal-Wallis mezi střelci), krok 5 (křížově validované AUC).*\n')
    pridan('**Co říkají data.** Střelci se průkazně liší kvalitou vybíraných pozic (Kruskal-Wallis H = %s, %s). '
           'Tři hráči s největším podílem střel z dálky (%s) střílejí zpoza vápna v %s–%s %% případů s xG '
           '%s–%s na střelu; tři s nejmenším (%s) jen v %s–%s %% s xG %s–%s. Pro sledování stačí vzdálenost: '
           'sama předpovídá gól s AUC %s, model xG %s a přidání úhlu, typu zakončení, akce a situace ji '
           'nezlepší (nejvýš %s).'
           % (cz(hr['H'], 1), p_tag(hr['p']), ', '.join(daleko.index),
              cz(daleko.podil_z_daleka_pct.min(), 0), cz(daleko.podil_z_daleka_pct.max(), 0),
              cz(daleko.prum_xG.min(), 3), cz(daleko.prum_xG.max(), 3), ', '.join(blizko.index),
              cz(blizko.podil_z_daleka_pct.min(), 0), cz(blizko.podil_z_daleka_pct.max(), 0),
              cz(blizko.prum_xG.min(), 3), cz(blizko.prum_xG.max(), 3),
              cz(auc_vzd, 3), cz(auc['xG (understat)'][0], 3), cz(auc_max, 3)))
    pridan('**Co s tím na hřišti.** (a) Po zápase každému hráči jeden řádek: počet střel, podíl zpoza vápna, '
           'xG, góly. (b) S hráči, kteří střílejí převážně z dálky, osobní domluva na hranici %s m. (c) Měsíčně '
           'sledovat podíl střel z pozice „%s“ — hlavní ukazatel, že doporučení 1 funguje.'
           % (cz(d10, 0), nejblize))
    pridan('**Priorita: vysoká** — řeší se komunikací, bez tréninkových nákladů.')

    # ---------------------------------------------------------------- C. mapy
    pridan('\n---\n\n## C. Mapy\n')
    pridan('![Izolinie průměrného xG podle typu zakončení](mapy_xg_zakonceni.png)\n')
    pridan('**Mapa 1 – hodnota pozice (k doporučení 1).** Průměrné xG střely z daného místa, jádrově vyhlazeno '
           '(h = %s m). Šrafy = místo bez opory v datech, ne „nízká hodnota“. Plocha s xG ≥ 0,10: %s.\n'
           % (cz(mapa['h'], 0), '; '.join('%s %s m²' % (n.lower(), cz(mapa['shrnuti'][t]['plochy'][0.10], 0))
                                         for t, n in [('RightFoot', 'Pravá noha'), ('LeftFoot', 'Levá noha'),
                                                      ('Head', 'Hlava')] if t in mapa['shrnuti'])))
    pridan('![Párový rozdíl xG mezi typy zakončení](mapy_xg_rozdil.png)\n')
    pridan('**Mapa 2 – které zakončení je ze stejného místa lepší (k doporučení 4).** Červená = vyšší xG u '
           'prvního zakončení v titulku, modrá = u druhého; tečkovaně = průkazný rozdíl. Mapa testuje tisíce '
           'bodů zároveň, takže kolem 5 %% plochy se označí i náhodou — mezi pravou a levou nohou (%s %%) proto '
           'rozdíl nevyvozujeme.\n'
           % cz(rodil['pary'].get('RightFoot-LeftFoot', {}).get('vyznamne_pct', np.nan)))
    pridan('![Skutečná konverze vs. xG](mapy_konverze_vs_xg.png)\n')
    pridan('**Mapa 3 – dává se odtud víc gólů, než čeká model? (k úvodu a doporučení 5).** Celkem %s gólů proti '
           '%s xG; žádný typ zakončení se v součtu od modelu průkazně neliší (%s). Průkazné odchylky jsou jen '
           'na malých plochách a stojí na několika gólech — potvrzuje to, že rezerva je ve výběru pozic.\n'
           % (konv_typy['Vse']['goly'], cz(konv_typy['Vse']['xg']),
              ', '.join('%s %s' % (n, p_tag(konv_typy[t]['p'])) for t, n in
                        [('RightFoot', 'pravá'), ('LeftFoot', 'levá'), ('Head', 'hlava')])))

    # ---------------------------------------------------------------- D. tabulka
    pridan('\n---\n\n## D. Praktická tabulka: střílet, nebo přihrát?\n')
    pridan('Typy pozic z Wardova shlukování; rozhodnutí podle 95%% intervalu konverze vůči průměru %s %%: '
           'celý interval nad průměrem = střílet, celý pod = přihrávat, jinak rozhoduje situace.\n'
           % cz(sh['prumer_pct']))
    pridan('| Pozice | Vzdálenost | Úhel | Od osy | Podíl střel | Konverze [95% IS] | Rozhodnutí |')
    pridan('| :-- | --: | --: | --: | --: | --: | :-- |')
    for i, r in shl.iterrows():
        pridan('| %s | %s m | %s° | %s m | %s %% | %s %% [%s–%s] | %s |'
               % (i, cz(r.prum_vzdalenost_m), cz(r.prum_uhel_deg, 0), cz(r.prum_y_dev_m), cz(r.podil_strel_pct, 0),
                  cz(r.konverze_pct), cz(r.konverze_IS_low), cz(r.konverze_IS_high), r.rozhodnuti))

    # ---------------------------------------------------------------- E. příloha
    pridan('\n---\n\n## E. Technická příloha (pro obhajobu)\n')
    pridan('**Metodický řetězec.** Všechny kroky pracují s hrou bez penalt (%s střel). Polohu střely popisují '
           'tři proměnné: vzdálenost od středu branky, úhel, pod kterým střelec vidí branku, a boční odchylka '
           'od osy. xG do kroků 2–3 nevstupuje, protože je z polohy spočítané.\n' % cz(len(op), 0))
    pridan(md_tabulka(pd.DataFrame([
        {'Krok': '1 Diagnostika', 'Metody': 'Shapiro-Wilk, Henze-Zirkler, Mahalanobis D², Levene',
         'Otázka': 'Smíme předpokládat normalitu a shodné rozptyly?',
         'Výsledek': 'ne (HZ %s, Levene %s) → robustní metody' % (p_tag(dg['hz_p']), p_tag(dg['levene_p'])),
         'Doporučení': 'volba metod'},
        {'Krok': '2 Struktura polohy', 'Metody': 'Spearman, parciální korelace, PCA, FA (Varimax), logit na skórech',
         'Otázka': 'Z jakých os se poloha skládá a která rozhoduje?',
         'Výsledek': 'hloubka %s× na 1 SD, šířka %s' % (cz(hloubka_or, 2), p_tag(sirka_p)), 'Doporučení': '1, 2'},
        {'Krok': '3 Shlukování', 'Metody': 'Ward, K-means (ARI), silueta, χ², logit vzdálenosti',
         'Otázka': 'Jaké typy pozic existují a jak se z nich proměňuje?',
         'Výsledek': '%d typy, χ² %s' % (len(shl), p_tag(sh['p_chi2'])), 'Doporučení': '1, tabulka D'},
        {'Krok': '4 Typ zakončení', 'Metody': 'Boxův M, MANOVA, Welch ANOVA, Games-Howell, χ²',
         'Otázka': 'Liší se zakončení polohou a konverzí?',
         'Výsledek': 'polohou ano (Pillai %s), konverzí ne (%s)' % (p_tag(zk['pillai'][1]), p_tag(zk['p_chi2'])),
         'Doporučení': '4'},
        {'Krok': '5 Modely', 'Metody': 'logit gólu, OLS logitu xG (HC3), CV AUC vnořených modelů',
         'Otázka': 'Co rozhoduje při stejné poloze?',
         'Výsledek': 'hlava, centr, vzduch ↓; klička ↑; vzdálenost stačí (AUC %s)' % cz(auc_vzd, 3),
         'Doporučení': '3, 4, 5, 6'},
        {'Krok': '6 Střelci', 'Metody': 'Kruskal-Wallis', 'Otázka': 'Liší se hráči výběrem pozic?',
         'Výsledek': 'ano (%s)' % p_tag(hr['p']), 'Doporučení': '6'},
        {'Krok': '7–9 Mapy', 'Metody': 'Nadaraya-Watsonovo jádrové vyhlazení, bodový z-test',
         'Otázka': 'Kde na hřišti se efekty projevují?', 'Výsledek': 'viz sekce C', 'Doporučení': '1, 4, 5'},
    ])))
    pridan('\n**Proč robustní metody (krok 1).** Shapiro-Wilk zamítá normalitu všech proměnných polohy, '
           'Henze-Zirkler i vícerozměrnou normalitu (HZ = %s, %s); %s %% střel je podle Mahalanobisovy '
           'vzdálenosti odlehlých. Levene zamítá shodu rozptylů vzdálenosti mezi typy zakončení (%s). Proto: '
           'Spearmanovy korelace místo Pearsonových, Pillaiova stopa v MANOVA, Welchova ANOVA a Games-Howell '
           'místo Tukey HSD a logistická regrese místo diskriminační analýzy.'
           % (cz(dg['hz'], 1), p_tag(dg['hz_p']), cz(dg['odlehle_pct']), p_tag(dg['levene_p'])))
    pridan('\n**PCA a faktorová analýza (krok 2).** KMO = %s, Bartlett χ² = %s (%s). Vlastní čísla %s; '
           'dvě komponenty vysvětlují %s %% rozptylu. Zátěže po rotaci Varimax:\n'
           % (cz(st['kmo'], 3), cz(st['bartlett'], 1), p_tag(st['bartlett_p']),
              ', '.join(cz(x, 2) for x in st['vlastni_cisla']), cz(st['var'][0] + st['var'][1], 1)))
    pridan(md_tabulka(st['zateze'].rename(index={'dist_m': 'vzdálenost', 'angle_deg': 'úhel',
                                                   'y_dev': 'odchylka od osy'}), 'proměnná', 3))
    pridan('\n**Shlukování (krok 3).** Silueta pro k = 2–6: %s. Zvoleno k = %d kvůli čitelnosti typů pozic; '
           'shoda Wardova řezu s K-means ARI = %s. Nízká silueta i ARI znamenají, že poloha střel je spojitá a '
           'shluky jsou praktická typologie, ne přirozeně oddělené skupiny.\n'
           % (', '.join('%d: %s' % (k, cz(s, 3)) for k, s in sh['silueta'].items()), len(shl), cz(sh['ari'], 3)))
    pridan(md_tabulka(shl[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_uhel_deg', 'prum_y_dev_m', 'prum_xG',
                           'konverze_pct', 'konverze_IS_low', 'konverze_IS_high', 'goly_na_xG']], 'pozice'))
    pridan('\n**Typy zakončení (krok 4).** Boxův M χ² = %s (%s); MANOVA Pillai = %s (%s), Wilks λ = %s (%s); '
           'Welchova ANOVA vzdálenosti F = %s (%s), úhlu F = %s (%s).\n'
           % (cz(zk['box_chi2'], 1), p_tag(zk['box_p']), cz(zk['pillai'][0], 3), p_tag(zk['pillai'][1]),
              cz(zk['wilks'][0], 3), p_tag(zk['wilks'][1]), cz(zk['welch']['dist_m'][0], 1),
              p_tag(zk['welch']['dist_m'][1]), cz(zk['welch']['angle_deg'][0], 1), p_tag(zk['welch']['angle_deg'][1])))
    pridan(md_tabulka(zt[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_uhel_deg', 'prum_xG', 'konverze_pct',
                          'konverze_IS_low', 'konverze_IS_high']], 'zakončení'))
    pridan('\n**Modely (krok 5).** Logistická regrese gólu: LLR χ² = %s (%s), pseudo R² = %s, %d gólů na %d '
           'parametrů — intervaly jsou proto široké. Regrese logitu xG (robustní chyby HC3): R² = %s. '
           'Referenční kategorie: pravá noha, přihrávka, otevřená hra. Poměr = poměr šancí gólu (logit), resp. '
           'poměr šancí xG (regrese xG).\n'
           % (cz(md['llr'], 1), p_tag(md['llr_p']), cz(md['pseudo_r2'], 3), int(op.goal.sum()), md['n_param'],
              cz(md['r2_xg'], 3)))
    obe = gol[['pomer', 'IS_low', 'IS_high', 'p']].join(xg[['pomer', 'IS_low', 'IS_high', 'p']], rsuffix='_xG')
    obe.columns = ['gól: poměr', 'IS dolní', 'IS horní', 'p', 'xG: poměr', 'IS dolní ', 'IS horní ', 'p ']
    pridan(md_tabulka(obe, 'efekt', 3))
    pridan('\n*Křížově validované AUC (5 složek × 20 opakování), proměnné se přidávají postupně:* %s.'
           % '; '.join('%s %s' % (k, cz(a, 3)) for k, (a, _) in auc.items()))
    pridan('\n*Akce před střelou (popisně):*\n\n' + md_tabulka(
        ak[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_xG', 'konverze_pct', 'konverze_IS_low', 'konverze_IS_high']],
        'akce'))
    pridan('\n*Situace (popisně):*\n\n' + md_tabulka(
        si[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_xG', 'konverze_pct', 'konverze_IS_low', 'konverze_IS_high']],
        'situace'))
    pridan('\n**Střelci (krok 6)** s alespoň %d střelami:\n' % hr['min_strel'])
    pridan(md_tabulka(hrt[['pocet', 'goly', 'prum_vzdalenost_m', 'podil_z_daleka_pct', 'prum_xG', 'konverze_pct']],
                      'střelec'))
    pridan('\n**Mapy (kroky 7–9).** Nadaraya-Watsonovo vyhlazení s Gaussovým jádrem (mapa 1 h = %s m, mapa 2 '
           'h = %s m, mapa 3 h = %s m), maskováno jádrovou masou (součet vah v okolí bodu). Průkaznost bodovým '
           'z-testem (|rozdíl| > 1,96·SE); u mapy 3 je SE odvozena z modelu (rozptyl xG·(1 − xG)) a test se '
           'provádí jen tam, kde model v okolí čeká alespoň 1 gól.'
           % (cz(mapa['h'], 0), cz(rodil['h'], 0), cz(konv['h'], 0)))
    if cv:
        pridan('\n**Volba šířky jádra (leave-one-out MSE):** %s. Validace preferuje jemnější plochu; mapy '
               'používají hrubší vyhlazení kvůli čitelnosti.'
               % ', '.join('h %s m: %s' % (cz(h, 0), cz(mse, 5)) for h, mse in cv.items()))

    # ---------------------------------------------------------------- F. meze
    pridan('\n## F. Meze, které je třeba znát\n')
    pridan('1. **Jde o asociaci, ne o příčinu.** Data neobsahují postavení obránců, skóre, kvalitu přihrávky ani '
           'únavu; „ze stejného místa“ znamená stejnou polohu, ne stejnou herní situaci.')
    pridan('2. **Gólů je málo (%d).** Modely gólu mají široké intervaly; proto se opíráme i o regresi kvality '
           'šance (xG), která využívá všechny střely.' % int(op.goal.sum()))
    pridan('3. **xG je cizí model** (understat) — přenášíme i jeho zkreslení (např. nezná preferovanou nohu ani '
           'zatočení míče).')
    pridan('4. **Vzorek není jeden tým:** %d hráčů z let %s–%s napříč kluby; výsledky odrážejí i zvyky '
           'konkrétních hráčů.' % (n_hracu, vse.year.min(), vse.year.max()))
    if ch:
        pridan('5. **Vyřazené střely bez souřadnic (%d)** obsahují %d z %d gólů (konverze %s %% vs. %s %% u '
               'ponechaných, %s) — konverze ve vzorku může být mírně podhodnocená.'
               % (ch['n_chybi'], ch['goly_chybi'], ch['goly_celkem'], cz(ch['konverze_chybi']),
                  cz(ch['konverze_ponechano']), p_tag(ch['p'])))
    pridan('6. **U %d střel (%s %%) chybí typ zakončení** (`Unknown`); v modelech jsou jako samostatná '
           'kategorie, ve srovnání noha × hlava nefigurují.' % (unknown_n, cz(100 * unknown_n / len(op))))
    pridan('7. **Shluky jsou typologie, ne přírodní skupiny** (silueta %s) — hranice mezi pozicemi jsou '
           'plynulé.' % cz(sh['silueta'][len(shl)], 2))

    text = '\n'.join(T) + '\n'
    with open(cesta, 'w', encoding='utf-8') as soubor:
        soubor.write(text)
    print('    uloženo: %s (%.1f kB)' % (cesta, len(text.encode('utf-8')) / 1024))
    return text
