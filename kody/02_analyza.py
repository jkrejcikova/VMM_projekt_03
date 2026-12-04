# -*- coding: utf-8 -*-
"""
Semestrální projekt VMM – Střelecká úspěšnost (střely z fotbalových lig)
Skript 2: Vícerozměrná statistická analýza → DOPORUČENÍ PRO TRENÉRY

Výstupy skriptu (sjednoceny do jednoho dokumentu + jeho grafické přílohy):
  vystupy/doporuceni_pro_trenery.md  – sada doporučení pro trenérskou praxi; ke každému
                                       doporučení je doklad z dat, konkrétní cvičení a priorita.
  vystupy/mapy_xg_zakonceni.png      – mapa útočné poloviny s izoliniemi průměrného xG
                                       podle typu zakončení (pravá / levá / hlava).
  vystupy/mapy_konverze_vs_xg.png    – mapa rozdílu skutečné konverze a xG (góly − xG) podle typu
                                       zakončení; kde se dává víc/méně gólů, než čeká model.
  vystupy/mapy_xg_rozdil.png         – mapa párového rozdílu xG (pravá − levá, pravá − hlava,
                                       levá − hlava ve stejném místě), maskováno podle významnosti.

Metodika – každý krok je vícerozměrná metoda a vede ke konkrétnímu doporučení
(vše na hře bez penalt; poloha střely = vzdálenost, úhel, boční odchylka od osy):
  [1] Diagnostika rozdělení (Shapiro-Wilk, Henze-Zirkler, Mahalanobis D², Levene)
      → zdůvodňuje robustní metody v dalších krocích.
  [2] Struktura polohy (Spearman, parciální korelace, PCA, faktorová analýza s Varimax,
      logit gólu na faktorových skórech) → doporučení „úhel / hra na osu“.
  [3] Shlukování pozic (Ward, kontrola K-means, χ²) + logit gól ~ vzdálenost
      → doporučení „výběr pozice“ a tabulka střílet / přihrát.
  [4] Typ zakončení (Boxův M, MANOVA, Welch ANOVA, Games-Howell, χ²) → doporučení „hlava“.
  [5] Vícerozměrné modely (logistická regrese gólu, regrese logitu xG, křížově validované AUC)
      → doporučení „centr a dorážka“, „standardky“, „co sledovat“.
  [6] Střelci (Kruskal-Wallis) → individuální zpětná vazba.
  [7–9] Mapy (jádrové vyhlazení) → názorné podklady k doporučením.

Spuštění:
    python kody/02_analyza.py
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'sondy'))
sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from mplsoccer import Pitch

from scipy import stats
from scipy.cluster.hierarchy import linkage, fcluster
import pingouin as pg

import statsmodels.api as sm
from statsmodels.multivariate.manova import MANOVA

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA, FactorAnalysis
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, roc_auc_score, silhouette_score
from sklearn.model_selection import RepeatedStratifiedKFold

from pomucky import DATA, TYPY_ZAKONCENI, agregat, jadrova_masa, logit_p, mrizka, nacti, nw_plocha, wilson

warnings.filterwarnings('ignore')

VYSTUPY_DIR = ROOT.parent / 'vystupy'
VYSTUPY_DIR.mkdir(exist_ok=True)
SOUBOR_DOPORUCENI = VYSTUPY_DIR / 'doporuceni_pro_trenery.md'
SOUBOR_MAPA = VYSTUPY_DIR / 'mapy_xg_zakonceni.png'
SOUBOR_RODIL = VYSTUPY_DIR / 'mapy_xg_rozdil.png'
SOUBOR_KONVERZE = VYSTUPY_DIR / 'mapy_konverze_vs_xg.png'

# Geometrie: v datech je branka v x = 105 m, y = 34 m (hřiště 105 x 68 m).
BRANKA_X, BRANKA_Y = 105.0, 34.0

# Vyhlazení map: šířka jádra. Leave-one-out CV preferuje jemnější plochu (vid tisk pri spusteni),
# pro citelnost najevo se volí hrubší; tento kompromis je popsán v príloze dokumentu.
H_MAPA = 8.0
H_RODIL = 6.0
KROK_MAPA = 0.75
KROK_RODIL = 1.0
# Opora v datech = jádrová masa (součet nenormovaných vah v okolí bodu), NE Kishovo n_eff:
# n_eff je vůči měřítku vah invariantní, takže vycházelo vysoké i 30 m od nejbližší střely
# a mapa hlavy se kreslila přes celou půlku hřiště jako čistá extrapolace.
MIN_MASA_MAPA = 2.0
MIN_MASA_RODIL_SKUPINA = 2.0
# Párové srovnání v mapě rozdílu: (A, B) -> rozdíl A − B.
PARY_ZAKONCENI = [('RightFoot', 'LeftFoot'), ('RightFoot', 'Head'), ('LeftFoot', 'Head')]
# Mapa konverze vs. xG: gól je binární (0/1), proto širší jádro a vyšší požadovaná opora v datech.
H_KONVERZE = 8.0
KROK_KONVERZE = 1.0
MIN_MASA_KONVERZE = 5.0
# Průkaznost se testuje jen tam, kde model v okolí čeká aspoň tolik gólů (Σ w·xG); u vzácných
# jevů normální aproximace selhává – jeden gól z 38 m s xG 0,02 by jinak vyrobil „průkaznou“ oblast.
MIN_OCEK_GOLY_KONVERZE = 1.0

# Poloha střely: tři souřadnice, se kterými pracují kroky 1–4.
GEOMETRIE = ['dist_m', 'angle_deg', 'y_dev']
K_SHLUKU = 4
MIN_STREL_HRAC = 8
# Akce před střelou s dost střelami pro model; ostatní se slučují do „Other“.
AKCE_HLAVNI = ['Pass', 'Cross', 'TakeOn', 'Rebound', 'Aerial', 'Chipped']
POPISY_EFEKTU = {
    'dist_m': 'vzdálenost (+1 m)', 'uhel_10': 'úhel (+10°)',
    'typ_Head': 'hlava (vs. pravá noha)', 'typ_LeftFoot': 'levá noha (vs. pravá)',
    'typ_Unknown': 'zakončení neznámé (vs. pravá noha)',
    'akce_Cross': 'centr (vs. přihrávka)', 'akce_TakeOn': 'klička (vs. přihrávka)',
    'akce_Rebound': 'dorážka (vs. přihrávka)', 'akce_Aerial': 'souboj ve vzduchu (vs. přihrávka)',
    'akce_Chipped': 'přihrávka lobem (vs. přihrávka)', 'akce_Other': 'jiná akce (vs. přihrávka)',
    'sit_FromCorner': 'po rohu (vs. otevřená hra)', 'sit_SetPiece': 'standardka (vs. otevřená hra)',
    'sit_DirectFreekick': 'přímý kop (vs. otevřená hra)',
}

NAZVY_TYPU = {'Vse': 'Všechna zakončení', 'RightFoot': 'Pravá noha', 'LeftFoot': 'Levá noha',
              'Head': 'Hlava', 'Unknown': 'Neznámé'}
BARVY_SEKVENCE = ['#F2F7FB', '#C3DAEB', '#84B0D3', '#4A87BC', '#1F6BA4', '#0D4A78', '#062F50']

plt.rcParams.update({
    'font.size': 12, 'axes.labelsize': 13, 'axes.titlesize': 14, 'xtick.labelsize': 11,
    'ytick.labelsize': 11, 'legend.fontsize': 11, 'figure.titlesize': 15,
    'figure.facecolor': '#FFFFFF', 'axes.facecolor': '#FFFFFF', 'savefig.dpi': 220,
})


# --------------------------------------------------------------------------------------------
# Pomocné funkce
# --------------------------------------------------------------------------------------------
def cz(hodnota, mista=1):
    """Český zápis čísla (desetinná čárka); prázdné hodnoty vrátí pomlčku."""
    try:
        if hodnota is None or (isinstance(hodnota, float) and not np.isfinite(hodnota)):
            return '—'
        if isinstance(hodnota, (int, np.integer)) and mista == 0:
            return '{:,}'.format(int(hodnota)).replace(',', ' ')
        return ('{:,.%df}' % mista).format(float(hodnota)).replace(',', ' ').replace('.', ',')
    except (TypeError, ValueError):
        return str(hodnota)


def cz_p(p_hodnota):
    if p_hodnota is None or not np.isfinite(p_hodnota):
        return '—'
    return '< 0,001' if p_hodnota < 0.001 else cz(p_hodnota, 3)


def vyznam(p_hodnota, prah=0.05):
    return 'statisticky významný' if p_hodnota < prah else 'statisticky nevýznamný'


def rozhodni_h0(p_hodnota, alpha=0.05):
    return 'ZAMÍTÁME H0' if p_hodnota < alpha else 'NEZAMÍTÁME H0'


def md_tabulka(df, index_nazev=None):
    """Markdown tabulka z DataFrame (české čárky, zaokrouhleno na 2–3 místa)."""
    tab = df.copy()
    if index_nazev is not None:
        tab = tab.reset_index().rename(columns={'index': index_nazev})
    for sloupec in tab.columns:
        if pd.api.types.is_float_dtype(tab[sloupec]):
            tab[sloupec] = tab[sloupec].map(lambda x: '—' if pd.isna(x) else cz(x, 3))
        else:
            tab[sloupec] = tab[sloupec].map(lambda x: '—' if pd.isna(x) else str(x))
    hlavicky = list(tab.columns)
    radky = ['| ' + ' | '.join(hlavicky) + ' |', '|' + '|'.join([' :-- '] * len(hlavicky)) + '|']
    for _, r in tab.iterrows():
        radky.append('| ' + ' | '.join(r.tolist()) + ' |')
    return '\n'.join(radky)


def vypocti_kmo(data_df):
    """Kaiserova-Meyerova-Olkinova míra vzorkové adekvátnosti."""
    corr = np.array(data_df.corr().values, copy=True)
    inv_corr = np.linalg.pinv(corr)
    A = np.zeros_like(corr)
    for i in range(corr.shape[0]):
        for j in range(corr.shape[1]):
            A[i, j] = -inv_corr[i, j] / np.sqrt(inv_corr[i, i] * inv_corr[j, j])
    np.fill_diagonal(A, 0)
    np.fill_diagonal(corr, 0)
    num = np.sum(corr ** 2)
    return float(num / (num + np.sum(A ** 2)))


def vzdalenost_na_branku(x, y):
    return float(((BRANKA_X - x) ** 2 + (BRANKA_Y - y) ** 2) ** 0.5)


def prah_vzdalenosti(b0, b1, hladina):
    """Vzdálenost, pod níž model předpovídá alespoň danou pravděpodobnost gólu."""
    d = np.linspace(2.0, 40.0, 381)
    p = logit_p(b0, b1, d)
    if p.max() < hladina or p.min() > hladina:
        return float('nan')
    return float(np.interp(-hladina, -p, d))


# --------------------------------------------------------------------------------------------
# Příprava dat: jedna tabulka pro všechny kroky (hra bez penalt)
# --------------------------------------------------------------------------------------------
def priprav(op):
    """Odvozené proměnné společné všem krokům.

    y_dev  – boční odchylka od osy branky (m); spolu se vzdáleností a úhlem popisuje polohu střely.
    akce   – akce před střelou, řídké kategorie (< ~20 střel) sloučeny do „Other“.
    """
    df = op.copy()
    df['y_dev'] = (df.y_m - BRANKA_Y).abs()
    df['akce'] = df.lastAction.where(df.lastAction.isin(AKCE_HLAVNI), 'Other')
    return df


def _p_sloupec(tab):
    """Název sloupce s p-hodnotou (pingouin ho mezi verzemi přejmenovává)."""
    for kandidat in ('p_unc', 'p-unc', 'pval', 'p-val', 'p_val'):
        if kandidat in tab.columns:
            return kandidat
    return [c for c in tab.columns if c.lower().startswith('p')][-1]


def _profil(df, klic):
    """Počet, góly, konverze s Wilsonovým IS, xG a poloha pro každou skupinu."""
    t = agregat(df, klic)
    t['podil_strel_pct'] = 100 * t.pocet / len(df)
    t['prum_y_dev_m'] = df.groupby(klic, observed=False).y_dev.mean()
    meze = [wilson(g, n) for g, n in zip(t.goly, t.pocet)]
    t['konverze_IS_low'] = [m[0] for m in meze]
    t['konverze_IS_high'] = [m[1] for m in meze]
    return t


# --------------------------------------------------------------------------------------------
# Krok 1 – Diagnostika rozdělení: určuje, jaké metody smí následovat
# --------------------------------------------------------------------------------------------
def krok1_diagnostika(df):
    """Normalita (jedno- i vícerozměrná), odlehlé střely a shoda rozptylů.

    Výsledek neslouží trenérovi přímo; zdůvodňuje volbu robustních metod v krocích 2–5
    (Spearman, Pillaiova stopa, Games-Howell, logistická regrese místo diskriminační analýzy).
    """
    print('\n[1] Diagnostika rozdělení polohy střel (vzdálenost, úhel, boční odchylka)')
    sw = {}
    for kol in GEOMETRIE + ['xG']:
        W, p = stats.shapiro(df[kol])
        sw[kol] = (float(W), float(p))
        print('    Shapiro-Wilk %-10s W = %.4f, p = %s -> %s' % (kol, W, cz_p(p), rozhodni_h0(p)))
    hz = pg.multivariate_normality(df[GEOMETRIE])
    X = df[GEOMETRIE].to_numpy(float)
    rozdil = X - X.mean(axis=0)
    d2 = np.sum(rozdil @ np.linalg.pinv(np.cov(X, rowvar=False)) * rozdil, axis=1)
    odlehle = int((d2 > stats.chi2.ppf(0.975, df=len(GEOMETRIE))).sum())
    ty = df[df.shotType.isin(TYPY_ZAKONCENI)]
    L, L_p = stats.levene(*[s.dist_m for _, s in ty.groupby('shotType')], center='median')
    print('    Henze-Zirkler HZ = %.2f, p = %s -> %s' % (float(hz.hz), cz_p(float(hz.pval)),
                                                       rozhodni_h0(float(hz.pval))))
    print('    Mahalanobis D² nad 97,5%% kvantilem χ²(%d): %d střel (%.1f %%)'
          % (len(GEOMETRIE), odlehle, 100 * odlehle / len(df)))
    print('    Levene (vzdálenost podle zakončení) W = %.2f, p = %s -> %s' % (L, cz_p(L_p), rozhodni_h0(L_p)))
    return {'sw': sw, 'hz': float(hz.hz), 'hz_p': float(hz.pval), 'odlehle': odlehle,
            'odlehle_pct': 100 * odlehle / len(df), 'levene': float(L), 'levene_p': float(L_p)}


# --------------------------------------------------------------------------------------------
# Krok 2 – Struktura polohy: korelace, PCA a faktorová analýza (→ doporučení „úhel / osa“)
# --------------------------------------------------------------------------------------------
def krok2_struktura(df):
    """Z kolika nezávislých „os“ se skládá poloha střely a která z nich rozhoduje o gólu.

    Faktorové skóre (Varimax) se dosadí do logistické regrese gólu: poměr šancí na 1 SD
    každého faktoru říká, zda je důležitější hloubka (jak blízko), nebo šířka (jak moc z boku).
    """
    print('\n[2] Struktura polohy: Spearman, parciální korelace, PCA, faktorová analýza')
    kor = df[GEOMETRIE + ['xG', 'goal']].corr(method='spearman')
    print('    Spearmanova korelační matice:')
    print(kor.round(3).to_string())
    parc = {}
    for cil in ('goal', 'xG'):
        r = pg.partial_corr(data=df, x='angle_deg', y=cil, covar='dist_m', method='spearman')
        parc[cil] = (float(r.iloc[0]['r']), float(r.iloc[0][_p_sloupec(r)]))
        print('    Parciální Spearman úhel ~ %-4s | vzdálenost: r = %.3f, p = %s' % (cil, *parc[cil][:1],
                                                                                    cz_p(parc[cil][1])))

    kmo = vypocti_kmo(df[GEOMETRIE])
    R = df[GEOMETRIE].corr().to_numpy()
    n, p = len(df), len(GEOMETRIE)
    chi2_b = float(-(n - 1 - (2 * p + 5) / 6) * np.log(np.linalg.det(R)))
    p_b = float(stats.chi2.sf(chi2_b, p * (p - 1) // 2))
    Z = StandardScaler().fit_transform(df[GEOMETRIE])
    pca = PCA().fit(Z)
    var = 100 * pca.explained_variance_ratio_
    vl_cisla = pca.explained_variance_
    print('    KMO = %.3f | Bartlett χ² = %.1f, p = %s | PCA: %s (vlastní čísla %s)'
          % (kmo, chi2_b, cz_p(p_b), ', '.join('PC%d %.1f %%' % (i + 1, v) for i, v in enumerate(var)),
             ', '.join('%.2f' % x for x in vl_cisla)))

    fa = FactorAnalysis(n_components=2, rotation='varimax', random_state=42).fit(Z)
    zateze = pd.DataFrame(fa.components_.T, index=GEOMETRIE, columns=['F1', 'F2'])
    # Pojmenování podle dat: faktor s největší zátěží vzdálenosti = hloubka, druhý = šířka.
    f_hloubka = zateze.loc['dist_m'].abs().idxmax()
    f_sirka = 'F2' if f_hloubka == 'F1' else 'F1'
    skore = pd.DataFrame(fa.transform(Z), columns=['F1', 'F2'], index=df.index)
    # Znaménka sjednotit: kladná hloubka = blíž k brance, kladná šířka = víc z boku.
    if np.corrcoef(skore[f_hloubka], df.dist_m)[0, 1] > 0:
        skore[f_hloubka] *= -1
        zateze[f_hloubka] *= -1
    if np.corrcoef(skore[f_sirka], df.y_dev)[0, 1] < 0:
        skore[f_sirka] *= -1
        zateze[f_sirka] *= -1
    zateze = zateze.rename(columns={f_hloubka: 'hloubka', f_sirka: 'šířka'})[['hloubka', 'šířka']]
    skore = skore.rename(columns={f_hloubka: 'hloubka', f_sirka: 'sirka'})[['hloubka', 'sirka']]
    skore = (skore - skore.mean()) / skore.std()
    print('    Zátěže po Varimax rotaci (hloubka: + = blíž k brance, šířka: + = víc z boku):')
    print(zateze.round(3).to_string())
    mod = sm.Logit(df.goal, sm.add_constant(skore)).fit(disp=False)
    ci = np.exp(mod.conf_int())
    faktory = pd.DataFrame({'OR_na_1SD': np.exp(mod.params), 'IS_low': ci[0], 'IS_high': ci[1],
                            'p': mod.pvalues}).drop('const')
    print('    Logit gólu na faktorových skórech (OR na 1 SD):')
    print(faktory.round(3).to_string())
    return {'kor': kor, 'parc': parc, 'kmo': kmo, 'bartlett': chi2_b, 'bartlett_p': p_b,
            'var': var, 'vlastni_cisla': vl_cisla, 'zateze': zateze, 'faktory': faktory}


# --------------------------------------------------------------------------------------------
# Krok 3 – Shlukování střel podle polohy (→ doporučení „výběr pozice“, tabulka střílet/přihrát)
# --------------------------------------------------------------------------------------------
def _jmeno_shluku(r):
    hloubka = 'blízko' if r.prum_vzdalenost_m < 13 else ('vápno' if r.prum_vzdalenost_m < 20 else 'dálka')
    strana = '' if hloubka == 'blízko' else (' – osa' if r.prum_y_dev_m < 7 else ' – bok')
    return hloubka + strana


def krok3_shluky(df):
    """Typy střeleckých pozic z Wardova shlukování (vzdálenost, úhel, boční odchylka; bez xG).

    xG do shlukování nevstupuje: je z polohy spočítané, takže by shluky jen kopírovaly xG model.
    Počet shluků K_SHLUKU je zvolen pro čitelnost (silueta pro k = 2–6 se tiskne pro kontrolu);
    stabilita řezu se ověřuje shodou s K-means (upravený Randův index).
    """
    print('\n[3] Shlukování střel podle polohy (Ward, kontrola K-means)')
    Z = StandardScaler().fit_transform(df[GEOMETRIE])
    link = linkage(Z, method='ward')
    silueta = {k: float(silhouette_score(Z, fcluster(link, k, 'maxclust'))) for k in range(2, 7)}
    print('    silueta: %s' % ', '.join('k = %d: %.3f' % kv for kv in silueta.items()))
    stitky = fcluster(link, K_SHLUKU, 'maxclust')
    km = KMeans(n_clusters=K_SHLUKU, random_state=42, n_init=15).fit(Z)
    ari = float(adjusted_rand_score(stitky, km.labels_))

    surove = df.assign(shluk=stitky)
    t = _profil(surove, 'shluk').sort_values('prum_vzdalenost_m')
    t.index = [_jmeno_shluku(r) for _, r in t.iterrows()]
    prejmenovani = dict(zip(_profil(surove, 'shluk').sort_values('prum_vzdalenost_m').index, t.index))
    df_s = surove.assign(shluk=surove.shluk.map(prejmenovani))

    prumer = 100 * float(df.goal.mean())
    # Pravidlo podle 95% IS konverze vůči průměru: celý interval nad = střílet, celý pod = přihrávat,
    # interval průměr překrývá = rozhoduje situace (volný prostor, tlak obránce).
    t['rozhodnuti'] = ['střílet' if r.konverze_IS_low > prumer
                       else ('přihrávat, střílet jen výjimkou' if r.konverze_IS_high < prumer
                             else 'střílet, když je volno; jinak hledat přihrávku')
                       for _, r in t.iterrows()]
    chi2, p_chi2, dof, _ = stats.chi2_contingency(pd.crosstab(df_s.shluk, df_s.goal))
    print('    Ward k = %d: silueta %.3f, shoda s K-means ARI = %.3f | χ² konverze × shluk = %.1f (df = %d), p = %s'
          % (K_SHLUKU, silueta[K_SHLUKU], ari, chi2, dof, cz_p(p_chi2)))
    print(t[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_uhel_deg', 'prum_y_dev_m', 'prum_xG',
             'konverze_pct', 'konverze_IS_low', 'konverze_IS_high', 'rozhodnuti']].round(2).to_string())

    # Hranice vzdálenosti: jednorozměrný logit gól ~ vzdálenost (jen pro snadno sdělitelné číslo).
    mod = sm.Logit(df.goal, sm.add_constant(df[['dist_m']])).fit(disp=False)
    b0, b1 = float(mod.params['const']), float(mod.params['dist_m'])
    prahy = {h: prah_vzdalenosti(b0, b1, h) for h in (0.20, 0.15, 0.10, 0.05)}
    print('    Logit gól ~ vzdálenost: OR za 1 m = %.3f; P(gól) klesá pod 10 %% při %.1f m, pod 5 %% při %.1f m'
          % (np.exp(b1), prahy[0.10], prahy[0.05]))

    # Ilustrace páky: přesun části střel z podprůměrných shluků do nadprůměrných.
    slabe = t.index[t.konverze_pct < prumer]
    silne = t.index[t.konverze_pct >= prumer]
    vaha = t.pocet / t.pocet.sum()
    presun = {}
    for podil in (0.10, 0.20, 0.30):
        nova = vaha.copy()
        uvolneno = float(nova[slabe].sum()) * podil
        nova[slabe] *= 1 - podil
        nova[silne] += uvolneno * vaha[silne] / vaha[silne].sum()
        presun[podil] = 100 * float((nova * t.konverze_pct / 100).sum())
    return {'tabulka': t, 'silueta': silueta, 'ari': ari, 'chi2': float(chi2), 'p_chi2': float(p_chi2),
            'prumer_pct': prumer, 'OR_m': float(np.exp(b1)), 'p_vzd': float(mod.pvalues['dist_m']),
            'prahy': prahy, 'presun': presun, 'slabe': list(slabe), 'silne': list(silne),
            'podil_slabe_pct': 100 * float(vaha[slabe].sum())}


# --------------------------------------------------------------------------------------------
# Krok 4 – Typ zakončení: MANOVA polohy + post-hoc (→ doporučení „hlava“, párové mapy)
# --------------------------------------------------------------------------------------------
def krok4_zakonceni(df):
    """Liší se pravá noha, levá noha a hlava tím, ODKUD se střílí?

    Boxův M ověřuje shodu kovariančních matic; protože ji data zamítají, rozhoduje Pillaiova
    stopa (nejrobustnější z MANOVA statistik). Post-hoc Games-Howell – nepředpokládá shodné rozptyly
    (Levene v kroku 1 je zamítá), proto nahrazuje Tukey HSD.
    """
    print('\n[4] Typ zakončení: kde se ze kterého střílí (MANOVA, Welch ANOVA, Games-Howell)')
    ty = df[df.shotType.isin(TYPY_ZAKONCENI)].copy()
    t = _profil(ty, 'shotType').loc[TYPY_ZAKONCENI]
    box = pg.box_m(ty, dvs=['dist_m', 'angle_deg'], group='shotType')
    box_chi2, box_p = float(box.iloc[0]['Chi2']), float(box.iloc[0][_p_sloupec(box)])
    stat = MANOVA.from_formula('dist_m + angle_deg ~ shotType', data=ty).mv_test().results['shotType']['stat']
    pillai = (float(stat.loc["Pillai's trace", 'Value']), float(stat.loc["Pillai's trace", 'Pr > F']))
    wilks = (float(stat.loc["Wilks' lambda", 'Value']), float(stat.loc["Wilks' lambda", 'Pr > F']))
    print('    Boxův M χ² = %.1f, p = %s | MANOVA Pillai = %.3f (p = %s), Wilks λ = %.3f (p = %s)'
          % (box_chi2, cz_p(box_p), pillai[0], cz_p(pillai[1]), wilks[0], cz_p(wilks[1])))
    welch, posthoc = {}, {}
    for kol in ('dist_m', 'angle_deg'):
        w = pg.welch_anova(data=ty, dv=kol, between='shotType')
        welch[kol] = (float(w.iloc[0]['F']), float(w.iloc[0][_p_sloupec(w)]))
        gh = pg.pairwise_gameshowell(data=ty, dv=kol, between='shotType')
        posthoc[kol] = {'%s–%s' % (r.A, r.B): (float(r['diff']), float(r[_p_sloupec(gh)])) for _, r in gh.iterrows()}
        print('    %-9s Welch F = %.1f, p = %s | Games-Howell: %s'
              % (kol, *welch[kol][:1], cz_p(welch[kol][1]),
                 '; '.join('%s rozdíl %.1f (p = %s)' % (k, d, cz_p(pp)) for k, (d, pp) in posthoc[kol].items())))
    chi2, p_chi2, dof, _ = stats.chi2_contingency(pd.crosstab(ty.shotType, ty.goal))
    print(t[['pocet', 'goly', 'prum_vzdalenost_m', 'prum_uhel_deg', 'prum_xG', 'konverze_pct',
             'konverze_IS_low', 'konverze_IS_high']].round(2).to_string())
    print('    χ² konverze × zakončení = %.2f (df = %d), p = %s' % (chi2, dof, cz_p(p_chi2)))
    return {'tabulka': t, 'box_chi2': box_chi2, 'box_p': box_p, 'pillai': pillai, 'wilks': wilks,
            'welch': welch, 'posthoc': posthoc, 'chi2': float(chi2), 'p_chi2': float(p_chi2)}


# --------------------------------------------------------------------------------------------
# Krok 5 – Vícerozměrné modely: co rozhoduje při STEJNÉ poloze (→ centr, standardky, hlava)
# --------------------------------------------------------------------------------------------
def _navrh(df):
    """Návrhová matice: poloha + typ zakončení + akce před střelou + situace (referenční kategorie
    pravá noha, přihrávka, otevřená hra). Úhel v jednotkách 10°, aby poměr šancí byl čitelný."""
    X = pd.DataFrame({'dist_m': df.dist_m, 'uhel_10': df.angle_deg / 10.0}, index=df.index)
    for prefix, sloupec, ref in (('typ', 'shotType', 'RightFoot'), ('akce', 'akce', 'Pass'),
                                 ('sit', 'situation', 'OpenPlay')):
        d = pd.get_dummies(df[sloupec], prefix=prefix, dtype=float)
        X = pd.concat([X, d.drop(columns='%s_%s' % (prefix, ref))], axis=1)
    return X


def _efekty(model, transform=np.exp):
    ci = model.conf_int()
    t = pd.DataFrame({'pomer': transform(model.params), 'IS_low': transform(ci[0]),
                      'IS_high': transform(ci[1]), 'p': model.pvalues}).drop('const')
    t.index = [POPISY_EFEKTU.get(i, i) for i in t.index]
    return t


def krok5_modely(df):
    """Dva modely se stejnými prediktory:

    (a) logistická regrese GÓLU – co mění pravděpodobnost gólu (málo gólů → široké intervaly);
    (b) lineární regrese logitu xG (robustní SE HC3) – co mění KVALITU ŠANCE; má sílu všech střel.
    Oba drží polohu konstantní, takže „centr“ znamená „centr ze stejného místa“, ne „centr, který
    dostal střelce blíž“. K tomu křížově validované AUC vnořených modelů: kolik každá skupina
    proměnných přidá k předpovědi gólu.
    """
    print('\n[5] Vícerozměrné modely: logistická regrese gólu a regrese kvality šance (logit xG)')
    X = _navrh(df)
    Xc = sm.add_constant(X)
    logit = sm.Logit(df.goal, Xc).fit(disp=False, maxiter=200)
    ef_gol = _efekty(logit)
    lxg = np.log(df.xG / (1 - df.xG))
    ols = sm.OLS(lxg, Xc).fit(cov_type='HC3')
    ef_xg = _efekty(ols)
    print('    Logit gólu: LLR χ² = %.1f, p = %s, pseudo R² = %.3f, %d gólů / %d parametrů'
          % (logit.llr, cz_p(logit.llr_pvalue), logit.prsquared, int(df.goal.sum()), X.shape[1]))
    print(ef_gol.round(3).to_string())
    print('    Regrese logit(xG): R² = %.3f' % ols.rsquared)
    print(ef_xg.round(3).to_string())

    # Vnořené modely – křížově validované AUC (5 složek × 20 opakování).
    skupiny = [('vzdálenost', ['dist_m']), ('+ úhel', ['uhel_10']),
               ('+ typ zakončení', [c for c in X if c.startswith('typ_')]),
               ('+ akce před střelou', [c for c in X if c.startswith('akce_')]),
               ('+ situace', [c for c in X if c.startswith('sit_')])]
    y = df.goal.to_numpy()
    deleni = list(RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=42).split(X, y))
    auc, sloupce = {}, []
    auc['xG (understat)'] = (float(np.mean([roc_auc_score(y[te], df.xG.to_numpy()[te]) for _, te in deleni])), np.nan)
    for jmeno, nove in skupiny:
        sloupce += nove
        M = sm.add_constant(X[sloupce]).to_numpy(float)
        sk = []
        for tr, te in deleni:
            try:
                m = sm.Logit(y[tr], M[tr]).fit(disp=False, maxiter=200)
                sk.append(roc_auc_score(y[te], m.predict(M[te])))
            except Exception:  # dokonalá separace v některé složce
                continue
        auc[jmeno] = (float(np.mean(sk)), float(np.std(sk)))
    print('    Křížově validované AUC: %s' % '; '.join('%s %.3f' % (k, a) for k, (a, _) in auc.items()))
    return {'gol': ef_gol, 'xg': ef_xg, 'llr': float(logit.llr), 'llr_p': float(logit.llr_pvalue),
            'pseudo_r2': float(logit.prsquared), 'r2_xg': float(ols.rsquared), 'n_param': int(X.shape[1]),
            'auc': auc, 'akce': _profil(df, 'akce').sort_values('pocet', ascending=False),
            'situace': _profil(df, 'situation').sort_values('pocet', ascending=False)}


# --------------------------------------------------------------------------------------------
# Krok 6 – Střelci (→ individuální zpětná vazba)
# --------------------------------------------------------------------------------------------
def krok6_strelci(df):
    print('\n[6] Střelci: liší se kvalitou vybíraných pozic? (Kruskal-Wallis)')
    t = _profil(df, 'player')
    t = t[t.pocet >= MIN_STREL_HRAC].sort_values('prum_xG')
    H, p = stats.kruskal(*[df.loc[df.player == h, 'xG'] for h in t.index])
    t['podil_z_daleka_pct'] = [100 * float((df.loc[df.player == h, 'dist_m'] > 16.5).mean()) for h in t.index]
    print('    %d střelců s n ≥ %d: H = %.2f, p = %s' % (len(t), MIN_STREL_HRAC, H, cz_p(p)))
    print(t[['pocet', 'goly', 'prum_vzdalenost_m', 'podil_z_daleka_pct', 'prum_xG', 'konverze_pct']]
          .round(2).to_string())
    return {'tabulka': t, 'H': float(H), 'p': float(p), 'min_strel': MIN_STREL_HRAC}


# --------------------------------------------------------------------------------------------
# Mapy
# --------------------------------------------------------------------------------------------
def _hriste(ax):
    pitch = Pitch(pitch_type='custom', pitch_color='grass', line_color='white', stripe_color='#c2d59d',
                  stripe=True, pitch_length=105, pitch_width=68, linewidth=1.5, goal_type='line',
                  line_zorder=3.2, half=True)
    pitch.draw(ax=ax)
    ax.set_xlim(50.5, 107.5)
    ax.set_ylim(-2.0, 70.0)
    ax.set_axis_on()
    ax.set_xticks(np.arange(60, 106, 15))
    ax.set_yticks(np.arange(0, 69, 15))
    ax.tick_params(labelsize=8, colors='#555555', length=3)
    for bok in ax.spines.values():
        bok.set_visible(False)
    ax.set_aspect('equal')


def _plochy_nad_prahem(z, krok, prahy=(0.10, 0.05)):
    """Jak velká plocha hřiště (v m²) má vyhlazené xG alespoň danou hodnotu.

    Nahrazuje původní „značku maxima": vyhlazená plocha xG roste k brance monotónně, takže
    maximum leží vždy na brankové čáře – to není místo, odkud by šlo střílet, a tedy ani
    užitečná informace. Trenéra zajímá rozloha pásma nad prahem, tedy jak velká „lepší zóna"
    skutečně je.
    """
    return {prah: float(np.nansum(z >= prah) * krok ** 2) for prah in prahy}


def mapa_xg(op):
    """Izolinie průměrného xG podle typu zakončení (požadovaná mapa)."""
    print('\n[7] Mapa izolinií xG podle typu zakončení')
    xx, yy = mrizka(krok=KROK_MAPA)
    typy = ['Vse'] + TYPY_ZAKONCENI
    plochy = {}
    for typ in typy:
        vzorek = op if typ == 'Vse' else op[op.shotType == typ]
        z, _se, _n_eff = nw_plocha(vzorek.x_m, vzorek.y_m, vzorek.xG, xx, yy, H_MAPA)
        masa = jadrova_masa(vzorek.x_m, vzorek.y_m, xx, yy, H_MAPA)
        maskovana = z.copy()
        maskovana[masa < MIN_MASA_MAPA] = np.nan
        plochy[typ] = {'z': maskovana, 'masa': masa, 'prah': MIN_MASA_MAPA, 'n': len(vzorek)}

    hodnoty = np.concatenate([plochy[t]['z'].ravel() for t in typy[1:]])
    urovne = np.unique(np.round(np.nanpercentile(hodnoty, [5, 20, 40, 60, 80, 95]), 3))
    cmap = LinearSegmentedColormap.from_list('xg', BARVY_SEKVENCE, N=256)
    print('    úrovně izolinií: %s' % ', '.join(cz(u, 3) for u in urovne))

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 12.6))
    shrnuti = {}
    for ax, typ in zip(axes.ravel(), typy):
        data = plochy[typ]
        _hriste(ax)
        ax.contourf(xx, yy, data['masa'], levels=[-np.inf, data['prah']], colors='#BFC5CB',
                    alpha=0.55, hatches=['///'], zorder=1.3)
        # extend='max': bez něj contourf nevyplní hodnoty nad nejvyšší úrovní a nejcennější
        # prostor před brankou zůstal na mapě jako prázdný trávník.
        ax.contourf(xx, yy, data['z'], levels=urovne, cmap=cmap, alpha=0.80, zorder=1.7, extend='max')
        cs = ax.contour(xx, yy, data['z'], levels=urovne, colors='#0A2A45', linewidths=1.2, zorder=3.4)
        ax.clabel(cs, fmt='%.2f', fontsize=8.5, colors='#0A2A45', inline=True)
        vzorek = op if typ == 'Vse' else op[op.shotType == typ]
        ax.scatter(vzorek.x_m, vzorek.y_m, s=7, c='#222222', alpha=0.22, zorder=2.8)
        plochy_prahu = _plochy_nad_prahem(data['z'], KROK_MAPA)
        pokryti = 100 * float(np.isfinite(data['z']).mean())
        ax.set_title('%s (n = %d)\nxG ≥ 0,10 na %s m² · xG ≥ 0,05 na %s m²'
                     % (NAZVY_TYPU[typ], data['n'], cz(plochy_prahu[0.10], 0), cz(plochy_prahu[0.05], 0)),
                     fontsize=12, fontweight='bold')
        shrnuti[typ] = {'n': data['n'], 'pokryti_pct': pokryti, 'plochy': plochy_prahu}
        print('    %-18s n = %3d | plocha s oporou %5.1f %% | xG ≥ 0,10 na %5.0f m² | xG ≥ 0,05 na %5.0f m²'
              % (NAZVY_TYPU[typ], data['n'], pokryti, plochy_prahu[0.10], plochy_prahu[0.05]))

    fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(urovne.min(), urovne.max())),
                 ax=axes, shrink=0.62, pad=0.06, extend='max').set_label('Průměrné xG', fontsize=12, labelpad=10)
    fig.suptitle('Izolinie průměrného xG podle typu zakončení (jádrové vyhlazení, h = %.0f m)' % H_MAPA,
                 fontsize=15, fontweight='bold', y=0.995)
    fig.savefig(SOUBOR_MAPA, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('    uloženo: %s' % SOUBOR_MAPA.name)
    return {'urovne': urovne, 'shrnuti': shrnuti, 'h': H_MAPA}


def mapa_rozdil(op):
    """Párový rozdíl ploch xG mezi dvěma typy zakončení ve stejném místě (A − B).

    Tři panely: pravá − levá, pravá − hlava, levá − hlava. Kladná hodnota (červená) = typ A
    má v okolí bodu vyšší průměrné xG než typ B, záporná (modrá) = vyšší má typ B.
    """
    print('\n[8] Mapa párového rozdílu xG mezi typy zakončení (A − B)')
    xx, yy = mrizka(krok=KROK_RODIL)
    plochy = {}
    for typ in TYPY_ZAKONCENI:
        s = op[op.shotType == typ]
        m, se, _ = nw_plocha(s.x_m, s.y_m, s.xG, xx, yy, H_RODIL)
        plochy[typ] = {'m': m, 'se': se, 'masa': jadrova_masa(s.x_m, s.y_m, xx, yy, H_RODIL), 'n': len(s)}

    vys = {}
    for typ_a, typ_b in PARY_ZAKONCENI:
        a, b = plochy[typ_a], plochy[typ_b]
        rodil = a['m'] - b['m']
        se = np.sqrt(a['se'] ** 2 + b['se'] ** 2)
        # obě skupiny musí mít v okolí bodu oporu v datech
        podporano = (a['masa'] >= MIN_MASA_RODIL_SKUPINA) & (b['masa'] >= MIN_MASA_RODIL_SKUPINA)
        vyznamne = podporano & (np.abs(rodil) > 1.96 * se)
        klic = '%s-%s' % (typ_a, typ_b)
        vys[klic] = {'a': typ_a, 'b': typ_b, 'n_a': a['n'], 'n_b': b['n'],
                     'rodil': np.where(podporano, rodil, np.nan),
                     # šrafujeme pouze místa bez opory v datech; místa bez důkazu zůstávají bez šrafu
                     'bez_dat': np.where(podporano, np.nan, 1.0),
                     # hranice významných oblastí se kreslí tučnou čarou
                     'vyznamne_bin': np.where(vyznamne, 1.0, np.nan),
                     'podporano_pct': 100 * float(podporano.mean()),
                     'vyznamne_pct': 100 * float(vyznamne.mean()),
                     # plus = průkazně lepší A, minus = průkazně lepší B
                     'vyznamne_plus_pct': 100 * float((vyznamne & (rodil > 0)).mean()),
                     'vyznamne_minus_pct': 100 * float((vyznamne & (rodil < 0)).mean())}
        d = vys[klic]
        print('    %-11s − %-11s | podpořeno %5.1f %% | významně %5.2f %% (lepší A %.2f %%, lepší B %.2f %%)'
              % (NAZVY_TYPU[typ_a], NAZVY_TYPU[typ_b], d['podporano_pct'], d['vyznamne_pct'],
                 d['vyznamne_plus_pct'], d['vyznamne_minus_pct']))

    hodnoty = np.nanmax([np.nanmax(np.abs(v['rodil'])) for v in vys.values()])
    hranice = max(0.02, float(np.round(hodnoty, 2)))
    norm = TwoSlopeNorm(vmin=-hranice, vcenter=0.0, vmax=hranice)
    cmap = matplotlib.colormaps['coolwarm']
    barva_a, barva_b = cmap(0.92), cmap(0.08)

    fig, axes = plt.subplots(1, 3, figsize=(19.5, 8.8))
    for ax, data in zip(axes, vys.values()):
        nazev_a, nazev_b = NAZVY_TYPU[data['a']], NAZVY_TYPU[data['b']]
        _hriste(ax)
        ax.contourf(xx, yy, data['rodil'], levels=15, norm=norm, cmap=cmap, alpha=0.85, zorder=1.7)
        urovne_d = [-hranice, -0.75 * hranice, -0.4 * hranice, 0.0, 0.4 * hranice, 0.75 * hranice, hranice]
        cs = ax.contour(xx, yy, data['rodil'], levels=urovne_d, colors='#444444',
                        linewidths=0.8, linestyles='solid', zorder=3.4)
        ax.clabel(cs, fmt='%.2f', fontsize=8.5, colors='#0A2A45', inline=True)
        ax.contourf(xx, yy, data['bez_dat'], levels=[0.5, 1.5], colors='#8C8C8C', alpha=0.45,
                    hatches=['///'], zorder=1.4)
        if data['vyznamne_pct'] > 0:
            ax.contourf(xx, yy, np.nan_to_num(data['vyznamne_bin']), levels=[0.5, 1.5], colors='none',
                        hatches=['..'], zorder=3.5)
            ax.contour(xx, yy, np.nan_to_num(data['vyznamne_bin']), levels=[0.5], colors='#000000',
                       linewidths=2.4, zorder=3.6)
        kratce = {'RightFoot': 'pravá', 'LeftFoot': 'levá', 'Head': 'hlava'}
        ax.set_title('%s − %s  (n = %d / %d)\nprůkazně lepší: %s %s %% · %s %s %%'
                     % (nazev_a, nazev_b.lower(), data['n_a'], data['n_b'], kratce[data['a']],
                        cz(data['vyznamne_plus_pct']), kratce[data['b']], cz(data['vyznamne_minus_pct'])),
                     fontsize=11.5, fontweight='bold')
        # legenda barev přímo v panelu: která barva patří kterému zakončení
        ax.text(0.02, 0.015, '■ lepší %s' % nazev_a.lower(), transform=ax.transAxes, fontsize=10,
                color=barva_a, fontweight='bold', va='bottom', ha='left', zorder=5,
                bbox=dict(facecolor='white', alpha=0.85, edgecolor='none', pad=2))
        ax.text(0.98, 0.015, '■ lepší %s' % nazev_b.lower(), transform=ax.transAxes, fontsize=10,
                color=barva_b, fontweight='bold', va='bottom', ha='right', zorder=5,
                bbox=dict(facecolor='white', alpha=0.85, edgecolor='none', pad=2))
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axes, shrink=0.8, pad=0.015).set_label(
        'Rozdíl průměrného xG (první − druhé zakončení)', fontsize=11, labelpad=10)
    fig.suptitle('Které ze dvou zakončení má ze stejného místa vyšší xG? (h = %.0f m; šrafy = bez opory '
                 'v datech, tečkovaně s tlustou černou hranicí = průkazný rozdíl)' % H_RODIL,
                 fontsize=15, fontweight='bold', y=0.86)
    fig.savefig(SOUBOR_RODIL, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('    uloženo: %s' % SOUBOR_RODIL.name)
    vracene = ('rodil', 'bez_dat', 'vyznamne_bin')
    return {'h': H_RODIL, 'hranice': hranice,
            'pary': {k: {kk: vv for kk, vv in d.items() if kk not in vracene} for k, d in vys.items()}}


def _vahy(x, y, xx, yy, h):
    gx, gy = xx.ravel(), yy.ravel()
    X, Y = np.asarray(x, float), np.asarray(y, float)
    return np.exp(-((gx[:, None] - X[None, :]) ** 2 + (gy[:, None] - Y[None, :]) ** 2) / (2.0 * h * h))


def _vazeny_soucet(x, y, v, xx, yy, h):
    """Σ w·v v okolí každého bodu mřížky (např. kolik gólů tam čeká model)."""
    return (_vahy(x, y, xx, yy, h) @ np.asarray(v, float)).reshape(xx.shape)


def _se_pod_h0(x, y, rozptyl, xx, yy, h):
    """SE vyhlazeného průměru s Gaussovými vahami w: sqrt(Σ w² σ²) / Σ w."""
    W = _vahy(x, y, xx, yy, h)
    with np.errstate(invalid='ignore', divide='ignore'):
        se = np.sqrt((W ** 2) @ np.asarray(rozptyl, float)) / W.sum(axis=1)
    return se.reshape(xx.shape)


def mapa_konverze(op):
    """Skutečná konverze vs. xG ze stejného místa, podle typu zakončení.

    Pro každou střelu d = gól − xG (gól 0/1). Vyhlazený průměr d v okolí bodu = o kolik se
    odtud skutečně dávalo víc (kladné) nebo méně (záporné) gólů na střelu, než čekal model.
    Protože jde o stejné střely, rozdíl se vyhlazuje přímo (párově) a SE vychází z rozptylu d.
    """
    print('\n[9] Mapa skutečné konverze vs. xG podle typu zakončení (góly − xG)')
    xx, yy = mrizka(krok=KROK_KONVERZE)
    typy = ['Vse'] + TYPY_ZAKONCENI
    vys = {}
    for typ in typy:
        s = op if typ == 'Vse' else op[op.shotType == typ]
        d = s.goal.astype(float) - s.xG
        m, _, _ = nw_plocha(s.x_m, s.y_m, d, xx, yy, H_KONVERZE)
        masa = jadrova_masa(s.x_m, s.y_m, xx, yy, H_KONVERZE)
        # SE za H0 „model sedí“: Var(gól − xG) = xG·(1 − xG) pro každou střelu. Empirický rozptyl d
        # v okolí bez gólů je téměř nulový a dělal by z každého „žádný gól“ falešně průkazný rozdíl.
        se = _se_pod_h0(s.x_m, s.y_m, s.xG * (1 - s.xG), xx, yy, H_KONVERZE)
        ocek_goly = _vazeny_soucet(s.x_m, s.y_m, s.xG, xx, yy, H_KONVERZE)
        podporano = masa >= MIN_MASA_KONVERZE
        vyznamne = podporano & (ocek_goly >= MIN_OCEK_GOLY_KONVERZE) & (np.abs(m) > 1.96 * se)
        # celkový test: góly vs. součet xG (rozptyl součtu Bernoulliho pokusů s p = xG)
        goly, sxg = int(s.goal.sum()), float(s.xG.sum())
        z = (goly - sxg) / np.sqrt(float((s.xG * (1 - s.xG)).sum()))
        vys[typ] = {'rodil': np.where(podporano, m, np.nan), 'bez_dat': np.where(podporano, np.nan, 1.0),
                    'vyznamne_bin': np.where(vyznamne, 1.0, np.nan), 'n': len(s), 'goly': goly, 'xg': sxg,
                    'p': float(2 * stats.norm.sf(abs(z))),
                    'podporano_pct': 100 * float(podporano.mean()),
                    'vyznamne_plus_pct': 100 * float((vyznamne & (m > 0)).mean()),
                    'vyznamne_minus_pct': 100 * float((vyznamne & (m < 0)).mean())}
        r = vys[typ]
        print('    %-18s n = %3d | góly %3d vs. xG %6.1f (p = %s) | podpořeno %5.1f %% | průkazně víc %.2f %%, '
              'méně %.2f %%' % (NAZVY_TYPU[typ], r['n'], goly, sxg, cz_p(r['p']), r['podporano_pct'],
                                r['vyznamne_plus_pct'], r['vyznamne_minus_pct']))

    hodnoty = np.nanmax([np.nanmax(np.abs(v['rodil'])) for v in vys.values()])
    hranice = max(0.02, float(np.round(hodnoty, 2)))
    norm = TwoSlopeNorm(vmin=-hranice, vcenter=0.0, vmax=hranice)
    cmap = matplotlib.colormaps['coolwarm']
    urovne_d = [-hranice, -0.75 * hranice, -0.4 * hranice, 0.0, 0.4 * hranice, 0.75 * hranice, hranice]

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 12.6))
    for ax, typ in zip(axes.ravel(), typy):
        data = vys[typ]
        s = op if typ == 'Vse' else op[op.shotType == typ]
        _hriste(ax)
        ax.contourf(xx, yy, data['rodil'], levels=15, norm=norm, cmap=cmap, alpha=0.85, zorder=1.7)
        cs = ax.contour(xx, yy, data['rodil'], levels=urovne_d, colors='#444444', linewidths=0.8,
                        linestyles='solid', zorder=3.4)
        ax.clabel(cs, fmt='%.2f', fontsize=8.5, colors='#0A2A45', inline=True)
        ax.contourf(xx, yy, data['bez_dat'], levels=[0.5, 1.5], colors='#8C8C8C', alpha=0.45,
                    hatches=['///'], zorder=1.4)
        if np.isfinite(data['vyznamne_bin']).any():
            ax.contourf(xx, yy, np.nan_to_num(data['vyznamne_bin']), levels=[0.5, 1.5], colors='none',
                        hatches=['..'], zorder=3.5)
            ax.contour(xx, yy, np.nan_to_num(data['vyznamne_bin']), levels=[0.5], colors='#000000',
                       linewidths=2.4, zorder=3.6)
        # střely: góly plně, ostatní jen jako slabé tečky
        ax.scatter(s.x_m[s.goal == 0], s.y_m[s.goal == 0], s=6, c='#222222', alpha=0.18, zorder=2.8)
        ax.scatter(s.x_m[s.goal == 1], s.y_m[s.goal == 1], s=22, c='#FFFFFF', edgecolors='#000000',
                   linewidths=0.8, zorder=2.9)
        ax.set_title('%s (n = %d)\ngóly %d vs. xG %s (%s) · p = %s'
                     % (NAZVY_TYPU[typ], data['n'], data['goly'], cz(data['xg']),
                        ('+' if data['goly'] >= data['xg'] else '−') + cz(abs(data['goly'] - data['xg'])),
                        cz_p(data['p'])), fontsize=12, fontweight='bold')
        ax.text(0.02, 0.015, '■ víc gólů než xG', transform=ax.transAxes, fontsize=10, color=cmap(0.92),
                fontweight='bold', va='bottom', ha='left', zorder=5,
                bbox=dict(facecolor='white', alpha=0.85, edgecolor='none', pad=2))
        ax.text(0.98, 0.015, '■ méně gólů než xG', transform=ax.transAxes, fontsize=10, color=cmap(0.08),
                fontweight='bold', va='bottom', ha='right', zorder=5,
                bbox=dict(facecolor='white', alpha=0.85, edgecolor='none', pad=2))
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axes, shrink=0.62, pad=0.06).set_label(
        'Skutečná konverze − průměrné xG (góly na střelu)', fontsize=12, labelpad=10)
    fig.suptitle('Dává se odtud víc gólů, než čeká model? (h = %.0f m; šrafy = bez opory v datech,\n'
                 'tečkovaně s tlustou černou hranicí = průkazný rozdíl; bílé body = góly)' % H_KONVERZE,
                 fontsize=15, fontweight='bold', y=0.995)
    fig.savefig(SOUBOR_KONVERZE, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('    uloženo: %s' % SOUBOR_KONVERZE.name)
    vracene = ('rodil', 'bez_dat', 'vyznamne_bin')
    return {'h': H_KONVERZE, 'hranice': hranice,
            'typy': {t: {k: v for k, v in d.items() if k not in vracene} for t, d in vys.items()}}


def chybejici_souradnice():
    """Jsou vyřazené střely bez X/Y podobné ponechaným? (možné zkreslení výběrem)"""
    raw = pd.read_csv(DATA.parent / 'shots_outcome_Final.csv', keep_default_na=False,
                      na_values=['', 'NaN', 'nan', 'null', 'NULL'])
    raw = raw[raw.result != 'OwnGoal']
    chybi = raw.X.isna() | raw.Y.isna()
    gol = raw.result == 'Goal'
    hlava = raw.shotType == 'Head'
    vys = {'n_chybi': int(chybi.sum()), 'goly_chybi': int((gol & chybi).sum()), 'goly_celkem': int(gol.sum()),
           'konverze_chybi': 100 * float(gol[chybi].mean()), 'konverze_ponechano': 100 * float(gol[~chybi].mean()),
           'hlavy_chybi_pct': 100 * float(chybi[hlava].mean()), 'vse_chybi_pct': 100 * float(chybi.mean())}
    _, vys['p'], _, _ = stats.chi2_contingency(pd.crosstab(chybi, gol))
    print('\n[0] Vyřazené střely bez souřadnic: %d (z toho %d z %d gólů), konverze %.1f %% vs. ponechané %.1f %%, '
          'χ² p = %s; chybí %.0f %% hlaviček vs. %.0f %% všech střel'
          % (vys['n_chybi'], vys['goly_chybi'], vys['goly_celkem'], vys['konverze_chybi'],
             vys['konverze_ponechano'], cz_p(vys['p']), vys['hlavy_chybi_pct'], vys['vse_chybi_pct']))
    return vys


def kurva_cv(op, sirky=(3, 4, 5, 6, 8, 10, 12, 14, 16, 18)):
    """Leave-one-out křížová validace šířky jádra (pro doklad volby vyhlazení)."""
    x = op.x_m.to_numpy(float)
    y = op.y_m.to_numpy(float)
    v = op.xG.to_numpy(float)
    d2 = (x[:, None] - x[None, :]) ** 2 + (y[:, None] - y[None, :]) ** 2
    kurva = {}
    for h in sirky:
        W = np.exp(-d2 / (2.0 * h * h))
        np.fill_diagonal(W, 0.0)
        sw = W.sum(axis=1)
        with np.errstate(invalid='ignore', divide='ignore'):
            pred = np.where(sw > 0, (W @ v) / sw, np.nan)
        ok = np.isfinite(pred)
        kurva[h] = float(np.mean((v[ok] - pred[ok]) ** 2))
    return kurva


if __name__ == '__main__':
    t0 = time.time()
    vse = nacti(vrat_penality=True)
    op = priprav(nacti())
    print('=' * 96)
    print('VMM – Střelecká úspěšnost | skript 2 | %d střel (z toho %d bez penalt), %d gólů'
          % (len(vse), len(op), int(vse.goal.sum())))
    print('=' * 96)

    v = {'chybi': chybejici_souradnice()}
    v['diag'] = krok1_diagnostika(op)
    v['struktura'] = krok2_struktura(op)
    v['shluky'] = krok3_shluky(op)
    v['zakonceni'] = krok4_zakonceni(op)
    v['modely'] = krok5_modely(op)
    v['strelci'] = krok6_strelci(op)
    v['mapa'] = mapa_xg(op)
    v['rodil'] = mapa_rozdil(op)
    v['konverze'] = mapa_konverze(op)

    cv = kurva_cv(op)
    print('\n[10] Volba šířky jádra (leave-one-out MSE na datech bez penalt):')
    for h, mse in cv.items():
        print('    h = %2d m -> MSE = %.6f' % (h, mse))

    from doporuceni_text import napis_doporuceni
    napis_doporuceni(vse, op, v, SOUBOR_DOPORUCENI, cv=cv)

    print('\n' + '=' * 96)
    print('Hotovo za %.0f s. Výstupy:' % (time.time() - t0))
    for soubor in (SOUBOR_DOPORUCENI, SOUBOR_MAPA, SOUBOR_RODIL, SOUBOR_KONVERZE):
        print('  %s' % soubor)
