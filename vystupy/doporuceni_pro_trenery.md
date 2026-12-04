# Doporučení pro trenéry: střelecká úspěšnost

*Text generuje skript `kody/02_analyza.py`; každé číslo se při spuštění přepočítá. Doporučení platí pro hru bez penalt. U každého doporučení je uvedeno, ze kterého kroku analýzy vychází a jak silný je důkaz (podrobnosti v přílohách E a F).*

**Vzorek:** kariérní střely 12 hráčů kádru Aston Villy 2020/21 z let 2014–2020 (podle klubu, za který stříleli: Aston Villa 309, Everton 181, Lyon 131, Chelsea 79). Z 998 střel (bez vlastních gólů) má souřadnice 735; prostorové metody pracují s 729 střelami bez penalt, 60 gólů, konverze 8,2 % (95% IS 6,4–10,5 %). Analýzy, které polohu nepotřebují, běží na všech 992 střelách bez penalt a hlavní závěry jsme ověřili i po vícenásobné imputaci chybějící polohy (příloha F). Hráči dali 0,98 gólu na 1,00 očekávaného gólu (xG), tedy zhruba přesně podle kvality šancí.

**Jak číst sílu důkazu.** *Silný* = platí ve všech variantách analýzy (příloha F). *Střední* = směr je stabilní, ale v některé variantě nebo po korekci na mnohonásobné testování p ≥ 0,05. *Nedoloženo* = data rozdíl neukazují; doporučení je jen hypotéza k ověření v tréninku. Všechny p-hodnoty modelů gólu používají konzervativní chyby (větší z klasické a shlukované podle hráče).


---

## A. Shrnutí na jednu stránku

1. **Rozhoduje vzdálenost (důkaz silný).** Z pozice „blízko“ (průměrně 10,6 m) se promění 19,8 % střel, z ostatních typů pozic 2,8–6,9 %; 77,8 % střel padá z pozic s podprůměrnou konverzí. Pravděpodobnost gólu klesá pod 10 % ve 15,6 m. Platí i bez Barkleyho a po imputaci chybějících střel.
2. **Úhel pomáhá, ale až po vzdálenosti (důkaz střední).** Ze stejné vzdálenosti dává 10° úhlu navíc asi tolik jako přiblížení o 3,3 m; bez Barkleyho už efekt průkazný není.
3. **Hlavička je ze stejného místa slabší než noha (důkaz střední).** Poměr šancí 0,17; směr drží ve všech variantách, ale hlaviček je jen 48.
4. **Druh poslední přihrávky ani standardní situace data neodlišují (nedoloženo).** Žádný efekt akce nebo situace nepřežije korekci na mnohonásobné testování. Model understatu centry a míče vzduchem penalizuje, skutečné góly to ale nepotvrzují ani nevyvracejí.
5. **Rozdíly mezi hráči jsou hlavně rozdíly rolí.** Uvnitř středních záložníků se ale výběr pozic průkazně liší (p = 0,003) — tam má smysl individuální zpětná vazba.

---

## B. Doporučení

### 1. Vybírejte pozici: střílet do 16 m, z dálky jen výjimečně
*Vychází z: krok 3 (shlukování pozic), jednorozměrný logit vzdálenosti, příloha F. Síla důkazu: **silná**.*

**Co říkají data.** Wardovo shlukování podle vzdálenosti, úhlu a boční odchylky (bez xG) dává tyto typy pozic: **blízko** (10,6 m, 22 % střel, konverze 19,8 %); **vápno – bok** (16,8 m, 28 % střel, konverze 6,9 %); **dálka – osa** (25,2 m, 20 % střel, konverze 5,4 %); **dálka – bok** (25,7 m, 30 % střel, konverze 2,8 %). Konverze se mezi nimi průkazně liší (χ² = 39,1, p < 0,001). Pravděpodobnost gólu klesá pod 10 % ve 15,6 m a pod 5 % ve 21,3 m (každý metr navíc: poměr šancí 0,877, p < 0,001). Po doplnění 263 střel bez souřadnic vícenásobnou imputací vychází konverze typů pozic blízko 20,5 %, vápno – bok 7,7 %, dálka – osa 5,6 %, dálka – bok 3,3 % — pořadí i velikost se nemění. Vzdálenost je průkazná i bez Barkleyho (0,87× [0,79–0,96], p = 0,004).
**Velikost páky — horní mez, ne předpověď.** Kdyby se 20 % střel z podprůměrných pozic přesunulo do nadprůměrných a proměňovaly by se stejně jako dnešní střely odtamtud, bylo by to 10,5 gólu na 100 střel místo 8,2 (+28 %). Skutečný zisk bude menší: z dálky se často střílí právě proto, že bližší možnost nebyla, a střela odebraná z dálky se nemusí změnit v blízkou — může skončit ztrátou míče.
**Co s tím na hřišti.** (a) Do zápasového plánu jasné kritérium: střelba do 16 m; dál jen při volném prostoru, přečíslení nebo dorážce. (b) Hra 6 na 5 na polovině hřiště, gól do 16 m za 3 body, z dálky za 1 bod. (c) Po zápase každému ukázat rozložení jeho střel podle typů pozic (tabulka D).
**Na co nezapomenout.** Data obsahují jen střely, ne akce, které střelou neskončily. Hranici berte jako pravidlo k ověření v tréninku, ne jako zákaz.
**Priorita: nejvyšší** — nejsilnější důkaz a největší objem střel z nevýhodných pozic.

### 2. Přihrávka na osu se vyplatí, nejvíc když střelce zároveň přiblíží
*Vychází z: krok 2 (Spearman, parciální korelace, PCA a faktorová analýza), krok 5 (model gólu). Síla důkazu: **střední**.*

**Co říkají data.** Vzdálenost, úhel a boční odchylka se všechny počítají ze dvou souřadnic střely, proto jsou silně provázané (Spearman vzdálenost–úhel r = -0,78) a PCA najde jen dvě podstatné komponenty (70 % a 24 % rozptylu). To není objev, ale kontrola: poloha má dva stupně volnosti. Faktorová analýza (Varimax) je pojmenuje **hloubka** a **šířka** a dovolí je porovnat: na 1 SD hloubky (blíž k brance) roste šance na gól 2,07× [1,55–2,76], na 1 SD šířky 0,87× [0,64–1,19], p = 0,382. Při stejné vzdálenosti úhel šanci zvyšuje (1,44× [1,05–1,99], p = 0,025 na 10°), bez Barkleyho už ale průkazný není (1,26× [0,89–1,78], p = 0,202).
**Co z toho plyne.** Boční poloha sama o gólu nerozhoduje; rozhoduje, jak velkou část branky střelec vidí, a ta závisí hlavně na vzdálenosti. Ze stejné vzdálenosti odpovídá 10° úhlu navíc přiblížení zhruba o 3,3 m. Přihrávka z boku na osu pomáhá, ale nejvíc tehdy, když střelce zároveň **přiblíží**.
**Co s tím na hřišti.** (a) Z ostrého úhlu u brankové čáry nestřílet, ale stáhnout míč zpět před branku, do pozice „blízko“. (b) Cvik na rozhodnutí střela × přihrávka při nájezdu z křídla, s bodem jen za gól z pozice do 16 m.
**Priorita: střední** — efekt existuje, ale je podřízený hloubce.

### 3. Poslední přihrávka: centr je v pořádku jako cesta k brance; jiný typ přihrávky data nepreferují
*Vychází z: krok 5 (logistická regrese gólu při stejné poloze), kalibrace góly vs. xG na všech střelách. Síla důkazu: **nedoloženo**.*

**Co říkají data.** Střela po centru jde z 11,5 m (po přihrávce z 21,9 m), a proto se proměňuje častěji (14,9 % proti 7,0 %). Ze **stejného místa** se ale skutečné góly po centru od přihrávky průkazně neliší (0,50× [0,17–1,47], p = 0,209; p po Holmovi = 1,000), stejně tak po kličce (0,46× [0,13–1,63], p = 0,229) a po dorážce (0,42× [0,09–2,03], p = 0,280). Model understatu přitom střelu po centru ze stejného místa hodnotí níž (xG 0,59× [0,49–0,72], p < 0,001) a po kličce výš (1,17× [1,01–1,36], p = 0,035). Na všech 992 střelách padlo po centru 16 gólů při xG 15,7 — přesně podle modelu; po kličce méně, než model čekal (góly/xG poměr šancí 0,41× [0,15–1,14], p = 0,086, p po Holmovi = 0,918).
**Co z toho plyne.** Vlastní data neříkají, že by „cut-back“ po zemi byl lepší než vysoký centr — to je vlastnost modelu understatu, ne zjištění. Centr má hodnotu tím, že dostane střelce blízko branky (doporučení 1). U kličky naznačují góly opak toho, co model: po kličce se dávalo spíš méně gólů, než model čekal, ale ani to není průkazné.
**Co s tím na hřišti.** (a) Centry a zpětné přihrávky hodnotit podle toho, **kam** dostanou střelce (do 16 m), ne podle typu přihrávky. (b) Pokud chcete „cut-back“ zavést, sledujte ho jako pokus: zapisujte typ přihrávky a výsledek a po sezóně porovnejte. (c) Kličku ani dorážky data neřeší — žádné omezení ani podpora z nich neplyne.
**Priorita: nízká** — jen hypotéza k ověření.

### 4. Zakončení hlavou řešte jako speciál, ne jako hlavní plán
*Vychází z: krok 4 (Boxův M, MANOVA, Games-Howell), krok 5 (model gólu), příloha F. Síla důkazu: **střední**.*

**Co říkají data.** Typy zakončení se liší tím, odkud se střílí: MANOVA vzdálenosti a úhlu podle typu zakončení, Pillaiova stopa = 0,193 (p < 0,001); Boxův M kovariance shodné nemají (p < 0,001), proto rozhoduje robustní Pillaiova stopa. Hlavičky jdou průměrně z 11,0 m pod úhlem 37°, nohy z 19,9–21,1 m (Games-Howell hlava vs. pravá noha p < 0,001, pravá vs. levá p = 0,088). Hrubá konverze hlaviček (4,2 %) je i tak nižší než u nohou (7,4–8,6 %), rozdíl ale při 48 hlavičkách není průkazný (χ² p = 0,551). **Ze stejného místa** má hlavička poměr šancí na gól 0,17× [0,03–0,92], p = 0,040; směr drží po imputaci chybějících střel (0,21× [0,06–0,82], p = 0,025) i bez Barkleyho (0,19× [0,03–1,09], p = 0,062).
**Co s tím na hřišti.** (a) Když lze míč zpracovat a zakončit nohou, je to lepší volba. (b) Hlavičkový speciál 15 minut na trénink: centr z křídla, úder čelem na zadní tyč i na osu. (c) Konverzi hlav hodnotit až po zhruba 100 hlavičkách — dnes jich je 48.
**Priorita: střední.**

### 5. Standardky: varianty držet, vysokou konverzi z rohů nepřeceňovat
*Vychází z: krok 5 (model gólu), kalibrace góly vs. xG. Síla důkazu: **nedoloženo**.*

**Co říkají data.** Z rohů padlo 10 gólů z 67 střel (konverze 14,9 %, xG 4,5). Na první pohled jde o nadprůměr (model gólu 2,46× [0,78–7,76], p = 0,124; góly vs. xG na všech střelách 3,12× [1,03–9,47], p = 0,044), ale efekt byl jeden ze 12 testovaných a korekci na mnohonásobné testování nepřežije (p po Holmovi = 0,532). Při tak malém počtu je to nejspíš série, která se nemusí opakovat. Přímé kopy: konverze 6,2 % z 48 pokusů, od modelu se neliší.
**Co s tím na hřišti.** (a) Rohové varianty udržovat a cílit je do zóny „blízko“. (b) Nestavět plán na tom, že rohy budou dál dávat 15 % gólů. (c) Penalty: ve vzorku jen 6 (3 proměněných), k nim nic nedoporučujeme.
**Priorita: nízká.**

### 6. Zpětnou vazbu k výběru střely dávejte uvnitř role
*Vychází z: krok 6 (Kruskal-Wallis, jen otevřená hra), krok 5 (křížově validované AUC). Síla důkazu: **střední**.*

**Co říkají data.** Ve hře (bez standardek, 575 střel) se střelci průkazně liší kvalitou vybíraných pozic (Kruskal-Wallis H = 51,6, p < 0,001), jenže velkou část rozdílu vysvětluje role (mezi rolemi p < 0,001): útočník Watkins střílí zblízka, záložníci z dálky. Uvnitř rolí: křídla se neliší (p = 0,376), střední záložníci ano (p = 0,003). Nejvíc z dálky střílejí Conor Hourihane (83 % zpoza vápna, xG 0,036 na střelu), Douglas Luiz (81 % zpoza vápna, xG 0,065 na střelu).
**Co sledovat.** Na hodnocení výběru střely stačí vzdálenost: sama předpovídá gól s křížově validovaným AUC 0,730 (model xG understatu 0,739). S 60 góly nedokážeme ukázat, že by další proměnné předpověď zlepšily (nejvýš 0,731) — to neznamená, že nehrají roli, jen že je tato data neodliší.
**Co s tím na hřišti.** (a) Po zápase každému hráči jeden řádek: počet střel, podíl zpoza vápna, xG, góly — a srovnání s hráči **stejné role**. (b) Se středními záložníky, kteří střílejí převážně z dálky, domluva na hranici 16 m ve hře (přímé kopy jsou jiná věc). (c) Měsíčně sledovat podíl střel z pozice „blízko“ — hlavní ukazatel, že doporučení 1 funguje.
**Priorita: vysoká** — řeší se komunikací, bez tréninkových nákladů.

---

## C. Mapy

![Izolinie průměrného xG podle typu zakončení](mapy_xg_zakonceni.png)

**Mapa 1 – hodnota pozice (k doporučení 1).** Průměrné xG střely z daného místa, jádrově vyhlazeno (h = 8 m). Šrafy = místo bez opory v datech, ne „nízká hodnota“. Plocha s xG ≥ 0,10: pravá noha 449 m²; levá noha 478 m²; hlava 269 m². Při jemnějším vyhlazení h = 3 m (které preferuje validace) je plocha menší (pravá 337 m²; levá 332 m²; hlava 129 m²), pořadí zakončení se ale nemění: hlava má nejmenší „cennou zónu“.

![Párový rozdíl xG mezi typy zakončení](mapy_xg_rozdil.png)

**Mapa 2 – které zakončení má ze stejného místa vyšší xG (k doporučení 4).** Pozor: mapa ukazuje, jak zakončení hodnotí model understatu, ne skutečné góly. Červená = vyšší xG u prvního zakončení v titulku, modrá = u druhého; tečkovaně = průkazný rozdíl. Mapa testuje tisíce bodů zároveň, takže kolem 5 % plochy se označí i náhodou — mezi pravou a levou nohou (4,2 %) proto rozdíl nevyvozujeme.

![Skutečná konverze vs. xG](mapy_konverze_vs_xg.png)

**Mapa 3 – dává se odtud víc gólů, než čeká model?** Celkem 60 gólů proti 61,4 xG; žádný typ zakončení se v součtu od modelu průkazně neliší (pravá p = 0,480, levá p = 0,496, hlava p = 0,212). Průkazné odchylky jsou jen na malých plochách a stojí na několika gólech.


---

## D. Praktická tabulka: střílet, nebo přihrát?

Typy pozic z Wardova shlukování; rozhodnutí podle 95% intervalu konverze vůči průměru 8,2 %: celý interval nad průměrem = střílet, celý pod = přihrávat, jinak rozhoduje situace. Poslední sloupec = konverze po doplnění střel bez souřadnic (vícenásobná imputace).

| Pozice | Vzdálenost | Úhel | Od osy | Podíl střel | Konverze [95% IS] | Po imputaci | Rozhodnutí |
| :-- | --: | --: | --: | --: | --: | --: | :-- |
| blízko | 10,6 m | 38° | 3,4 m | 22 % | 19,8 % [14,4–26,6] | 20,5 % | střílet |
| vápno – bok | 16,8 m | 18° | 10,9 m | 28 % | 6,9 % [4,2–11,3] | 7,7 % | střílet, když je volno; jinak hledat přihrávku |
| dálka – osa | 25,2 m | 17° | 3,0 m | 20 % | 5,4 % [2,8–10,4] | 5,6 % | střílet, když je volno; jinak hledat přihrávku |
| dálka – bok | 25,7 m | 14° | 11,8 m | 30 % | 2,8 % [1,3–5,9] | 3,3 % | přihrávat, střílet jen výjimkou |

---

## E. Technická příloha (pro obhajobu)

**Metodický řetězec.** Prostorové kroky pracují s hrou bez penalt (729 střel se souřadnicemi). Polohu střely popisují tři proměnné: vzdálenost od středu branky, úhel, pod kterým střelec vidí branku, a boční odchylka od osy. xG do kroků 2–3 nevstupuje, protože je z polohy spočítané.

| Krok | Metody | Otázka | Výsledek | Doporučení |
| :-- | :-- | :-- | :-- | :-- |
| 0 Chybějící data | χ² nezávislosti, validace imputace, vícenásobná imputace | Můžeme střely bez souřadnic vynechat? | chybění nezávisí na výsledku (p = 0,921); závěry po imputaci stejné | všechna |
| 1 Diagnostika | Shapiro-Wilk, Henze-Zirkler, Mahalanobis D², Levene | Smíme předpokládat normalitu a shodné rozptyly? | ne (HZ p < 0,001, Levene p < 0,001) → robustní metody | volba metod |
| 2 Struktura polohy | Spearman, parciální korelace, PCA, FA (Varimax), logit na skórech | Z jakých os se poloha skládá a která rozhoduje? | hloubka 2,07× na 1 SD, šířka p = 0,382 | 1, 2 |
| 3 Shlukování | Ward, K-means (ARI), silueta, χ², logit vzdálenosti | Jaké typy pozic existují a jak se z nich proměňuje? | 4 typy, χ² p < 0,001 | 1, tabulka D |
| 4 Typ zakončení | Boxův M, MANOVA, Welch ANOVA, Games-Howell, χ² | Liší se zakončení polohou a konverzí? | polohou ano (Pillai p < 0,001), hrubou konverzí ne (p = 0,551) | 4 |
| 5 Modely | logit gólu (konzervativní SE, Holm), regrese logitu xG (HC3), CV AUC | Co rozhoduje při stejné poloze? | vzdálenost, úhel, hlava; akce a situace nedoloženy | 2, 3, 4, 5, 6 |
| 6 Střelci | Kruskal-Wallis (celkem, mezi rolemi, uvnitř rolí) | Liší se hráči výběrem pozic i uvnitř role? | záložníci ano (p = 0,003), křídla ne (p = 0,376) | 6 |
| 7–9 Mapy | Nadaraya-Watsonovo jádrové vyhlazení, bodový z-test | Kde na hřišti se efekty projevují? | viz sekce C | 1, 4 |

**Proč robustní metody (krok 1).** Shapiro-Wilk zamítá normalitu všech proměnných polohy, Henze-Zirkler i vícerozměrnou normalitu (HZ = 25,9, p < 0,001); 4,0 % střel je podle Mahalanobisovy vzdálenosti odlehlých. Levene zamítá shodu rozptylů vzdálenosti mezi typy zakončení (p < 0,001). Proto: Spearmanovy korelace místo Pearsonových, Pillaiova stopa v MANOVA, Welchova ANOVA a Games-Howell místo Tukey HSD a logistická regrese místo diskriminační analýzy.

**PCA a faktorová analýza (krok 2).** KMO = 0,539 (slabé — proměnné jsou funkcemi dvou souřadnic, takže faktorová analýza tu slouží k pojmenování dvou os, ne k objevu skryté struktury), Bartlett χ² = 906,5 (p < 0,001). Vlastní čísla 2,10, 0,71, 0,19; dvě komponenty vysvětlují 93,6 % rozptylu. Zátěže po rotaci Varimax:

| proměnná | hloubka | šířka |
| :-- | :-- | :-- |
| vzdálenost | -0,877 | 0,130 |
| úhel | 0,795 | -0,478 |
| odchylka od osy | -0,249 | 0,725 |

**Shlukování (krok 3).** Silueta pro k = 2–6: 2: 0,455, 3: 0,372, 4: 0,356, 5: 0,362, 6: 0,336. Zvoleno k = 4 kvůli čitelnosti typů pozic; shoda Wardova řezu s K-means ARI = 0,396. Nízká silueta i ARI znamenají, že poloha střel je spojitá a shluky jsou praktická typologie, ne přirozeně oddělené skupiny.

| pozice | střel | gólů | vzdálenost (m) | úhel (°) | od osy (m) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) | góly / xG |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| blízko | 162 | 32 | 10,60 | 38,38 | 3,35 | 0,20 | 19,75 | 14,35 | 26,55 | 0,97 |
| vápno – bok | 202 | 14 | 16,79 | 18,04 | 10,93 | 0,08 | 6,93 | 4,17 | 11,30 | 0,88 |
| dálka – osa | 147 | 8 | 25,21 | 16,76 | 3,00 | 0,04 | 5,44 | 2,78 | 10,37 | 1,38 |
| dálka – bok | 218 | 6 | 25,74 | 14,35 | 11,85 | 0,03 | 2,75 | 1,27 | 5,87 | 0,92 |

**Typy zakončení (krok 4).** Boxův M χ² = 90,5 (p < 0,001); MANOVA Pillai = 0,193 (p < 0,001), Wilks λ = 0,808 (p < 0,001); Welchova ANOVA vzdálenosti F = 181,0 (p < 0,001), úhlu F = 51,4 (p < 0,001).

| zakončení | střel | gólů | vzdálenost (m) | úhel (°) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| pravá noha | 280 | 24 | 21,07 | 18,92 | 0,08 | 8,57 | 5,83 | 12,44 |
| levá noha | 272 | 20 | 19,92 | 20,10 | 0,08 | 7,35 | 4,81 | 11,08 |
| hlava | 48 | 2 | 10,96 | 36,73 | 0,09 | 4,17 | 1,15 | 13,98 |

**Model gólu (krok 5).** Logistická regrese gólu: LLR χ² = 67,7 (p < 0,001), pseudo R² = 0,163, 60 gólů na 14 parametrů — intervaly jsou proto široké. Chyby: u každého koeficientu větší z klasické a shlukované podle hráče (střely jednoho hráče nejsou nezávislé; s 12 hráči jsou ale shlukované chyby samy nespolehlivé a někde vyšly užší než klasické). Holmova korekce se počítá pro 12 průzkumných kategoriálních efektů; vzdálenost a úhel jsou předem dané hlavní hypotézy. Referenční kategorie: pravá noha, přihrávka, otevřená hra.

| efekt | poměr šancí | IS dolní | IS horní | p | p (klasické) | p (shlukové) | p Holm |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| vzdálenost (+1 m) | 0,896 | 0,829 | 0,970 | 0,006 | 0,006 | 0,003 | — |
| úhel (+10°) | 1,442 | 1,046 | 1,989 | 0,025 | 0,025 | 0,010 | — |
| hlava (vs. pravá noha) | 0,173 | 0,032 | 0,923 | 0,040 | 0,040 | 0,038 | 0,480 |
| levá noha (vs. pravá) | 0,754 | 0,382 | 1,488 | 0,415 | 0,415 | 0,264 | 1,000 |
| zakončení neznámé (vs. pravá noha) | 0,873 | 0,390 | 1,957 | 0,742 | 0,742 | 0,626 | 1,000 |
| souboj ve vzduchu (vs. přihrávka) | 0,191 | 0,036 | 1,004 | 0,051 | 0,051 | < 0,001 | 0,556 |
| přihrávka lobem (vs. přihrávka) | 0,808 | 0,095 | 6,854 | 0,845 | 0,789 | 0,845 | 1,000 |
| centr (vs. přihrávka) | 0,502 | 0,171 | 1,472 | 0,209 | 0,209 | 0,203 | 1,000 |
| jiná akce (vs. přihrávka) | 0,821 | 0,329 | 2,048 | 0,673 | 0,633 | 0,673 | 1,000 |
| dorážka (vs. přihrávka) | 0,420 | 0,087 | 2,027 | 0,280 | 0,280 | 0,047 | 1,000 |
| klička (vs. přihrávka) | 0,458 | 0,128 | 1,634 | 0,229 | 0,229 | < 0,001 | 1,000 |
| přímý kop (vs. otevřená hra) | 3,010 | 0,663 | 13,676 | 0,154 | 0,154 | 0,026 | 1,000 |
| po rohu (vs. otevřená hra) | 2,461 | 0,781 | 7,756 | 0,124 | 0,049 | 0,124 | 1,000 |
| standardka (vs. otevřená hra) | 1,198 | 0,357 | 4,020 | 0,769 | 0,769 | 0,665 | 1,000 |

**Jak to vidí model understatu (srovnání, ne důkaz).** Regrese logitu xG na stejné proměnné (robustní chyby HC3) má R² = 0,787 — popisuje tedy hlavně, jak je model xG postavený. Kde se jeho koeficient liší od modelu gólu, rozhodují pro doporučení góly.

| efekt | poměr (xG) | IS dolní | IS horní | p |
| :-- | :-- | :-- | :-- | :-- |
| vzdálenost (+1 m) | 0,898 | 0,889 | 0,908 | < 0,001 |
| úhel (+10°) | 1,449 | 1,332 | 1,576 | < 0,001 |
| hlava (vs. pravá noha) | 0,492 | 0,377 | 0,642 | < 0,001 |
| levá noha (vs. pravá) | 1,025 | 0,942 | 1,115 | 0,567 |
| zakončení neznámé (vs. pravá noha) | 0,988 | 0,891 | 1,095 | 0,815 |
| souboj ve vzduchu (vs. přihrávka) | 0,297 | 0,222 | 0,398 | < 0,001 |
| přihrávka lobem (vs. přihrávka) | 0,693 | 0,572 | 0,840 | < 0,001 |
| centr (vs. přihrávka) | 0,590 | 0,487 | 0,717 | < 0,001 |
| jiná akce (vs. přihrávka) | 0,976 | 0,879 | 1,085 | 0,656 |
| dorážka (vs. přihrávka) | 0,899 | 0,648 | 1,248 | 0,524 |
| klička (vs. přihrávka) | 1,173 | 1,011 | 1,360 | 0,035 |
| přímý kop (vs. otevřená hra) | 2,901 | 2,630 | 3,201 | < 0,001 |
| po rohu (vs. otevřená hra) | 0,728 | 0,613 | 0,864 | < 0,001 |
| standardka (vs. otevřená hra) | 0,781 | 0,615 | 0,992 | 0,043 |

**Góly vs. xG podle kategorií na všech 992 střelách (87 gólů, xG 86,7).** Logistická regrese gólu s offsetem logit(xG): poměr 1 = kategorie se proměňuje přesně podle modelu understatu. Nepotřebuje polohu, takže využije i střely bez souřadnic.

| efekt | góly/xG poměr | IS dolní | IS horní | p | p Holm |
| :-- | :-- | :-- | :-- | :-- | :-- |
| hlava (vs. pravá noha) | 0,339 | 0,085 | 1,348 | 0,125 | 1,000 |
| levá noha (vs. pravá) | 0,866 | 0,490 | 1,529 | 0,620 | 1,000 |
| zakončení neznámé (vs. pravá noha) | 0,789 | 0,395 | 1,576 | 0,503 | 1,000 |
| souboj ve vzduchu (vs. přihrávka) | 0,811 | 0,215 | 3,055 | 0,757 | 1,000 |
| přihrávka lobem (vs. přihrávka) | 1,289 | 0,400 | 4,152 | 0,671 | 1,000 |
| centr (vs. přihrávka) | 0,843 | 0,383 | 1,855 | 0,671 | 1,000 |
| jiná akce (vs. přihrávka) | 0,717 | 0,345 | 1,491 | 0,373 | 1,000 |
| dorážka (vs. přihrávka) | 0,362 | 0,114 | 1,144 | 0,083 | 0,918 |
| klička (vs. přihrávka) | 0,407 | 0,146 | 1,135 | 0,086 | 0,918 |
| přímý kop (vs. otevřená hra) | 0,991 | 0,269 | 3,652 | 0,990 | 1,000 |
| po rohu (vs. otevřená hra) | 3,123 | 1,029 | 9,475 | 0,044 | 0,532 |
| standardka (vs. otevřená hra) | 1,934 | 0,707 | 5,285 | 0,199 | 1,000 |

*Křížově validované AUC (5 složek × 20 opakování), proměnné se přidávají postupně:* xG (understat) 0,739; vzdálenost 0,730; + úhel 0,724; + typ zakončení 0,731; + akce před střelou 0,700; + situace 0,709. Rozdíly jsou menší než kolísání mezi složkami — s 60 góly nelze přínos dalších proměnných prokázat.

*Akce před střelou (popisně):*

| akce | střel | gólů | vzdálenost (m) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| přihrávka | 313 | 22 | 21,86 | 0,06 | 7,03 | 4,69 | 10,41 |
| jiná | 181 | 16 | 22,07 | 0,08 | 8,84 | 5,51 | 13,88 |
| klička | 68 | 3 | 19,07 | 0,10 | 4,41 | 1,51 | 12,19 |
| centr | 67 | 10 | 11,50 | 0,15 | 14,93 | 8,31 | 25,34 |
| souboj ve vzduchu | 47 | 3 | 13,81 | 0,06 | 6,38 | 2,19 | 17,16 |
| přihrávka lobem | 29 | 2 | 17,17 | 0,05 | 6,90 | 1,91 | 21,96 |
| dorážka | 24 | 4 | 15,57 | 0,22 | 16,67 | 6,68 | 35,85 |

*Situace (popisně):*

| situace | střel | gólů | vzdálenost (m) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| otevřená hra | 575 | 42 | 19,70 | 0,09 | 7,30 | 5,45 | 9,73 |
| po rohu | 67 | 10 | 17,66 | 0,07 | 14,93 | 8,31 | 25,34 |
| přímý kop | 48 | 3 | 27,82 | 0,06 | 6,25 | 2,15 | 16,84 |
| standardka | 39 | 5 | 14,75 | 0,11 | 12,82 | 5,60 | 26,71 |

**Střelci (krok 6)** — jen otevřená hra, hráči s alespoň 8 střelami:

| střelec | role | střel | gólů | vzdálenost (m) | zpoza vápna (%) | průměrné xG | konverze (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Conor Hourihane | střední záložník | 12 | 0 | 23,32 | 83,33 | 0,04 | 0,00 |
| Matt Targett | obránce | 13 | 1 | 18,75 | 69,23 | 0,05 | 7,69 |
| John McGinn | střední záložník | 40 | 2 | 21,63 | 72,50 | 0,06 | 5,00 |
| Douglas Luiz | střední záložník | 42 | 2 | 22,70 | 80,95 | 0,07 | 4,76 |
| Ross Barkley | střední záložník | 210 | 13 | 20,72 | 70,95 | 0,08 | 6,19 |
| Jack Grealish | křídlo | 66 | 7 | 18,84 | 66,67 | 0,10 | 10,61 |
| Bertrand Traoré | křídlo | 130 | 12 | 18,29 | 63,08 | 0,10 | 9,23 |
| Trézéguet | křídlo | 46 | 2 | 16,12 | 41,30 | 0,12 | 4,35 |
| Ollie Watkins | útočník | 13 | 3 | 14,06 | 23,08 | 0,21 | 23,08 |

**Mapy (kroky 7–9).** Nadaraya-Watsonovo vyhlazení s Gaussovým jádrem (mapa 1 h = 8 m, mapa 2 h = 6 m, mapa 3 h = 8 m), maskováno jádrovou masou (součet vah v okolí bodu). Průkaznost bodovým z-testem (|rozdíl| > 1,96·SE); u mapy 3 je SE odvozena z modelu (rozptyl xG·(1 − xG)) a test se provádí jen tam, kde model v okolí čeká alespoň 1 gól.

**Volba šířky jádra (leave-one-out MSE):** h 3 m: 0,00800, h 4 m: 0,00837, h 5 m: 0,00888, h 6 m: 0,00946, h 8 m: 0,01064, h 10 m: 0,01166, h 12 m: 0,01243, h 14 m: 0,01298, h 16 m: 0,01338, h 18 m: 0,01367. Validace preferuje jemnější plochu; mapy používají hrubší vyhlazení kvůli čitelnosti. Citlivost (plocha s xG ≥ 0,10, h = 3 m vs. 8 m): všechna 349 vs. 470 m²; pravá 337 vs. 449 m²; levá 332 vs. 478 m²; hlava 129 vs. 269 m².

---

## F. Robustnost: platí závěry i jinak?

**Chybějící souřadnice.** 263 z 998 střel nemá X nebo Y (chybí X: 98, Y: 177, obě: 12); je mezi nimi 27 z 90 gólů. Chybění nezávisí na výsledku střely (p = 0,921), situaci (p = 0,522) ani roku (p = 0,695), mírně ale na hráči (p = 0,025; od 17 % u Ezri Konsa Ngoyo po 40 % u Marvelous Nakamba) — nejde tedy o čistě náhodné chybění. Vyřazení by proto mohlo zkreslit srovnání hráčů a zbytečně zahazuje 30 % gólů. Řešení: (1) analýzy bez polohy (góly vs. xG podle kategorií) běží na všech střelách; (2) polohu jsme doplnili **vícenásobnou imputací** (M = 20, kNN hot-deck): u 251 z 263 střel známe jednu souřadnici a u všech xG, které na poloze silně závisí. Dárce je jedna z 5 nejpodobnějších úplných střel (podle známé souřadnice, logitu xG, hlavičky a přímého kopu). Validace na úplných datech s uměle skrytou souřadnicí: chybí-li X, je chyba vzdálenosti průměrně 3,3 m (r = 0,78), chybí-li Y, 1,6 m (r = 0,94). Odhady z 20 doplněných sad jsme sloučili Rubinovými pravidly.

**Klíčové efekty ve čtyřech variantách** (logistická regrese gólu se všemi proměnnými):

| varianta | vzdálenost (+1 m) | úhel (+10°) | hlava (vs. pravá noha) | střel / gólů |
| :-- | :-- | :-- | :-- | :-- |
| úplná data, klasické SE | 0,90× [0,83–0,97], p = 0,006 | 1,44× [1,05–1,99], p = 0,025 | 0,17× [0,03–0,92], p = 0,040 | 729 / 60 |
| úplná data, konzervativní SE | 0,90× [0,83–0,97], p = 0,006 | 1,44× [1,05–1,99], p = 0,025 | 0,17× [0,03–0,92], p = 0,040 | 729 / 60 |
| bez Rosse Barkleyho | 0,87× [0,79–0,96], p = 0,004 | 1,26× [0,89–1,78], p = 0,202 | 0,19× [0,03–1,09], p = 0,062 | 470 / 45 |
| všechny střely, vícenásobná imputace polohy | 0,91× [0,85–0,98], p = 0,011 | 1,43× [1,06–1,93], p = 0,021 | 0,21× [0,06–0,82], p = 0,025 | 992 / 87 |

**Závěr.** Vzdálenost je průkazná ve všech variantách (doporučení 1 — silné). Úhel a hlavička mají stabilní směr, ale bez Barkleyho přestávají být průkazné (doporučení 2 a 4 — střední). Akce před střelou a standardní situace nejsou po korekci na mnohonásobné testování průkazné v žádné variantě (doporučení 3 a 5 — nedoloženo).

## G. Meze, které je třeba znát

1. **Jde o asociaci, ne o příčinu.** Data neobsahují postavení obránců, skóre, kvalitu přihrávky ani únavu; „ze stejného místa“ znamená stejnou polohu, ne stejnou herní situaci. Data obsahují jen střely — nevíme, co by se stalo, kdyby hráč nevystřelil.
2. **Gólů je málo (60 ve hře se souřadnicemi, 87 celkem).** Modely gólu mají široké intervaly; slabší efekty proto označujeme jako nedoložené, ne jako neexistující.
3. **xG je cizí model** (understat). Používáme ho jen jako srovnání; kde se liší od skutečných gólů, rozhodují góly.
4. **Vzorek je 12 hráčů, ne jeden tým v jedné sezóně:** kariérní střely z let 2014–2020 napříč kluby; Ross Barkley tvoří 36 % střel. Závěry, které bez něj neplatí, jsou označené jako střední.
5. **U 129 střel (17,7 %) chybí typ zakončení** (`Unknown`); v modelech jsou jako samostatná kategorie, ve srovnání noha × hlava nefigurují.
6. **Shluky jsou typologie, ne přírodní skupiny** (silueta 0,36) — hranice mezi pozicemi jsou plynulé.
