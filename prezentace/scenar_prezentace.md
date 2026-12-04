# Scénář prezentace: Odkud střílet a odkud raději přihrát

*Text ke každému slidu slovo od slova. Celkem přibližně 13 minut při klidném tempu (asi 120 slov za minutu). Řádky kurzívou jsou pokyny pro řečníka, nečtou se nahlas. Rozdělte si slidy podle počtu členů týmu, například 1–4, 5–8 a 9–12. Text je zároveň vložený do poznámek řečníka v pptx. Čísla odpovídají výstupu `kody/02_analyza.py`. Pokud se data změní, zkontrolujte je proti `vystupy/doporuceni_pro_trenery.md`.*

---

## Slide 1 – Titulní slide

*Asi 30 sekund.*

Dobrý den, naše práce se jmenuje „Odkud střílet a odkud raději přihrát“. Zvolili jsme si praktický cíl: z dat o střelách odvodit doporučení pro trenéra, tedy co má tým na hřišti dělat a co ne. Vícerozměrné metody z předmětu jsme použili jako nástroj, kterým tato doporučení dokládáme. U každého doporučení navíc řekneme, jak silný důkaz za ním stojí.

---

## Slide 2 – Co máme v datech

*Asi 1 minuta 15 sekund.*

Data pocházejí ze serveru understat.com. Jsou to kariérní střely dvanácti hráčů, kteří v sezóně 2020/21 tvořili kádr Aston Villy. Proto jsou v datech i jejich střely za Everton, Lyon nebo Chelsea, z let 2014 až 2020.

Po vyřazení dvou vlastních gólů máme 998 střel a 90 gólů. Ke každé střele známe polohu, typ zakončení, akci před střelou, herní situaci, hráče a hodnotu xG, tedy pravděpodobnost gólu podle modelu understatu. Z polohy jsme spočítali vzdálenost od středu branky, úhel, pod kterým střelec branku vidí, a boční odchylku od osy hřiště. Šest penalt jsme vyřadili, protože jde o úplně jiný typ zakončení.

Hlavní problém dat je vpravo. 263 střelám chybí jedna nebo obě souřadnice a je mezi nimi 27 gólů, tedy skoro třetina všech gólů. Ověřili jsme, že chybění nezávisí na výsledku střely, mírně ale závisí na hráči. Proto jsme tyto střely nezahodili. Prostorové metody počítáme na 729 střelách se souřadnicemi a hlavní závěry jsme ověřili na všech 992 střelách. Chybějící polohu jsme doplnili vícenásobnou imputací, protože u většiny střel jednu souřadnici známe a xG s polohou silně souvisí.

---

## Slide 3 – Jak jsme postupovali

*Asi 1 minuta.*

Postup jsme stavěli tak, aby každá metoda odpovídala na jednu otázku trenéra.

Nejdřív diagnostika. Shapiro-Wilkův a Henze-Zirklerův test zamítly jednorozměrnou i vícerozměrnou normalitu a Leveneho test zamítl shodu rozptylů. Proto dál používáme robustní varianty metod.

Potom zkoumáme strukturu polohy pomocí korelací, PCA a faktorové analýzy, typy střeleckých pozic Wardovým shlukováním a rozdíly mezi hlavou a nohou pomocí MANOVA. Logistickou regresí zjišťujeme, co rozhoduje o gólu, když střela padne ze stejného místa. Kruskalovým-Wallisovým testem porovnáváme střelce a na konci kontrolujeme, jestli závěry platí i při jiném postupu.

Jedna důležitá věc: xG je model někoho jiného. Používáme ho jen ke srovnání. Doporučení stavíme na skutečných gólech.

---

## Slide 4 – Hlavní zjištění: rozhoduje vzdálenost

*Asi 1 minuta.*

Hlavní zjištění je jednoduché. O gólu rozhoduje hlavně vzdálenost.

Modré body ukazují, jaký podíl střel skončil gólem v jednotlivých pásmech vzdálenosti, svislé čáry jsou 95procentní intervaly spolehlivosti. Modrá křivka je logistická regrese a oranžová čára průměrné xG understatu. Naše data a model understatu se tu téměř překrývají.

Každý metr navíc snižuje šanci na gól zhruba o deset procent, poměr šancí je 0,90. Pravděpodobnost gólu klesá pod deset procent zhruba v šestnácti metrech, tedy na hraně pokutového území, a pod pět procent ve dvaceti jedna metrech. Tento efekt vyšel ve všech variantách analýzy, proto ho označujeme jako silný důkaz. Pro trenéra z toho plyne první pravidlo: střílet do šestnácti metrů.

---

## Slide 5 – Doporučení 1: vybírejte pozici

*Asi 1 minuta 15 sekund.*

Abychom z toho udělali něco použitelného na hřišti, rozdělili jsme střely Wardovým hierarchickým shlukováním podle vzdálenosti, úhlu a boční odchylky do čtyř typů pozic. xG do shlukování záměrně nevstupuje, protože je samo spočítané z polohy.

Z pozice „blízko“, průměrně deset a půl metru, skončí gólem skoro dvacet procent střel. Ze všech ostatních pozic jen tři až sedm procent. Nejhorší je „dálka – bok“, střela z pětadvaceti metrů ze strany, kde je to necelá tři procenta. Rozdíly jsou statisticky průkazné a po doplnění chybějících střel vycházejí prakticky stejně. Přitom téměř 78 procent všech střel padá z pozic s podprůměrnou konverzí.

Doporučení tedy zní: z pozice „dálka – bok“ raději přihrát. Na tréninku se dá použít hra šest na pět, kde gól do šestnácti metrů platí za tři body a gól z dálky za jeden. Kdyby se pětina střel z horších pozic přesunula do lepších, bylo by gólů až o 28 procent víc. Zdůrazňujeme ale, že je to horní mez, ne předpověď. Z dálky se často střílí právě proto, že bližší možnost nebyla.

---

## Slide 6 – Doporučení 2: na osu, ale hlavně blíž

*Asi 1 minuta.*

Druhá otázka zní, jestli je důležitější hloubka, nebo šířka, tedy jak blízko, nebo jak moc ze středu.

Vzdálenost, úhel a boční odchylka se všechny počítají ze dvou souřadnic, proto PCA najde dvě komponenty, které dohromady vysvětlují přes 93 procent rozptylu. Faktorová analýza s rotací Varimax je umožní pojmenovat: první faktor je hloubka, druhý šířka. Vlevo jsou zátěže, vpravo vidíte, co z toho rozhoduje o gólu. Když je střelec o jednu směrodatnou odchylku blíž, šance na gól se zhruba zdvojnásobí. Šířka sama průkazný vliv nemá.

Úhel pomáhá: ze stejné vzdálenosti dává deset stupňů navíc zhruba tolik jako přiblížení o tři metry. Bez střel Rosse Barkleyho už ale efekt průkazný není, proto je důkaz jen střední. Pro trenéra: z ostrého úhlu u brankové čáry nestřílet, ale stáhnout míč před branku. Úhel pomáhá, ale až po přiblížení.

---

## Slide 7 – Doporučení 4: hlavička jako speciál

*Asi 1 minuta.*

Teď typ zakončení. Boxův M test zamítl shodu kovariančních matic, proto u MANOVA vyhodnocujeme robustní Pillaiovu stopu. MANOVA ukázala, že se hlava a noha průkazně liší tím, odkud se střílí. Hlavičky jdou průměrně z jedenácti metrů, střely nohou ze dvaceti. Post-hoc Games-Howellův test potvrdil, že se hlava liší od obou nohou, zatímco pravá a levá noha se mezi sebou neliší.

Hrubá konverze hlaviček je čtyři procenta, u nohou sedm až devět. Při pouhých 48 hlavičkách to ale samo průkazné není. Rozhodující je model gólu: ze stejného místa má hlavička zhruba šestkrát menší šanci než střela nohou, poměr šancí je 0,17. Směr drží ve všech variantách, interval je ale široký, proto i tady mluvíme o středním důkazu.

Pro trenéra: když to jde, zakončit nohou. Hlavičky trénovat jako patnáctiminutový speciál a jejich úspěšnost hodnotit až po zhruba stovce pokusů.

---

## Slide 8 – Doporučení 3 a 5: přihrávky a standardky

*Asi 1 minuta 15 sekund.*

Tento slide je pro nás důležitý, protože ukazuje, co data neumějí. Graf porovnává při stejné poloze dvě věci: modře skutečné góly, oranžově model understatu.

Model understatu například střelu po centru hodnotí ze stejného místa výrazně níž než střelu po přihrávce. Kdybychom doporučení stavěli na xG, řekli bychom trenérovi „necentrujte, hrajte po zemi“. Jenže to by bylo jen zjištění, jak je postavený cizí model. Skutečné góly mají velmi široké intervaly a po Holmově korekci na mnohonásobné testování není průkazný žádný efekt akce ani herní situace.

Podobně rohy: padlo z nich deset gólů z 67 střel, tedy nadprůměrně, ale korekci to nepřežije a nejspíš jde o sérii. Doporučení jsou proto opatrná. Centr hodnotit podle toho, kam dostane střelce, ne podle toho, jestli je to centr. A zpětnou přihrávku po zemi zkoušet jako pokus a výsledky zapisovat, aby se za sezónu dalo rozhodnout na vlastních datech.

---

## Slide 9 – Doporučení 6: zpětná vazba uvnitř role

*Asi 1 minuta.*

Poslední doporučení se týká jednotlivých hráčů. Brali jsme jen střely ze hry, protože standardky určuje role, ne rozhodnutí hráče.

Kruskalův-Wallisův test ukázal, že se hráči průkazně liší kvalitou pozic, ze kterých střílejí. Velkou část rozdílu ale vysvětluje role. Útočník Ollie Watkins střílí zblízka, střední záložníci hlavně z dálky. Srovnávat stopera se záložníkem by proto nebylo férové. Uvnitř rolí se křídla mezi sebou neliší, střední záložníci ano. Conor Hourihane a Douglas Luiz střílejí zpoza vápna ve více než osmdesáti procentech případů.

Pro trenéra: po zápase každému hráči jeden řádek s počtem střel, podílem střel zpoza vápna, xG a góly, a srovnávat ho s hráči ve stejné roli. Jako hlavní ukazatel stačí sledovat vzdálenost. Sama předpovídá gól s křížově validovaným AUC 0,73, model understatu má 0,74.

---

## Slide 10 – Platí to i jinak?

*Asi 1 minuta.*

Než jsme doporučení napsali, ověřili jsme, jestli nejsou náhodou nebo důsledkem jedné volby. Graf ukazuje tři klíčové efekty ve čtyřech variantách analýzy.

Za prvé, střely jednoho hráče nejsou nezávislé a Ross Barkley tvoří 36 procent vzorku. Proto u každého koeficientu bereme větší ze dvou směrodatných chyb, klasické a shlukované podle hráče. Za druhé jsme celý model přepočítali bez Barkleyho. Za třetí jsme ho přepočítali na všech střelách po vícenásobné imputaci polohy: dvacet doplněných datových sad, sloučených Rubinovými pravidly.

Výsledek: vzdálenost je průkazná ve všech variantách, proto silný důkaz. Úhel a hlavička mají ve všech variantách stejný směr, ale bez Barkleyho přestávají být průkazné, proto střední důkaz.

---

## Slide 11 – Shrnutí pro trenéra

*Asi 45 sekund.*

Shrnuto do jednoho slidu.

Co dělat: střílet do šestnácti metrů, z dálky jen při volném prostoru. Z ostrého úhlu stáhnout míč před branku. Když to jde, zakončit nohou a hlavičky trénovat jako speciál. Po zápase dát každému hráči jeden řádek a srovnávat ho uvnitř role. A sledovat podíl střel z pozice „blízko“, protože to je nejjednodušší ukazatel, že doporučení funguje.

Co nedělat: střílet z dálky ze strany, odkud padají necelá tři procenta gólů. Stavět plán na sérii gólů z rohů. Měnit typ přihrávky jen proto, že to říká model xG. Srovnávat stopera se záložníkem. A hodnotit hlavičky na pouhých 48 pokusech.

---

## Slide 12 – Meze a závěr

*Asi 45 sekund.*

Na závěr meze. Data ukazují souvislosti, ne příčiny. Nevíme, kde stáli obránci, ani co by se stalo, kdyby hráč nevystřelil. Gólů je málo, 60 se souřadnicemi a 87 celkem, proto slabší efekty označujeme jako nedoložené, ne jako neexistující. Jde o dvanáct hráčů, ne o jeden tým v jedné sezóně. A typy pozic ze shlukování jsou praktická typologie, ne přirozeně oddělené skupiny.

Hlavní sdělení: góly se dávají zblízka. Hráči proměňují šance přesně podle jejich kvality, dali 0,98 gólu na jeden očekávaný gól. Největší rezerva tedy není v zakončení, ale ve výběru místa, odkud se střílí.

Děkujeme za pozornost a rádi odpovíme na otázky.

---

# Příprava na otázky komise

*Nečte se. Krátké odpovědi, které lze říct vlastními slovy.*

**Proč jste nevyřadili střely bez souřadnic, nebo proč jste je neimputovali průměrem?**
Vyřazením bychom přišli o 27 z 90 gólů a chybění mírně závisí na hráči (p = 0,025), takže nejde o čistě náhodné chybění. Imputace průměrem by vytvořila umělý shluk. Proto jsme použili vícenásobnou imputaci typu kNN hot-deck: u 251 z 263 střel známe jednu souřadnici a xG s polohou silně souvisí. Imputaci jsme ověřili na úplných datech s uměle skrytou souřadnicí. Chyba odhadu vzdálenosti byla 1,6 m, když chybí Y, a 3,3 m, když chybí X. Prostorové metody, tedy shlukování, MANOVA a mapy, běží na úplných datech. Imputace slouží jako kontrola robustnosti.

**Proč u modelu gólu „konzervativní“ směrodatné chyby?**
Střely jednoho hráče nejsou nezávislé, takže klasické chyby jsou příliš optimistické. Shlukované chyby podle hráče jsou ale s 12 nevyváženými shluky samy nespolehlivé a u některých koeficientů vyšly dokonce užší. Proto bereme vždy tu větší z obou.

**Proč Holmova korekce jen pro kategoriální efekty?**
Vzdálenost a úhel jsou předem stanovené hlavní hypotézy. Dvanáct efektů typu zakončení, akce a situace je průzkumných a testují se naráz. U nich hrozí falešný objev, jako jsou rohy s p = 0,049.

**Proč faktorová analýza, když KMO je jen 0,54?**
Vzdálenost, úhel i boční odchylka jsou funkcemi dvou souřadnic, takže dvě komponenty jsou dané konstrukcí. Neprezentujeme to jako objev skryté struktury. Faktorovou analýzu používáme k pojmenování dvou os, hloubky a šířky, a k jejich porovnání v logistické regresi.

**Proč k = 4 shluky, když silueta je nejvyšší pro k = 2?**
Dva shluky jen rozdělí střely na vápno a dálku. Čtyři dávají trenérovi rozlišení „osa“ versus „bok“. Nízká silueta (0,36) i nízká shoda s K-means (ARI 0,40) říkají, že poloha je spojitá a shluky jsou praktická typologie. Tak to v práci i uvádíme.

**Proč jste nepoužili xG jako vysvětlující proměnnou?**
xG je výstup cizího modelu spočítaný z polohy a typu střely. Jako prediktor gólu by šlo o regresi na cizí předpověď. Používáme ho jen jako srovnání a v kalibračním modelu jako offset, kde testujeme, jestli se nějaká kategorie proměňuje jinak, než model čeká.

**Váš model gólu má AUC 0,73, xG 0,74. Je váš model horší?**
Je srovnatelný, ne lepší. Jde o křížově validované hodnoty. Starší verze práce uváděla 0,78 na trénovacích datech, což bylo nadhodnocené. S 60 góly nelze přínos dalších proměnných prokázat.

**Proč Welchova ANOVA a Games-Howell místo klasické ANOVA a Tukeyho testu?**
Leveneho test zamítl shodu rozptylů vzdálenosti mezi typy zakončení (p < 0,001). Welchova ANOVA i Games-Howellův test shodné rozptyly nepředpokládají.

**Proč je hlavička slabší až v modelu, a ne v prostém srovnání?**
Hrubá konverze hlaviček (4,2 %) je nižší než u nohou už v prostém srovnání, jen to při 48 hlavičkách není průkazné. Hlavičky jdou z bližších pozic, což jejich nevýhodu částečně zakrývá. Model ji odkryje, protože porovnává hlavu a nohu ze stejného místa. Jde o zavádějící proměnnou (confounding), nikoli o Simpsonův paradox, protože se směr neotáčí.
