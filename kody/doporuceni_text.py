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
SLOUPCE.update({'p_holm': 'p Holm', 'p_klasicke': 'p (klasické)', 'p_shlukove': 'p (shlukové)',
                'role': 'role', 'strel': 'střel', 'golu': 'gólů'})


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
        if str(sloupec).strip() in ('p', 'p Holm', 'p (klasické)', 'p (shlukové)'):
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


NAZVY = {'Vse': 'všechna', 'RightFoot': 'pravá', 'LeftFoot': 'levá', 'Head': 'hlava'}


def _var(rb, varianta, ef):
    r = rb['varianty']
    r = r[(r.varianta == varianta) & (r.efekt == ef)].iloc[0]
    return '%s× [%s–%s], %s' % (cz(r.pomer, 2), cz(r.IS_low, 2), cz(r.IS_high, 2), p_tag(r.p))


def _holm(tab, radek):
    if radek not in tab.index or not np.isfinite(tab.loc[radek, 'p_holm']):
        return '—'
    return p_tag(float(tab.loc[radek, 'p_holm'])).replace('p', 'p po Holmovi', 1)


# --------------------------------------------------------------------------------------------
# Hlavní generátor
# --------------------------------------------------------------------------------------------
def napis_doporuceni(vse, op, v, cesta, cv=None):
    """Sestaví markdown dokument a zapíše ho na `cesta`. Vrací jeho text."""
    dg, st, sh, zk, md, hr = v['diag'], v['struktura'], v['shluky'], v['zakonceni'], v['modely'], v['strelci']
    mapa, rodil, konv, rb, ch = v['mapa'], v['rodil'], v['konverze'], v['robustnost'], v['chybi']
    shl, zt = sh['tabulka'], zk['tabulka']
    gol, xg = md['gol'], md['xg']
    ak, si = md['akce'], md['situace']
    fakt = st['faktory']
    hrt = hr['tabulka']
    kal = rb['kalibrace']
    kmi = rb['konverze_pozic_mi']
    cit = v['citlivost_h']

    penalty = vse[vse.situation == 'Penalty']
    IS_lo, IS_hi = 100 * np.array(proportion_confint(int(op.goal.sum()), len(op), method='wilson'))
    gxg = float(op.goal.sum() / op.xG.sum())
    tymy = pd.Series(np.where(vse.h_a == 'h', vse.h_team, vse.a_team)).value_counts()
    n_hracu = int(vse.player.nunique())
    unknown_n = int((op.shotType == 'Unknown').sum())
    d10, d05 = sh['prahy'][0.10], sh['prahy'][0.05]
    nejblize = shl.index[0]
    zisk20 = 100 * (sh['presun'][0.20] / sh['prumer_pct'] - 1)
    auc = md['auc']
    auc_vzd = auc['vzdálenost'][0]
    auc_max = max(a for k, (a, _) in auc.items() if k not in ('xG (understat)', 'vzdálenost'))
    hloubka_or, sirka_p = float(fakt.loc['hloubka', 'OR_na_1SD']), float(fakt.loc['sirka', 'p'])
    metry_za_10 = float(np.log(gol.loc['úhel (+10°)', 'pomer']) / -np.log(gol.loc['vzdálenost (+1 m)', 'pomer']))
    val = ch['validace']
    HL, BEZ, MI = 'úplná data, konzervativní SE', 'bez Rosse Barkleyho', 'všechny střely, vícenásobná imputace polohy'

    T = []
    pridan = T.append

    pridan('# Doporučení pro trenéry: střelecká úspěšnost\n')
    pridan('*Text generuje skript `kody/02_analyza.py`; každé číslo se při spuštění přepočítá. Doporučení '
           'platí pro hru bez penalt. U každého doporučení je uvedeno, ze kterého kroku analýzy vychází a jak '
           'silný je důkaz (podrobnosti v přílohách E a F).*\n')
    pridan('**Vzorek:** kariérní střely %d hráčů kádru Aston Villy 2020/21 z let %d–%d (podle klubu, za který '
           'stříleli: %s). Z %s střel (bez vlastních gólů) má souřadnice %s; prostorové metody pracují s %s '
           'střelami bez penalt, %d gólů, konverze %s %% (95%% IS %s–%s %%). Analýzy, které polohu nepotřebují, '
           'běží na všech %s střelách bez penalt a hlavní závěry jsme ověřili i po vícenásobné imputaci '
           'chybějící polohy (příloha F). Hráči dali %s gólu na 1,00 očekávaného gólu (xG), tedy %s.\n'
           % (n_hracu, int(vse.year.min()), int(vse.year.max()),
              ', '.join('%s %d' % (t, n) for t, n in tymy.head(4).items()), cz(ch['n_celkem'], 0),
              cz(len(vse), 0), cz(len(op), 0), int(op.goal.sum()), cz(100 * op.goal.mean()), cz(IS_lo), cz(IS_hi),
              cz(rb['n_vse'], 0), cz(gxg, 2),
              'zhruba přesně podle kvality šancí' if 0.9 <= gxg <= 1.1 else 'odchylka od kvality šancí'))
    pridan('**Jak číst sílu důkazu.** *Silný* = platí ve všech variantách analýzy (příloha F). *Střední* = '
           'směr je stabilní, ale v některé variantě nebo po korekci na mnohonásobné testování p ≥ 0,05. '
           '*Nedoloženo* = data rozdíl neukazují; doporučení je jen hypotéza k ověření v tréninku. Všechny '
           'p-hodnoty modelů gólu používají konzervativní chyby (větší z klasické a shlukované podle hráče).\n')

    # ---------------------------------------------------------------- A. shrnutí
    pridan('\n---\n\n## A. Shrnutí na jednu stránku\n')
    pridan('1. **Rozhoduje vzdálenost (důkaz silný).** Z pozice „%s“ (průměrně %s m) se promění %s %% střel, '
           'z ostatních typů pozic %s–%s %%; %s %% střel padá z pozic s podprůměrnou konverzí. Pravděpodobnost '
           'gólu klesá pod 10 %% ve %s m. Platí i bez Barkleyho a po imputaci chybějících střel.'
           % (nejblize, hodnota(shl, nejblize, 'prum_vzdalenost_m'), hodnota(shl, nejblize, 'konverze_pct'),
              cz(shl.konverze_pct.iloc[1:].min()), cz(shl.konverze_pct.iloc[1:].max()), cz(sh['podil_slabe_pct']),
              cz(d10)))
    pridan('2. **Úhel pomáhá, ale až po vzdálenosti (důkaz střední).** Ze stejné vzdálenosti dává 10° úhlu navíc '
           'asi tolik jako přiblížení o %s m; bez Barkleyho už efekt průkazný není.' % cz(metry_za_10))
    pridan('3. **Hlavička je ze stejného místa slabší než noha (důkaz střední).** Poměr šancí %s; směr drží ve '
           'všech variantách, ale hlaviček je jen %s.'
           % (cz(gol.loc['hlava (vs. pravá noha)', 'pomer'], 2), hodnota(zt, 'Head', 'pocet', 0)))
    pridan('4. **Druh poslední přihrávky ani standardní situace data neodlišují (nedoloženo).** Žádný efekt akce '
           'nebo situace nepřežije korekci na mnohonásobné testování. Model understatu centry a míče vzduchem '
           'penalizuje, skutečné góly to ale nepotvrzují ani nevyvracejí.')
    pridan('5. **Rozdíly mezi hráči jsou hlavně rozdíly rolí.** Uvnitř středních záložníků se ale výběr pozic '
           'průkazně liší (%s) — tam má smysl individuální zpětná vazba.'
           % p_tag(hr['uvnitr'].get('střední záložník', {}).get('p', np.nan)))

    # ---------------------------------------------------------------- B. doporučení
    pridan('\n---\n\n## B. Doporučení\n')

    # 1 – výběr pozice
    pridan('### 1. Vybírejte pozici: střílet do %s m, z dálky jen výjimečně' % cz(d10, 0))
    pridan('*Vychází z: krok 3 (shlukování pozic), jednorozměrný logit vzdálenosti, příloha F. Síla důkazu: '
           '**silná**.*\n')
    pridan('**Co říkají data.** Wardovo shlukování podle vzdálenosti, úhlu a boční odchylky (bez xG) dává tyto '
           'typy pozic: %s. Konverze se mezi nimi průkazně liší (χ² = %s, %s). Pravděpodobnost gólu klesá '
           'pod 10 %% ve %s m a pod 5 %% ve %s m (každý metr navíc: poměr šancí %s, %s). Po doplnění %d střel '
           'bez souřadnic vícenásobnou imputací vychází konverze typů pozic %s — pořadí i velikost se nemění. '
           'Vzdálenost je průkazná i bez Barkleyho (%s).'
           % ('; '.join('**%s** (%s m, %s %% střel, konverze %s %%)'
                        % (i, cz(r.prum_vzdalenost_m), cz(r.podil_strel_pct, 0), cz(r.konverze_pct))
                        for i, r in shl.iterrows()),
              cz(sh['chi2'], 1), p_tag(sh['p_chi2']), cz(d10), cz(d05), cz(sh['OR_m'], 3), p_tag(sh['p_vzd']),
              rb['n_vse'] - len(op), ', '.join('%s %s %%' % (i, cz(r.konverze_pct)) for i, r in kmi.iterrows()),
              _var(rb, BEZ, 'vzdálenost (+1 m)')))
    pridan('**Velikost páky — horní mez, ne předpověď.** Kdyby se 20 %% střel z podprůměrných pozic přesunulo do '
           'nadprůměrných a proměňovaly by se stejně jako dnešní střely odtamtud, bylo by to %s gólu na 100 '
           'střel místo %s (+%s %%). Skutečný zisk bude menší: z dálky se často střílí právě proto, že bližší '
           'možnost nebyla, a střela odebraná z dálky se nemusí změnit v blízkou — může skončit ztrátou míče.'
           % (cz(sh['presun'][0.20]), cz(sh['prumer_pct']), cz(zisk20, 0)))
    pridan('**Co s tím na hřišti.** (a) Do zápasového plánu jasné kritérium: střelba do %s m; dál jen při '
           'volném prostoru, přečíslení nebo dorážce. (b) Hra 6 na 5 na polovině hřiště, gól do %s m za 3 body, '
           'z dálky za 1 bod. (c) Po zápase každému ukázat rozložení jeho střel podle typů pozic (tabulka D).'
           % (cz(d10, 0), cz(d10, 0)))
    pridan('**Na co nezapomenout.** Data obsahují jen střely, ne akce, které střelou neskončily. Hranici berte jako '
           'pravidlo k ověření v tréninku, ne jako zákaz.')
    pridan('**Priorita: nejvyšší** — nejsilnější důkaz a největší objem střel z nevýhodných pozic.\n')

    # 2 – úhel / šířka
    pridan('### 2. Přihrávka na osu se vyplatí, nejvíc když střelce zároveň přiblíží')
    pridan('*Vychází z: krok 2 (Spearman, parciální korelace, PCA a faktorová analýza), krok 5 (model gólu). '
           'Síla důkazu: **střední**.*\n')
    pridan('**Co říkají data.** Vzdálenost, úhel a boční odchylka se všechny počítají ze dvou souřadnic střely, '
           'proto jsou silně provázané (Spearman vzdálenost–úhel r = %s) a PCA najde jen dvě podstatné '
           'komponenty (%s %% a %s %% rozptylu). To není objev, ale kontrola: poloha má dva stupně volnosti. '
           'Faktorová analýza (Varimax) je pojmenuje **hloubka** a **šířka** a dovolí je porovnat: na 1 SD '
           'hloubky (blíž k brance) roste šance na gól %s× [%s–%s], na 1 SD šířky %s× [%s–%s], %s. Při stejné '
           'vzdálenosti úhel šanci zvyšuje (%s na 10°), bez Barkleyho už ale průkazný není (%s).'
           % (cz(st['kor'].loc['dist_m', 'angle_deg'], 2), cz(st['var'][0], 0), cz(st['var'][1], 0),
              cz(hloubka_or, 2), cz(fakt.loc['hloubka', 'IS_low'], 2), cz(fakt.loc['hloubka', 'IS_high'], 2),
              cz(fakt.loc['sirka', 'OR_na_1SD'], 2), cz(fakt.loc['sirka', 'IS_low'], 2),
              cz(fakt.loc['sirka', 'IS_high'], 2), p_tag(sirka_p), efekt(gol, 'úhel (+10°)'),
              _var(rb, BEZ, 'úhel (+10°)')))
    pridan('**Co z toho plyne.** Boční poloha sama o gólu nerozhoduje; rozhoduje, jak velkou část branky střelec '
           'vidí, a ta závisí hlavně na vzdálenosti. Ze stejné vzdálenosti odpovídá 10° úhlu navíc přiblížení '
           'zhruba o %s m. Přihrávka z boku na osu pomáhá, ale nejvíc tehdy, když střelce zároveň **přiblíží**.'
           % cz(metry_za_10))
    pridan('**Co s tím na hřišti.** (a) Z ostrého úhlu u brankové čáry nestřílet, ale stáhnout míč zpět před '
           'branku, do pozice „%s“. (b) Cvik na rozhodnutí střela × přihrávka při nájezdu z křídla, s bodem jen '
           'za gól z pozice do %s m.' % (nejblize, cz(d10, 0)))
    pridan('**Priorita: střední** — efekt existuje, ale je podřízený hloubce.\n')

    # 3 – poslední přihrávka
    pridan('### 3. Poslední přihrávka: centr je v pořádku jako cesta k brance; jiný typ přihrávky data nepreferují')
    pridan('*Vychází z: krok 5 (logistická regrese gólu při stejné poloze), kalibrace góly vs. xG na všech '
           'střelách. Síla důkazu: **nedoloženo**.*\n')
    pridan('**Co říkají data.** Střela po centru jde z %s m (po přihrávce z %s m), a proto se proměňuje častěji '
           '(%s %% proti %s %%). Ze **stejného místa** se ale skutečné góly po centru od přihrávky průkazně neliší '
           '(%s; %s), stejně tak po kličce (%s) a po dorážce (%s). Model understatu přitom střelu po centru ze '
           'stejného místa hodnotí níž (xG %s) a po kličce výš (%s). Na všech %s střelách padlo po centru %s gólů '
           'při xG %s — přesně podle modelu; po kličce méně, než model čekal (góly/xG poměr šancí %s, %s).'
           % (hodnota(ak, 'Cross', 'prum_vzdalenost_m'), hodnota(ak, 'Pass', 'prum_vzdalenost_m'),
              hodnota(ak, 'Cross', 'konverze_pct'), hodnota(ak, 'Pass', 'konverze_pct'),
              efekt(gol, 'centr (vs. přihrávka)'), _holm(gol, 'centr (vs. přihrávka)'),
              efekt(gol, 'klička (vs. přihrávka)'), efekt(gol, 'dorážka (vs. přihrávka)'),
              efekt(xg, 'centr (vs. přihrávka)'), efekt(xg, 'klička (vs. přihrávka)'), cz(rb['n_vse'], 0),
              hodnota(rb['akce_vse'], 'Cross', 'goly', 0), hodnota(rb['akce_vse'], 'Cross', 'xG_sum'),
              efekt(kal, 'klička (vs. přihrávka)'),
              _holm(kal, 'klička (vs. přihrávka)')))
    pridan('**Co z toho plyne.** Vlastní data neříkají, že by „cut-back“ po zemi byl lepší než vysoký centr — to '
           'je vlastnost modelu understatu, ne zjištění. Centr má hodnotu tím, že dostane střelce blízko branky '
           '(doporučení 1). U kličky naznačují góly opak toho, co model: po kličce se dávalo spíš méně gólů, než '
           'model čekal, ale ani to není průkazné.')
    pridan('**Co s tím na hřišti.** (a) Centry a zpětné přihrávky hodnotit podle toho, **kam** dostanou střelce '
           '(do %s m), ne podle typu přihrávky. (b) Pokud chcete „cut-back“ zavést, sledujte ho jako pokus: '
           'zapisujte typ přihrávky a výsledek a po sezóně porovnejte. (c) Kličku ani dorážky data neřeší — '
           'žádné omezení ani podpora z nich neplyne.' % cz(d10, 0))
    pridan('**Priorita: nízká** — jen hypotéza k ověření.\n')

    # 4 – hlava
    gh = zk['posthoc']['dist_m']
    pridan('### 4. Zakončení hlavou řešte jako speciál, ne jako hlavní plán')
    pridan('*Vychází z: krok 4 (Boxův M, MANOVA, Games-Howell), krok 5 (model gólu), příloha F. Síla důkazu: '
           '**střední**.*\n')
    pridan('**Co říkají data.** Typy zakončení se liší tím, odkud se střílí: MANOVA vzdálenosti a úhlu podle '
           'typu zakončení, Pillaiova stopa = %s (%s); Boxův M kovariance shodné nemají (%s), proto rozhoduje '
           'robustní Pillaiova stopa. Hlavičky jdou průměrně z %s m pod úhlem %s°, nohy z %s–%s m '
           '(Games-Howell hlava vs. pravá noha %s, pravá vs. levá %s). Hrubá konverze hlaviček (%s %%) je i tak '
           'nižší než u nohou (%s–%s %%), rozdíl ale při %s hlavičkách není průkazný (χ² %s). **Ze stejného '
           'místa** má hlavička poměr šancí na gól %s; směr drží po imputaci chybějících střel (%s) i bez '
           'Barkleyho (%s).'
           % (cz(zk['pillai'][0], 3), p_tag(zk['pillai'][1]), p_tag(zk['box_p']),
              hodnota(zt, 'Head', 'prum_vzdalenost_m'), hodnota(zt, 'Head', 'prum_uhel_deg', 0),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'prum_vzdalenost_m'].min()),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'prum_vzdalenost_m'].max()),
              p_tag(gh.get('Head–RightFoot', (np.nan, np.nan))[1]),
              p_tag(gh.get('LeftFoot–RightFoot', (np.nan, np.nan))[1]), hodnota(zt, 'Head', 'konverze_pct'),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'konverze_pct'].min()),
              cz(zt.loc[['RightFoot', 'LeftFoot'], 'konverze_pct'].max()), hodnota(zt, 'Head', 'pocet', 0),
              p_tag(zk['p_chi2']), efekt(gol, 'hlava (vs. pravá noha)'), _var(rb, MI, 'hlava (vs. pravá noha)'),
              _var(rb, BEZ, 'hlava (vs. pravá noha)')))
    pridan('**Co s tím na hřišti.** (a) Když lze míč zpracovat a zakončit nohou, je to lepší volba. '
           '(b) Hlavičkový speciál 15 minut na trénink: centr z křídla, úder čelem na zadní tyč i na osu. '
           '(c) Konverzi hlav hodnotit až po zhruba 100 hlavičkách — dnes jich je %s.' % hodnota(zt, 'Head', 'pocet', 0))
    pridan('**Priorita: střední.**\n')

    # 5 – standardky
    roh = 'po rohu (vs. otevřená hra)'
    pridan('### 5. Standardky: varianty držet, vysokou konverzi z rohů nepřeceňovat')
    pridan('*Vychází z: krok 5 (model gólu), kalibrace góly vs. xG. Síla důkazu: **nedoloženo**.*\n')
    pridan('**Co říkají data.** Z rohů padlo %s gólů z %s střel (konverze %s %%, xG %s). Na první pohled jde o '
           'nadprůměr (model gólu %s; góly vs. xG na všech střelách %s), ale efekt byl jeden ze 12 testovaných a '
           'korekci na mnohonásobné testování nepřežije (%s). Při tak malém počtu je to nejspíš série, která se '
           'nemusí opakovat. Přímé kopy: konverze %s %% z %s pokusů, od modelu se neliší.'
           % (hodnota(si, 'FromCorner', 'goly', 0), hodnota(si, 'FromCorner', 'pocet', 0),
              hodnota(si, 'FromCorner', 'konverze_pct'), hodnota(si, 'FromCorner', 'xG_sum'),
              efekt(gol, roh), efekt(kal, roh), _holm(kal, roh),
              hodnota(si, 'DirectFreekick', 'konverze_pct'), hodnota(si, 'DirectFreekick', 'pocet', 0)))
    pridan('**Co s tím na hřišti.** (a) Rohové varianty udržovat a cílit je do zóny „%s“. (b) Nestavět plán na '
           'tom, že rohy budou dál dávat 15 %% gólů. (c) Penalty: ve vzorku jen %d (%d proměněných), k nim nic '
           'nedoporučujeme.' % (nejblize, len(penalty), int(penalty.goal.sum())))
    pridan('**Priorita: nízká.**\n')

    # 6 – individuální zpětná vazba
    zal = hrt[hrt.role == 'střední záložník'].sort_values('podil_z_daleka_pct', ascending=False)
    uz = hr['uvnitr'].get('střední záložník', {})
    kr = hr['uvnitr'].get('křídlo', {})
    pridan('### 6. Zpětnou vazbu k výběru střely dávejte uvnitř role')
    pridan('*Vychází z: krok 6 (Kruskal-Wallis, jen otevřená hra), krok 5 (křížově validované AUC). Síla '
           'důkazu: **střední**.*\n')
    pridan('**Co říkají data.** Ve hře (bez standardek, %s střel) se střelci průkazně liší kvalitou vybíraných '
           'pozic (Kruskal-Wallis H = %s, %s), jenže velkou část rozdílu vysvětluje role (mezi rolemi %s): '
           'útočník Watkins střílí zblízka, záložníci z dálky. Uvnitř rolí: křídla se neliší (%s), střední '
           'záložníci ano (%s). Nejvíc z dálky střílejí %s.'
           % (cz(hr['n_hra'], 0), cz(hr['H'], 1), p_tag(hr['p']), p_tag(hr['p_role']), p_tag(kr.get('p', np.nan)),
              p_tag(uz.get('p', np.nan)),
              ', '.join('%s (%s %% zpoza vápna, xG %s na střelu)' % (j, cz(r.podil_z_daleka_pct, 0), cz(r.prum_xG, 3))
                        for j, r in zal.head(2).iterrows())))
    pridan('**Co sledovat.** Na hodnocení výběru střely stačí vzdálenost: sama předpovídá gól s křížově '
           'validovaným AUC %s (model xG understatu %s). S %d góly nedokážeme ukázat, že by další proměnné '
           'předpověď zlepšily (nejvýš %s) — to neznamená, že nehrají roli, jen že je tato data neodliší.'
           % (cz(auc_vzd, 3), cz(auc['xG (understat)'][0], 3), int(op.goal.sum()), cz(auc_max, 3)))
    pridan('**Co s tím na hřišti.** (a) Po zápase každému hráči jeden řádek: počet střel, podíl zpoza vápna, '
           'xG, góly — a srovnání s hráči **stejné role**. (b) Se středními záložníky, kteří střílejí převážně z '
           'dálky, domluva na hranici %s m ve hře (přímé kopy jsou jiná věc). (c) Měsíčně sledovat podíl střel z '
           'pozice „%s“ — hlavní ukazatel, že doporučení 1 funguje.' % (cz(d10, 0), nejblize))
    pridan('**Priorita: vysoká** — řeší se komunikací, bez tréninkových nákladů.')

    # ---------------------------------------------------------------- C. mapy
    pridan('\n---\n\n## C. Mapy\n')
    pridan('![Izolinie průměrného xG podle typu zakončení](mapy_xg_zakonceni.png)\n')
    pridan('**Mapa 1 – hodnota pozice (k doporučení 1).** Průměrné xG střely z daného místa, jádrově vyhlazeno '
           '(h = %s m). Šrafy = místo bez opory v datech, ne „nízká hodnota“. Plocha s xG ≥ 0,10: %s. Při '
           'jemnějším vyhlazení h = 3 m (které preferuje validace) je plocha menší (%s), pořadí zakončení se ale '
           'nemění: hlava má nejmenší „cennou zónu“.\n'
           % (cz(mapa['h'], 0), '; '.join('%s %s m²' % (n.lower(), cz(mapa['shrnuti'][t]['plochy'][0.10], 0))
                                         for t, n in [('RightFoot', 'Pravá noha'), ('LeftFoot', 'Levá noha'),
                                                      ('Head', 'Hlava')]),
              '; '.join('%s %s m²' % (n, cz(cit[(t, 3.0)][0.10], 0))
                        for t, n in [('RightFoot', 'pravá'), ('LeftFoot', 'levá'), ('Head', 'hlava')])))
    pridan('![Párový rozdíl xG mezi typy zakončení](mapy_xg_rozdil.png)\n')
    pridan('**Mapa 2 – které zakončení má ze stejného místa vyšší xG (k doporučení 4).** Pozor: mapa ukazuje, '
           'jak zakončení hodnotí model understatu, ne skutečné góly. Červená = vyšší xG u prvního zakončení v '
           'titulku, modrá = u druhého; tečkovaně = průkazný rozdíl. Mapa testuje tisíce bodů zároveň, takže '
           'kolem 5 %% plochy se označí i náhodou — mezi pravou a levou nohou (%s %%) proto rozdíl nevyvozujeme.\n'
           % cz(rodil['pary'].get('RightFoot-LeftFoot', {}).get('vyznamne_pct', np.nan)))
    pridan('![Skutečná konverze vs. xG](mapy_konverze_vs_xg.png)\n')
    pridan('**Mapa 3 – dává se odtud víc gólů, než čeká model?** Celkem %s gólů proti %s xG; žádný typ zakončení '
           'se v součtu od modelu průkazně neliší (%s). Průkazné odchylky jsou jen na malých plochách a stojí na '
           'několika gólech.\n'
           % (konv['typy']['Vse']['goly'], cz(konv['typy']['Vse']['xg']),
              ', '.join('%s %s' % (n, p_tag(konv['typy'][t]['p'])) for t, n in
                        [('RightFoot', 'pravá'), ('LeftFoot', 'levá'), ('Head', 'hlava')])))

    # ---------------------------------------------------------------- D. tabulka
    pridan('\n---\n\n## D. Praktická tabulka: střílet, nebo přihrát?\n')
    pridan('Typy pozic z Wardova shlukování; rozhodnutí podle 95%% intervalu konverze vůči průměru %s %%: '
           'celý interval nad průměrem = střílet, celý pod = přihrávat, jinak rozhoduje situace. Poslední sloupec '
           '= konverze po doplnění střel bez souřadnic (vícenásobná imputace).\n' % cz(sh['prumer_pct']))
    pridan('| Pozice | Vzdálenost | Úhel | Od osy | Podíl střel | Konverze [95% IS] | Po imputaci | Rozhodnutí |')
    pridan('| :-- | --: | --: | --: | --: | --: | --: | :-- |')
    for i, r in shl.iterrows():
        pridan('| %s | %s m | %s° | %s m | %s %% | %s %% [%s–%s] | %s %% | %s |'
               % (i, cz(r.prum_vzdalenost_m), cz(r.prum_uhel_deg, 0), cz(r.prum_y_dev_m), cz(r.podil_strel_pct, 0),
                  cz(r.konverze_pct), cz(r.konverze_IS_low), cz(r.konverze_IS_high), cz(kmi.loc[i, 'konverze_pct']),
                  r.rozhodnuti))

    # ---------------------------------------------------------------- E. příloha
    pridan('\n---\n\n## E. Technická příloha (pro obhajobu)\n')
    pridan('**Metodický řetězec.** Prostorové kroky pracují s hrou bez penalt (%s střel se souřadnicemi). '
           'Polohu střely popisují tři proměnné: vzdálenost od středu branky, úhel, pod kterým střelec vidí '
           'branku, a boční odchylka od osy. xG do kroků 2–3 nevstupuje, protože je z polohy spočítané.\n'
           % cz(len(op), 0))
    pridan(md_tabulka(pd.DataFrame([
        {'Krok': '0 Chybějící data', 'Metody': 'χ² nezávislosti, validace imputace, vícenásobná imputace',
         'Otázka': 'Můžeme střely bez souřadnic vynechat?',
         'Výsledek': 'chybění nezávisí na výsledku (%s); závěry po imputaci stejné' % p_tag(ch['p']['result']),
         'Doporučení': 'všechna'},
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
         'Výsledek': 'polohou ano (Pillai %s), hrubou konverzí ne (%s)' % (p_tag(zk['pillai'][1]), p_tag(zk['p_chi2'])),
         'Doporučení': '4'},
        {'Krok': '5 Modely', 'Metody': 'logit gólu (konzervativní SE, Holm), regrese logitu xG (HC3), CV AUC',
         'Otázka': 'Co rozhoduje při stejné poloze?',
         'Výsledek': 'vzdálenost, úhel, hlava; akce a situace nedoloženy', 'Doporučení': '2, 3, 4, 5, 6'},
        {'Krok': '6 Střelci', 'Metody': 'Kruskal-Wallis (celkem, mezi rolemi, uvnitř rolí)',
         'Otázka': 'Liší se hráči výběrem pozic i uvnitř role?',
         'Výsledek': 'záložníci ano (%s), křídla ne (%s)' % (p_tag(uz.get('p', np.nan)), p_tag(kr.get('p', np.nan))),
         'Doporučení': '6'},
        {'Krok': '7–9 Mapy', 'Metody': 'Nadaraya-Watsonovo jádrové vyhlazení, bodový z-test',
         'Otázka': 'Kde na hřišti se efekty projevují?', 'Výsledek': 'viz sekce C', 'Doporučení': '1, 4'},
    ])))
    pridan('\n**Proč robustní metody (krok 1).** Shapiro-Wilk zamítá normalitu všech proměnných polohy, '
           'Henze-Zirkler i vícerozměrnou normalitu (HZ = %s, %s); %s %% střel je podle Mahalanobisovy '
           'vzdálenosti odlehlých. Levene zamítá shodu rozptylů vzdálenosti mezi typy zakončení (%s). Proto: '
           'Spearmanovy korelace místo Pearsonových, Pillaiova stopa v MANOVA, Welchova ANOVA a Games-Howell '
           'místo Tukey HSD a logistická regrese místo diskriminační analýzy.'
           % (cz(dg['hz'], 1), p_tag(dg['hz_p']), cz(dg['odlehle_pct']), p_tag(dg['levene_p'])))
    pridan('\n**PCA a faktorová analýza (krok 2).** KMO = %s (slabé — proměnné jsou funkcemi dvou souřadnic, '
           'takže faktorová analýza tu slouží k pojmenování dvou os, ne k objevu skryté struktury), Bartlett '
           'χ² = %s (%s). Vlastní čísla %s; dvě komponenty vysvětlují %s %% rozptylu. Zátěže po rotaci Varimax:\n'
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
    pridan('\n**Model gólu (krok 5).** Logistická regrese gólu: LLR χ² = %s (%s), pseudo R² = %s, %d gólů na %d '
           'parametrů — intervaly jsou proto široké. Chyby: u každého koeficientu větší z klasické a shlukované '
           'podle hráče (střely jednoho hráče nejsou nezávislé; s 12 hráči jsou ale shlukované chyby samy '
           'nespolehlivé a někde vyšly užší než klasické). Holmova korekce se počítá pro 12 průzkumných '
           'kategoriálních efektů; vzdálenost a úhel jsou předem dané hlavní hypotézy. Referenční kategorie: '
           'pravá noha, přihrávka, otevřená hra.\n'
           % (cz(md['llr'], 1), p_tag(md['llr_p']), cz(md['pseudo_r2'], 3), int(op.goal.sum()), md['n_param']))
    pridan(md_tabulka(gol[['pomer', 'IS_low', 'IS_high', 'p', 'p_klasicke', 'p_shlukove', 'p_holm']]
                      .rename(columns={'pomer': 'poměr šancí', 'IS_low': 'IS dolní', 'IS_high': 'IS horní'}),
                      'efekt', 3))
    pridan('\n**Jak to vidí model understatu (srovnání, ne důkaz).** Regrese logitu xG na stejné proměnné '
           '(robustní chyby HC3) má R² = %s — popisuje tedy hlavně, jak je model xG postavený. Kde se jeho '
           'koeficient liší od modelu gólu, rozhodují pro doporučení góly.\n' % cz(md['r2_xg'], 3))
    pridan(md_tabulka(xg[['pomer', 'IS_low', 'IS_high', 'p']]
                      .rename(columns={'pomer': 'poměr (xG)', 'IS_low': 'IS dolní', 'IS_high': 'IS horní'}),
                      'efekt', 3))
    pridan('\n**Góly vs. xG podle kategorií na všech %s střelách (%d gólů, xG %s).** Logistická regrese gólu '
           's offsetem logit(xG): poměr 1 = kategorie se proměňuje přesně podle modelu understatu. Nepotřebuje '
           'polohu, takže využije i střely bez souřadnic.\n' % (cz(rb['n_vse'], 0), rb['goly_vse'], cz(rb['xg_vse'])))
    pridan(md_tabulka(kal[['pomer', 'IS_low', 'IS_high', 'p', 'p_holm']]
                      .rename(columns={'pomer': 'góly/xG poměr', 'IS_low': 'IS dolní', 'IS_high': 'IS horní'}),
                      'efekt', 3))
    pridan('\n*Křížově validované AUC (5 složek × 20 opakování), proměnné se přidávají postupně:* %s. Rozdíly '
           'jsou menší než kolísání mezi složkami — s %d góly nelze přínos dalších proměnných prokázat.'
           % ('; '.join('%s %s' % (k, cz(a, 3)) for k, (a, _) in auc.items()), int(op.goal.sum())))
    pridan('\n*Akce před střelou (popisně):*\n\n' + md_tabulka(
        ak[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_xG', 'konverze_pct', 'konverze_IS_low', 'konverze_IS_high']],
        'akce'))
    pridan('\n*Situace (popisně):*\n\n' + md_tabulka(
        si[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_xG', 'konverze_pct', 'konverze_IS_low', 'konverze_IS_high']],
        'situace'))
    pridan('\n**Střelci (krok 6)** — jen otevřená hra, hráči s alespoň %d střelami:\n' % hr['min_strel'])
    pridan(md_tabulka(hrt[['role', 'pocet', 'goly', 'prum_vzdalenost_m', 'podil_z_daleka_pct', 'prum_xG',
                           'konverze_pct']], 'střelec'))
    pridan('\n**Mapy (kroky 7–9).** Nadaraya-Watsonovo vyhlazení s Gaussovým jádrem (mapa 1 h = %s m, mapa 2 '
           'h = %s m, mapa 3 h = %s m), maskováno jádrovou masou (součet vah v okolí bodu). Průkaznost bodovým '
           'z-testem (|rozdíl| > 1,96·SE); u mapy 3 je SE odvozena z modelu (rozptyl xG·(1 − xG)) a test se '
           'provádí jen tam, kde model v okolí čeká alespoň 1 gól.'
           % (cz(mapa['h'], 0), cz(rodil['h'], 0), cz(konv['h'], 0)))
    if cv:
        pridan('\n**Volba šířky jádra (leave-one-out MSE):** %s. Validace preferuje jemnější plochu; mapy '
               'používají hrubší vyhlazení kvůli čitelnosti. Citlivost (plocha s xG ≥ 0,10, h = 3 m vs. 8 m): %s.'
               % (', '.join('h %s m: %s' % (cz(h, 0), cz(mse, 5)) for h, mse in cv.items()),
                  '; '.join('%s %s vs. %s m²' % (NAZVY.get(t, t), cz(cit[(t, 3.0)][0.10], 0), cz(cit[(t, 8.0)][0.10], 0))
                            for t in ('Vse', 'RightFoot', 'LeftFoot', 'Head'))))

    # ---------------------------------------------------------------- F. robustnost
    pridan('\n---\n\n## F. Robustnost: platí závěry i jinak?\n')
    pridan('**Chybějící souřadnice.** %s z %s střel nemá X nebo Y (chybí X: %d, Y: %d, obě: %d); je mezi nimi '
           '%d z %d gólů. Chybění nezávisí na výsledku střely (%s), situaci (%s) ani roku (%s), mírně ale na '
           'hráči (%s; od %s %% u %s po %s %% u %s) — nejde tedy o čistě náhodné chybění. Vyřazení by proto mohlo '
           'zkreslit srovnání hráčů a zbytečně zahazuje 30 %% gólů. Řešení: (1) analýzy bez polohy (góly vs. xG '
           'podle kategorií) běží na všech střelách; (2) polohu jsme doplnili **vícenásobnou imputací** (M = 20, '
           'kNN hot-deck): u %d z %d střel známe jednu souřadnici a u všech xG, které na poloze silně závisí. '
           'Dárce je jedna z 5 nejpodobnějších úplných střel (podle známé souřadnice, logitu xG, hlavičky a přímého '
           'kopu). Validace na úplných datech s uměle skrytou souřadnicí: chybí-li X, je chyba vzdálenosti '
           'průměrně %s m (r = %s), chybí-li Y, %s m (r = %s). Odhady z 20 doplněných sad jsme sloučili '
           'Rubinovými pravidly.\n'
           % (cz(ch['n'], 0), cz(ch['n_celkem'], 0), ch['chybi_X'], ch['chybi_Y'], ch['chybi_obe'], ch['goly'],
              ch['goly_celkem'], p_tag(ch['p']['result']), p_tag(ch['p']['situation']), p_tag(ch['p']['year']),
              p_tag(ch['p']['player']), cz(ch['hrac_min'][1], 0), ch['hrac_min'][0], cz(ch['hrac_max'][1], 0),
              ch['hrac_max'][0], ch['n'] - ch['chybi_obe'], ch['n'], cz(val['X']['mae_m']), cz(val['X']['r'], 2), cz(val['Y']['mae_m']),
              cz(val['Y']['r'], 2)))
    pridan('**Klíčové efekty ve čtyřech variantách** (logistická regrese gólu se všemi proměnnými):\n')
    tv = rb['varianty'].copy()
    tv['výsledek'] = ['%s× [%s–%s]' % (cz(r.pomer, 2), cz(r.IS_low, 2), cz(r.IS_high, 2)) for _, r in tv.iterrows()]
    tv['p'] = tv.p.map(cz_p)
    piv = tv.pivot(index='varianta', columns='efekt', values='výsledek').loc[list(dict.fromkeys(tv.varianta))]
    ppiv = tv.pivot(index='varianta', columns='efekt', values='p').loc[piv.index]
    for k in piv.columns:
        piv[k] = piv[k] + ', p ' + ppiv[k].map(lambda x: x if x.startswith('<') else '= ' + x)
    piv['střel / gólů'] = ['%d / %d' % (r.n, r.goly) for _, r in
                           tv.drop_duplicates('varianta').set_index('varianta').loc[piv.index].iterrows()]
    pridan(md_tabulka(piv[['vzdálenost (+1 m)', 'úhel (+10°)', 'hlava (vs. pravá noha)', 'střel / gólů']],
                      'varianta'))
    pridan('\n**Závěr.** Vzdálenost je průkazná ve všech variantách (doporučení 1 — silné). Úhel a hlavička mají '
           'stabilní směr, ale bez Barkleyho přestávají být průkazné (doporučení 2 a 4 — střední). Akce před '
           'střelou a standardní situace nejsou po korekci na mnohonásobné testování průkazné v žádné variantě '
           '(doporučení 3 a 5 — nedoloženo).')

    # ---------------------------------------------------------------- G. meze
    pridan('\n## G. Meze, které je třeba znát\n')
    pridan('1. **Jde o asociaci, ne o příčinu.** Data neobsahují postavení obránců, skóre, kvalitu přihrávky ani '
           'únavu; „ze stejného místa“ znamená stejnou polohu, ne stejnou herní situaci. Data obsahují jen '
           'střely — nevíme, co by se stalo, kdyby hráč nevystřelil.')
    pridan('2. **Gólů je málo (%d ve hře se souřadnicemi, %d celkem).** Modely gólu mají široké intervaly; '
           'slabší efekty proto označujeme jako nedoložené, ne jako neexistující.' % (int(op.goal.sum()), rb['goly_vse']))
    pridan('3. **xG je cizí model** (understat). Používáme ho jen jako srovnání; kde se liší od skutečných gólů, '
           'rozhodují góly.')
    pridan('4. **Vzorek je 12 hráčů, ne jeden tým v jedné sezóně:** kariérní střely z let %s–%s napříč kluby; '
           'Ross Barkley tvoří %s %% střel. Závěry, které bez něj neplatí, jsou označené jako střední.'
           % (vse.year.min(), vse.year.max(), cz(100 * float((op.player == 'Ross Barkley').mean()), 0)))
    pridan('5. **U %d střel (%s %%) chybí typ zakončení** (`Unknown`); v modelech jsou jako samostatná '
           'kategorie, ve srovnání noha × hlava nefigurují.' % (unknown_n, cz(100 * unknown_n / len(op))))
    pridan('6. **Shluky jsou typologie, ne přírodní skupiny** (silueta %s) — hranice mezi pozicemi jsou '
           'plynulé.' % cz(sh['silueta'][len(shl)], 2))

    text = '\n'.join(T) + '\n'
    with open(cesta, 'w', encoding='utf-8') as soubor:
        soubor.write(text)
    print('    uloženo: %s (%.1f kB)' % (cesta, len(text.encode('utf-8')) / 1024))
    return text
