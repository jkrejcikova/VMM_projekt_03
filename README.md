# Semestrální projekt VMM – Odkud střílet a odkud raději přihrát

**Předmět:** Vícerozměrné statistické metody (VMM), VUT v Brně, 2026/27
**Data:** `data/shots_outcome_Final.csv` – 1 000 střel z understat.com: kariérní střely 12 hráčů kádru Aston Villy 2020/21 (roky 2014–2020)

## Cíl

Doporučení pro trenéry: co dělat a co nedělat při volbě střely. Vícerozměrné metody slouží jako důkaz k jednotlivým doporučením. U každého doporučení je uvedena síla důkazu (silný / střední / nedoloženo) podle toho, jestli závěr platí i v kontrolních variantách analýzy.

## Hlavní výsledky

1. **Rozhoduje vzdálenost (důkaz silný).** Pod 10 % šance na gól od 15,6 m. Z pozice „blízko“ (≈ 10,6 m) skončí gólem 19,8 % střel, z ostatních typů pozic 2,8–6,9 %. Platí ve všech variantách.
2. **Úhel pomáhá, ale až po vzdálenosti (střední).** 10° úhlu ≈ přiblížení o 3 m; bez Barkleyho přestává být průkazný.
3. **Hlavička je ze stejného místa slabší než noha (střední).** Poměr šancí 0,17, ale jen 48 hlaviček.
4. **Akce před střelou a standardky data neodlišují (nedoloženo).** Model xG understatu centry penalizuje, skutečné góly to nepotvrzují.
5. **Rozdíly mezi hráči jsou hlavně rozdíly rolí.** Uvnitř středních záložníků se ale výběr pozic liší (p = 0,003).

## Struktura

```
VMM_projekt_03/
├── data/
│   ├── shots_outcome_Final.csv       # surová data (1 000 střel)
│   ├── clean_shots.csv               # střely se souřadnicemi (735) – prostorové metody
│   ├── all_shots.csv                 # všechny střely bez vlastních gólů (998), příznak xy_chybi
│   ├── shrnuti_predzpracovani.txt    # souhrn kroku 1
│   └── otazky.txt                    # otevřené otázky týmu
├── kody/
│   ├── 01_predzpracovani.py          # krok 1: čištění, metry, vzdálenost a úhel
│   ├── 02_analyza.py                 # krok 2: celá analýza → doporučení, mapy, grafy, vysledky.json
│   ├── robustnost.py                 #   imputace polohy, konzervativní SE, varianty, kalibrace vůči xG
│   ├── grafy.py                      #   grafy pro prezentaci + souhrnná čísla (JSON)
│   ├── doporuceni_text.py            #   generátor textu doporučení (všechna čísla z výpočtu)
│   ├── vytvor_prezentaci.py          # krok 3: pptx z vysledky.json a grafů, poznámky ze scénáře
│   └── sondy/                        # dílčí samostatné sondy (t01–t12, ladění map)
├── vystupy/
│   ├── doporuceni_pro_trenery.md     # HLAVNÍ VÝSTUP: doporučení + technické přílohy E–G
│   ├── vysledky.json                 # všechna čísla, která cituje prezentace
│   ├── graf_*.png                    # 7 grafů pro prezentaci
│   └── mapy_*.png                    # 3 mapy útočné poloviny (jádrové vyhlazení)
├── prezentace/
│   ├── prezentace_strelecka_uspesnost.pptx   # 12 slidů, poznámky řečníka
│   └── scenar_prezentace.md                  # text ke každému slidu + odpovědi na otázky komise
├── prehled.md                        # podklad k obhajobě: katalog metod, výsledků, rozhodnutí
└── materialy/                        # podklady ze cvičení
```

## Metodický řetězec

| Krok | Metody | Otázka | Doporučení |
| :-- | :-- | :-- | :-- |
| 0 Chybějící data | χ² nezávislosti, validace a vícenásobná imputace (kNN hot-deck, Rubin) | smíme střely bez souřadnic vynechat? | všechna |
| 1 Diagnostika | Shapiro-Wilk, Henze-Zirkler, Mahalanobis D², Levene | normalita, shodné rozptyly? → robustní metody | – |
| 2 Struktura polohy | Spearman, parciální korelace, PCA, faktorová analýza (Varimax) | hloubka, nebo šířka? | 1, 2 |
| 3 Typy pozic | Ward, K-means, silueta, χ², logit vzdálenosti | odkud se vyplatí střílet? | 1 |
| 4 Typ zakončení | Boxův M, MANOVA (Pillai), Welch ANOVA, Games-Howell | hlava × noha | 4 |
| 5 Model gólu | logistická regrese (konzervativní SE, Holm), CV AUC; regrese logitu xG a kalibrace jen jako srovnání | co rozhoduje ze stejného místa? | 2–6 |
| 6 Střelci | Kruskal-Wallis celkem, mezi rolemi, uvnitř rolí | komu dát zpětnou vazbu? | 6 |
| R Robustnost | konzervativní SE, bez Barkleyho, imputace, citlivost map na šířku jádra | platí to i jinak? | síla důkazu |

## Spuštění

```bash
pip install pandas numpy scipy statsmodels scikit-learn matplotlib pingouin mplsoccer python-pptx pillow
python kody/01_predzpracovani.py   # → data/clean_shots.csv, data/all_shots.csv
python kody/02_analyza.py          # → vystupy/* (asi 10 s)
python kody/vytvor_prezentaci.py   # → prezentace/prezentace_strelecka_uspesnost.pptx
```

V projektu je připravené prostředí: `.venv/bin/python kody/02_analyza.py`. Žádná čísla v textu doporučení ani v prezentaci nejsou opsaná ručně. Po změně dat stačí spustit všechny tři skripty znovu. Výjimkou jsou `prehled.md` a `scenar_prezentace.md`, psané ručně: po změně dat je zkontrolujte proti `vystupy/doporuceni_pro_trenery.md`.
