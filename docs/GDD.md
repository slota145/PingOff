# Wypingwiniaj! – projekt gry

## Ustalone

- Gra 3D na telefon, zabawna i wciągająca, dla dziecka, które kocha pingwiny.
- Hodujesz pingwiny i patrzysz, co wyprawiają. Musi być na co patrzeć.
- Zajmujesz się nimi bezpośrednio: czeszesz, myjesz, głaszczesz.
- Otwierasz jajka: im rzadszy pingwin, tym większe widowisko.
- Minigierki z pingwinami dają pieniążki na jajka i zagrody.
- W menu jest aktualizacja gry przez GitHub.
- Pieniążki to monety z symbolem rybki.
- Pingwiny mają różne modele, żeby było różnorodnie.
- Pierwszy pingwin nazywa się **Kaniek**.
- Gracz dopiero zaczyna czytać, więc gra mówi obrazkami, a teksty są krótkie.

Wszystko poniżej to **propozycje**, dopóki autor ich nie zatwierdzi.

## Pętla gry

1. Zaglądasz do zagrody i widzisz, co pingwiny znowu nawyrabiały.
2. Głaszczesz, myjesz, czeszesz, karmisz. Szczęśliwe pingwiny przynoszą **monety z rybką**.
3. Dorabiasz w minigierce.
4. Kupujesz jajko i otwierasz je. TADAM!
5. Nowy pingwin poznaje stado. Robi się ciasno, więc powiększasz zagrodę. I od nowa.

## Zasady

- **Tylko monety z gry.** Żadnych prawdziwych pieniędzy, reklam ani odliczania, które straszy.
- **Pingwin nigdy nie umiera i nie ucieka.** Zaniedbany najwyżej strzela focha tyłem do kamery.
- **Jajko zawsze cieszy.** Powtórka daje śnieżne gwiazdki, a po kilku słabszych jajkach
  rzadkie jest gwarantowane.
- Da się grać 3 minuty i da się grać pół godziny.

## Pingwiny

Kilka różnych modeli: okrągły Kaniek, wysoki cesarski, chudy skalny z czubem, puchate pisklę i kolejne.
Wszystkie mają części o tych samych nazwach, więc każdy nowy wygłup od razu działa u wszystkich.

| Rzadkość | Przykłady |
| --- | --- |
| Zwykły | białooki, cesarski, mały niebieski |
| Rzadki | skalny z szalonym czubem, pingwin w szaliku |
| Epicki | pirat, kucharz, astronauta |
| Legendarny | lodowy z kryształu, tęczowy, złoty |
| **WYPINGWINISTY** | kosmiczny z galaktyką na brzuchu, Król Pingwin |

Każdy dostaje imię i **charakter**: śpioch, łobuz, głodomór, tancerz, strachajło. Charakter zmienia zachowanie.
Pisklę rośnie dzięki opiece: pisklę, młodziak, dorosły.

### Co wyprawiają (żeby było co oglądać)

- Sami: ślizg na brzuchu, potknięcie, otrząsanie z wody, drzemka na stojąco, taniec, pogoń za płatkiem śniegu.
- Razem: kradzież rybki i pościg, wręczanie kamyka na znak przyjaźni, tulenie się w kupie na mrozie, domino,
  kolejka do wody, w której ostatni spycha pierwszego.
- Z przedmiotami: zjeżdżalnia, trampolina, piłka, bałwan, radio.
- Rzadkie scenki (np. pingwin z walizką) trafiają do **Pingwinopedii** jako zdjęcia do zebrania.

## Opieka

Bliska kamera na jednego pingwina i narzędzie w palcu.

- **Głaskanie:** mruży oczy, przechyla się do palca. Każdy ma ulubione miejsce.
- **Mycie:** piana rośnie pod palcem, potem prysznic i otrząsanie, które chlapie na ekran.
- **Czesanie:** napuszony kłębek stopniowo robi się gładki, a czub można ułożyć.

Do tego wibracje telefonu i dźwięki.

## Otwieranie jajka

1. Jajko spada i wbija się w śnieg. Podskakuje, a w środku coś się rusza.
2. Trzy stuknięcia. Przy każdym pęka i **może awansować** na wyższą rzadkość: nowy kolor blasku, wyższy dźwięk.
3. Cisza na pół sekundy. Widać tylko oczy w pęknięciu.
4. Wybuch skorupek i wejście pingwina.

| Rzadkość | Widowisko |
| --- | --- |
| Zwykły | puf śniegu, „kwak!”, pingwin się przewraca |
| Rzadki | niebieskie światło, konfetti, obrót |
| Epicki | trzęsie się ekran, fajerwerki, wejście z rekwizytem |
| Legendarny | robi się noc, zorza, chór, złoty deszcz |
| WYPINGWINISTY | całe stado robi szpaler i falę, jajko startuje jak rakieta |

Własne jajka i własny styl: bez grafik i dźwięków z innych gier.

### Jak to działa teraz (wersja 0.3.0)

Liczby są w `scripts/core/catalog.gd` i łatwo je zmienić.

- Jajko kosztuje 50 monet, pierwsze jest za darmo i daje co najmniej rzadkiego pingwina.
- Szanse: zwykły 54%, rzadki 30%, epicki 11%, legendarny 4%, WYPINGWINISTY 1%. Gra ich nie pokazuje.
- Pech się kończy: rzadki lub lepszy najpóźniej w 4. jajku z rzędu, epicki w 12., legendarny w 35., WYPINGWINISTY w 60.
  W połowie jajek gra szuka kogoś nowego, w reszcie może trafić się każdy z danej rzadkości, także znajomy.
  Po 20 jajkach jest zwykle około 17 pingwinów, a cały album to około 220 jajek.
- Powtórka nie daje monet, tylko zbliża pingwina do śnieżnych gwiazdek (niżej).
- W zatoce mieści się 8 pingwinów (po powiększeniu 11 i 14), reszta śpi w igloo. Zamienia się je w albumie.
- **Śnieżna bitwa (zatwierdzona przez autora):** drużyny 3 na 3 rzucają śnieżkami na małej arenie, runda trwa około 90 sekund. Zbiera się
  rybki z przerębla, wygrywa drużyna, która pierwsza ma 10. Trafiony pingwin zamienia się na chwilę w bałwanka i gubi rybki. Gatunki
  rzucają różnie, a superatakiem jest popisowy numer. Monety są za każdą rundę, także przegraną. Tylko własne pomysły i grafiki, nic z cudzych
  gier. Bez gry z obcymi przez internet.
  Olek i Ola mają własne, wyjątkowe style i superataki; pozostałe gatunki też mają być jak najbardziej różne.
  Ma wciągać i zachęcać do wypróbowania każdego pingwina, a pingwiny **ulepsza się za monety**.
  Propozycje do bitwy (jeszcze nie ustalenia): 5 poziomów (30, 60, 100 i 150 monet: szybsze śnieżki, dodatkowe serduszko, większy superatak,
  własny ślad śnieżek), premia za pierwszą rundę każdym pingwinem, poziomy pingwinów (najpierw były medale za wygrane), pingwin dnia z podwójnymi monetami,
  droga z nagrodami (od 0.55.0 droga sezonu). Niczego nigdy się nie traci.
  Gotowe w 0.14.0. Runda trwa do 10 rybek albo 90 sekund, zwykle około minuty. Monety (propozycja): 60 za wygraną, 30 za przegraną i 4 za
  każdą złapaną rybkę, czyli około 75 na rundę. Przeciwnicy dopasowują się do gracza, ale nie do ulepszeń.
- **Lodowy domek (gotowy w 0.13.0, 55 mebli, 8 ścian i 9 podłóg):** stuknięcie igloo wpuszcza do środka. Pokoje dokupuje się za monety (salon z sypialnią, kuchnia,
  łazienka, pokój zabaw), meble gracz ustawia sam, a mieszkają tam i używają ich pingwiny, które nie są akurat w zatoce.

### Każdy pingwin walczy po swojemu (decyzja autora)

Ustalone: **każdy pingwin ma własny atak i własną supermoc**, takie jak na jego medalach (obrazki autora). Gotowe od 0.16.0; szczegóły są
w `scripts/world/battle/kits/<gatunek>.gd`. Tabela to pierwotne pomysły, w grze niektóre wyszły trochę inaczej. Siły są wyrównane: w próbach
komputera z komputerem każdy pingwin wygrywa mniej więcej 40–60% rund.

| Pingwin | Atak | Pingwin | Atak |
|---|---|---|---|
| Kaniek | śnieżka z procy ze szalika, dłuższe trzymanie = mocniej | Bidonek | psika wodą, na śniegu zostaje śliski lód |
| Cesarski | toczy wielkie jajo, które wraca do niego | Ninja | śnieżne gwiazdki i zniknięcie w obłoku |
| Czubek | koncertowa fala dźwięku z czuba | Czarodziej | gwiazdka, która sama szuka przeciwnika |
| Pisklak | rzuca kawałkami skorupki i chowa się w jajku | Bohater | laserowe spojrzenie ze śniegu |
| Kropek | jojo na sznurku | Alchemik | losowa mikstura: lód, bąbelki albo klej |
| Smyk | trzy szybkie śnieżki w biegu, bez zatrzymywania | Kyubi | szczeka śnieżną kulą, a zaspy odkopuje łapami |
| Pulpet | skacze na brzuch i robi falę | Bogacz | monety, które odbijają się między przeciwnikami |
| Łatek | ślizg z rybą jak z mieczykiem | Złotek | złota kula, błysk na chwilę oślepia |
| Kucharz | naleśnik, który przykleja się do dzioba | Lawek | kałuża ciepłej lawy, topi zaspy i ścianki |
| Śpioch | poduszka, trafiony ziewa i zwalnia | Robot | rękawica na sprężynie |
| Zezik | celuje w jedną stronę, leci w dwie | Smokuś | oddech, który po drodze rośnie |
| Śmigiełko | rzut z powietrza ponad ściankami | Król | rozkazuje: strażnik ze śniegu rzuca za niego |
| Pompon | rzuca pomponem na gumce, przyciąga nim rybki | Lodek | sople wyrastające ze śniegu w linii |
| Aloha | kokos, który pęka na trzy części | Kosmo | rakieta sterowana palcem |
| Strażak | wąż z wodą, ciągły strumień spycha | Nurek | bąbel, który unosi przeciwnika |
| Dinuś | ryk, a za nim ogonem w koło | | |

### Wielkie mapy i nowe tryby (gotowe od 0.50.0, ustalone z autorem)

- Tryby: **Rybki** (3 na 3 na małych arenach, bez zmian), **Każdy sam** (10 pingwinów), **Dwójki** (5 drużyn) i **Trójki** (4 drużyny).
- Punkt za każdego ulepionego bałwana. Wygrywa ten, kto pierwszy zbierze 7 (sam), 11 (dwójki) albo 15 (trójki), albo kto ma najwięcej po dwóch minutach. Remis: dogrywka.
- Najlepszy nosi koronę i liczy się za dwa punkty. Rybka na ziemi oddaje serce i trochę gwiazdy.
- Swoi zawsze niebiescy, wszyscy inni czerwoni. Strzałki na brzegu ekranu pokazują kolegów i najbliższego rywala.
- Puchar: pierwsze miejsce, a w „Każdy sam” całe podium. Za każde miejsce są monety, nic nie przepada. Poziom rywali sam się dopasowuje, osobno od małych aren.
- Na każdej mapie coś się rusza: bele siana i wiatrak (łąka), taśmy i zębatki (fabryka), żółw, krab i bąbelki, które niosą przez mapę (dno morza),
  wozy i fontanna, która leczy (zamek), beczki i armaty, z których się leci (piraci). W trawie, parze i paprociach można się schować.
- Domyślnie mapa jest niespodzianką (co rundę inna). Obrazki autora: `docs/references/battle_map_*.jpg`.

### Ostatni pingwin i Ostatnia para (gotowe od 0.52.0, plan zatwierdzony przez autora)

Battle royal na pięciu wielkich mapach: dziesięciu samotników albo pięć par, runda trwa do około dwóch minut.
- **Skrzynki** (szesnaście) rozbijają dwa rzuty albo jedna supermoc, obojętnie czym pingwin rzuca. Wypadają gwiazdki, czasem rybka.
- **Gwiazdki** działają do końca rundy: mocniejsze śnieżki, trafienia mniej bolą, kawałek serduszka i gwiazdy. Liczba stoi nad głową, a pingwin odrobinę rośnie. Bałwan gubi połowę.
- **Śnieżyca** rusza po 20 sekundach i zwęża się do kółka na środku. Szczypie powoli, gracza słabiej; niebieska strzałka pokazuje drogę.
- **Każdy wstaje jeden raz.** W parze można wstawać, dopóki gra przyjaciel: samo mija 7 sekund, a stojący obok odkopuje szybko.
- Gdy gracz odpadnie, od razu jest karta z miejscem i monetami, bez czekania na resztę. Monety są za każde miejsce.
- Na łatwych poziomach gracz obrywa o połowę słabiej. Poziom rywali dopasowuje się sam, tak jak w innych trybach.

### Sejf (gotowe od 0.53.0, z planu zatwierdzonego przez autora)

Trzech na trzech na małych arenach: każda drużyna ma przy bazie sejf. Runda trwa najwyżej 100 sekund.
- Kto pierwszy rozbije sejf rywali, wygrywa. Po czasie wygrywa ten, czyj sejf jest mniej obity, a przy remisie decyduje następne trafienie.
- Rzut to mniej więcej jedno trafienie (powolni rzucający biją mocniej), supermoc cztery, złota jeszcze więcej. Własnego sejfu nie da się zepsuć.
- Stuknięcie bez celowania leci w sejf, chyba że bliżej stoi rywal. Rybki leczą i ładują gwiazdę.
- Każde trafienie gracza to jedna moneta, najwyżej 20 na rundę.
- Na łatwych poziomach niebieski sejf jest twardszy. Z każdej drużyny ktoś pilnuje sejfu, a gdy jest źle, wraca drugi.
- W tym trybie rywale są czerwoni, zgodnie z zasadą „swoi niebiescy, inni czerwoni”.

### Wspólna walka z bossem (gotowe od 0.54.0, tryb zatwierdzony, szczegóły to propozycje)

- Boss: Wielki Yeti, duży krewniak małego yeti z jajek. Ktoś go obudził i jest niewyspany. Król Bałwanów zostaje w „Ostatnim na krze”.
- Trzy pingwiny w jednej drużynie przeciw jednemu olbrzymowi, w jego własnej dolinie. Prompty: `docs/PROMPTY.md`, część 42.
- Trzy etapy: marudny, zły (szybszy, para z uszu), śpiący. Na końcu nie przegrywa, tylko zasypia z poduszką.
- Psoty zawsze widać wcześniej na śniegu czerwonym znakiem: wielka śnieżka, tupnięcie z falą, sople z góry, kapeć, który wraca jak bumerang, mali pomocnicy.
- Po dużej psocie siada zakręcony i wtedy trafienia liczą się podwójnie.
- Pingwin zamieniony w bałwanka wraca po chwili. Gdy skończy się czas, Yeti idzie spać sam i monety też są, tylko mniej.
- Co jakiś czas pojawia się kubek kakao: pełne zdrowie i pół supermocy. Małe yeti jeżdżą na brzuchach; trafione śmieją się i biegną do domu.
- Monety: 80 za uśpienie, 25–40 gdy zaśnie sam, do tego rybki i po monecie za trafienie. Yeti ma własny poziom (`Save.battle.yeti`): po uśpieniu jest
  następnym razem silniejszy, po nieudanej walce łagodniejszy. Obrazki autora: `docs/references/battle_yeti*.jpg`.

### Droga sezonu (gotowe od 0.55.0, plan zatwierdzony przez autora)

- Jedna droga dla wszystkich trybów zamiast drogi pucharów. Wygrana to 2 kroki, przegrana 1, więc pingwin idzie zawsze. Do skrzyni jest 56 kroków, czyli około 30–40 bitew.
- Szesnaście przystanków: monety, jajka, śnieżki, ramka na portret, w pierwszym sezonie także areny 2 i 3. Na końcu skrzynia: 200 monet, jajko, medal krainy i nowy sezon.
- Krainy po kolei: zima, piraci, dno morza, zamek, potem od nowa (medale się liczą: ×2, ×3…). Obrazki autora: `docs/references/battle_season_*.jpg`.
- Sezon kończy się tylko wtedy, gdy gracz dojdzie do mety, nigdy z kalendarza. Nic nie przepada: nieodebrane nagrody daje skrzynia, nadmiar kroków przechodzi dalej,
  a rzecz, którą gracz już ma, zamienia się w 60 monet. Stare puchary, śnieżki i areny zostały, a czekające nagrody gra oddała sama.
- **Szafa na mapie:** 17 śnieżek i 8 ramek. Śnieżka zastępuje to, czym rzuca pingwin gracza (tylko wygląd), supermoc i fale zostają swoje. Gracz sam ją zakłada, żeby
  nie zniknął własny rzut pingwina. Ramka jest przy pingwinie na mapie i na liczniku w bitwie oraz na podium.
- Propozycje w środku: kolejność nagród, liczby kroków. Rzeczy starczą na 8 sezonów, potem przystanki dają monety i jajka.

### Poziomy pingwinów (od 0.56.0)

- Każdy pingwin ma własny pasek i poziom bez końca. Bitwa daje 1 punkt, wygrana 2, w każdym trybie. Pierwsze poziomy przychodzą szybko (2, 3, 4, 5 punktów), potem co 6 punktów.
- Poziomy liczą się z rozegranych i wygranych bitew, więc stare zapisy dostały je od razu i nic nie może przepaść.
- Co drugi poziom daje coś do pokazania: iskry (15 rodzajów, lecą za śnieżkami, wybuchają przy trafieniu i przy supermocy) albo taniec po bitwie (8). Pozostałe i wszystkie od 48. dają 30 monet.
- Każdy pingwin zdobywa je w innej kolejności i tylko dla siebie, żeby warto było grać różnymi.
- Kółko z numerem zmienia kolor i kształt (2, 3, 5, 10, 15, 20, 30, 40, 50) i zastąpiło medale za wygrane. Stuknięcie otwiera okno z iskrami i tańcami.
- Poziom nie daje siły. Siła rośnie tylko z ulepszeń za monety i ma szczyt. Gwiazdki mistrzostwa autor odrzucił.

### Co to robi? (gotowe od 0.51.0, pomysł autora)

W wyborze pingwina trzy obrazki (rzut, supermoc, gadżet) mają mały znak zapytania. Stuknięcie otwiera pokaz: pingwin w kółko robi tę sztuczkę na
prawdziwej arenie, a obok jest nazwa i jedno, dwa krótkie zdania. Dzięki temu dziecko rozumie ją z samego patrzenia, a dorosły ma co przeczytać na głos.
W pokazie nic się nie liczy i nic się nie zapisuje; co trzecia supermoc jest złota, jak w bitwie.

### Gadżety i złota supermoc (gotowe od 0.49.0, plan zatwierdzony przez autora)

Trzeci przycisk, zielony. Każdy pingwin ma jeden własny gadżet, który po użyciu sam się odnawia (10–18 s). Konkretne gadżety to propozycje, ikonki
autora: `docs/references/battle_gadgets_*.jpg`. Jedno stuknięcie działa od razu, bez celowania. Nad pingwinem wyskakuje obrazek gadżetu, żeby było widać, co się stało.
Gracz nigdy nie traci sterowania: straszenie i wabienie tylko go na chwilę spowalniają.

**Złota supermoc:** po dwóch zwykłych gwiazdach trzecia jest złota: o 40% mocniejsza, z falą, która odpycha rywali, i serduszkiem dla drużyny obok.
Trzy małe gwiazdki przy przycisku pokazują, ile jeszcze brakuje; liczenie przechodzi na następną rundę.

| Pingwin | Gadżet | Pingwin | Gadżet |
|---|---|---|---|
| Kaniek | sanki: szybki zjazd do przodu | Cesarski | ciepły koc: serduszko dla niego i kolegi obok |
| Czubek | głośnik: BUM odpycha wszystkich dookoła | Pisklak | jajko na sprężynach: skok nad ścianką |
| Kropek | gumowe koło: śnieżki się odbijają | Smyk | buty ze skrzydłami: turbo |
| Pulpet | trampolina: wyrzuca w górę, koledzy przeskoczą ściankę | Łatek | puszka z rybką: jedno serduszko |
| Kucharz | garnek zupy: koledzy obok wracają do zdrowia | Śpioch | budzik: dzwoni i na chwilę zamraża ze strachu |
| Zezik | śmieszne okulary: następny rzut leci potrójnie | Śmigiełko | wiatrak: zdmuchuje śnieżki i rywali |
| Pompon | kłębek wełny: plącze nogi | Aloha | deska: surfuje przez całą arenę |
| Strażak | syrena: cała drużyna biegnie szybciej | Nurek | peryskop: chowa się pod śniegiem i idzie dalej |
| Dinuś | jajo: mały dinuś goni najbliższego rywala | Arbuzik | sadzonka: arbuz rośnie i pęka, gdy ktoś podejdzie |
| Bidonek | sok ze słomką: od razu pełno śnieżek | Kosmo | plecak odrzutowy: przelatuje nad ściankami |
| Ninja | kula dymu: wraca tam, gdzie był przed chwilą | Czarodziej | kapelusz: znika i wyskakuje kawałek dalej |
| Bohater | pas z gwiazdą: zatrzymuje następne trafienie | Alchemik | mikstura: na chwilę robi się wielki |
| Kyubi | zakopana kość: rywale biegną ją sprawdzić | Bogacz | świnka skarbonka: zbiera śnieżki, a potem wybucha monetami |
| Pirat | beczka: toczy się i rozpycha | Lodek | łyżwy: szybka jazda, a za nim śliski lód |
| Tęczuś | parasol: chroni wszystkich, którzy pod nim stoją | Złotek | magnes: przyciąga rybki |
| Lawek | ognisko: przy nim śnieżki ładują się szybciej | Robot | mały robocik: chodzi za nim i leczy |
| Król | czerwony dywan: koledzy biegną po nim szybciej | Smokuś | skrzydełka: krótki lot |
| Olek | powerbank: doładowuje supermoc | Ola | wiadro piany: ściana piany połyka śnieżki |
| Anioł | piórko: bałwanek z drużyny wraca od razu do gry | Diablik | psikus: zamienia się miejscami z rywalem |
| Rycerz | murek: stawia kawałek zamku | Daniel | krzak: sadzi kryjówkę |
| Krzychu | siatka: łapie na chwilę w pułapkę | Jednorożec | złota podkowa: tęczowy galop |
| Wampirek | sok pomidorowy: następne trafienia oddają mu serduszka | Wiking | róg: następny rzut całej drużyny jest wielki |
| Pszczółka | ul: pszczółki gonią, kto podejdzie | Fijap | płyn do prania: zmywa wszystko, co złe |
| Banan | dmuchany banan: rywale celują w niego | Kociorybka | karton: chodzi schowana w pudełku |
| Domka | torebka: wyskakuje z niej niespodzianka | Gocha | kryształowa kula: pokazuje schowanych i ich spowalnia |
| Kacha | pokrywka: odbija śnieżki z powrotem | Waldek | pas siłacza: nikt go nie przesunie, a trafienia mniej bolą |
| Tofina | latający dysk: przynosi rybkę | Mopsik | piszcząca kaczuszka: rywale na chwilę uciekają |

## Minigierki

1. **Zjazd na brzuchu:** **gotowy (0.4.0), bez końca od 0.5.0.** Ustalone z autorem: pingwin jedzie sam, steruje się przeciąganiem palca
   (pingwin przesuwa się tyle, ile palec), trasa nie ma końca i z czasem robi się trudniejsza. Jeden bałwan nie kończy jazdy, robi śmieszne BUM.
   Propozycje do sprawdzenia z młodym: 3 serduszka (bałwan zabiera jedno i 3 monety, za każdą bramą leży nowe), co 324 m lodowa brama z nowym
   poziomem i porą dnia, od 3. poziomu bałwany jeżdżące na boki, prędkość od 10 do 21 m/s, turbo rozbija bałwany, zapisany rekord w metrach.
   Monet jest około 150 na minutę dobrej jazdy. Gwiazdki: 1 za jazdę, 2 za pierwszą bramę, 3 za drugą.
   **Klimaty (0.17.0, pomysł autora):** za każdą bramą inna kraina: góry, dolina dinozaurów (0.70.0), kosmos (0.71.0), piraci, dno morza (0.72.0), noc z zorzą, pokój zabawek (0.74.0), jaskinia, słodycze, zamek z duszkami (0.73.0), a potem od początku i trochę
   później o porze dnia. Propozycja: każdy zjazd zaczyna się w następnej krainie, żeby nawet krótkie zjazdy pokazały wszystkie.
   **Dolina dinozaurów (0.70.0):** zieleń, ciepłe morze, żywe dinozaury przy torze, tunel z żeber. Zamiast bałwanków stoją jajka z maluchem, który po
   stuknięciu odbiega cały i zadowolony. Dwa razy na krainę wybucha wulkan i na tor spada 11 monet. Trasą wyścigu na razie nie jest.
   **Kosmos (0.71.0):** lód jest świecącą wstęgą wśród gwiazd, pod nim nie ma morza (dlatego nie ma tu przerębli). Wszystko spada wolniej, więc skok ze skoczni trwa ok. 1,8 s
   zamiast 1,1. Zamiast bałwanków stoją zielone ufoludki: po stuknięciu odlatują do domu swoim talerzykiem. Dwa razy na krainę pingwina wyprzedza rakieta i sypie 18 monet.
   **Dno morza (0.72.0):** przed krainą i za nią stoi ściana wody z pluskiem. Zamiast morza jest piasek z tańczącym światłem, za pingwinem lecą bąbelki, a skok trwa trochę dłużej.
   Zamiast bałwanów siedzą rozdymki (stuknięta syczy i lata jak balonik), a dwa razy w krainie wyprzedza pingwina łódź podwodna i zrzuca monety w bąbelkach.
   **Zamek z duszkami (0.73.0):** ostatnia kraina, wesoła noc bez straszenia: uśmiechnięty księżyc, latarnie, które oświetlają śnieg, i dynie z buziami. Stuknięta dynia wypuszcza śmiejącego się duszka,
   a raz w krainie duszki wyskakują po obu stronach toru i rzucają monety na lód.
   **Pokój zabawek (0.74.0):** pingwin jest mały jak figurka i jedzie po podłodze wielkiego pokoju między klockami, kredkami i misiami; za torem krąży pociąg. Stuknięty robot kręci się i maszeruje do domu,
   a raz w krainie obok toru przewracają się dwa rzędy domina, tak szybko jak jedzie pingwin, i każda kostka wyrzuca monetę.
   **Wielkie momenty (0.75.0, ustalone z autorem):** w ostatniej części każdej krainy jest jeden wielki moment, za każdym razem inny (dawniej druga niespodzianka krainy). Stromy zjazd i sprężynę wymyślił autor, sprężyna leży jak korkociąg.
   Pętla: raz do góry nogami. Sprężyna: cztery razy dookoła, a kamera leci środkiem. Tunel: lód zamknięty prawie dookoła, po ścianach można jeździć, a obręcze z kryształami mijają się coraz szybciej.
   Stroma górka: rakiety pchają na szczyt (32 m), chwila ciszy i najszybszy zjazd w grze. Nie ma tam bałwanków i nie da się wypaść, można tylko zbierać monety. To, co niesie pingwina, czeka obok, a czas mocy stoi, więc nic nie przepada;
   pociąg z przyjaciół jedzie razem z nim. Kamera skręca łagodniej niż pingwin, żeby nikomu nie kręciło się w głowie. Na końcu brawa i 10 monet. Jaskinia ma tylko tunel i górkę, bo reszta by się nie zmieściła.
   **Wielkie loty (0.76.0, pomysły i podział ustalone z autorem):** Lejek: rakiety pchają na jego brzeg (44 m), pingwin krąży coraz ciaśniej, wpada do dziury i spada pionowo; palcem steruje się lotem po monety, a rampa oddaje go na tor.
   Każda kraina ma swoje miękkie lądowanie (torty, misie, duszki, koralowce...). Skok: długa rampa, lot nad przepaścią ze zwolnieniem i fikołkiem na szczycie, zawsze doleci na drugą stronę (nad morzem, nad dziurą w podłodze, a w kosmosie nad czarną dziurą).
   Wystrzał: armata (u dinozaurów wulkan, w kosmosie rakieta), kółko po chmurach 37 m nad ziemią i powrót po tęczy.
   **Tor bobslejowy (0.67.0, pomysł autora):** tor jest szerszy (7,4 m zamiast 5,2), a na zakrętach lód jest wklęsły i po zewnętrznej stronie wspina się o ok. 2 m. Gdy gracz nie rusza palcem,
   zakręt sam niesie pingwina w górę bandy. Im wyżej, tym szybciej, a na górze leżą rzędy monet; bałwanek stoi na dole, gdzie nic nie ma do zebrania. Kamera lekko się przechyla,
   a zakręty zapowiadają tablice ze strzałkami. Wyścig ma dalej płaski lód. Dalszy plan zjazdu: `docs/ROADMAP.md`.
   **Siedem nowych mocy (0.68.0, pomysł autora: helikopter „i tym podobne”):** kupuje się je i ulepsza w sklepie (strona „Zjazd”, po pięć gwiazdek), a na trasie leżą w bańkach. Śmigłowiec w pierwszej gwiazdce ma każdy za darmo.
   Śmigłowiec, balony i ufo niosą pingwina nad torem, wieloryb połyka go i wystrzeliwuje daleko w przód, kula rośnie i taranuje bałwany. Niesie zawsze **tylko jedna** taka moc naraz (przeręble wtedy też omijamy).
   Pociąg (2–4 własne pingwiny z widowni, każdy bierze taką samą monetę jak gracz) i złota rybka (zamienia bałwany w monety, sypie monety po drodze) mogą działać razem z innymi, tak jak magnes i rakieta.
   **Warsztat i sprzęt do jazdy (0.69.0):** przycisk z kluczami na starcie zjazdu. Stuknięcie w kartę = przymiarka na obrotnicy, kupione od razu jedzie. Sprzęt nigdy nie jest gorszy od brzuszka:
   kaczuszka odbija się od pierwszego bałwanka po każdej bramie, taca jest szybsza i kręci się w skoku, wanna łapie monety z daleka, deska wysoko skacze (+3 monety za skok), arbuz strzela pestkami w bałwanki,
   dywan długo szybuje, bobslej jest najszybszy, na chmurce moce działają o 40% dłużej, a w złotych saniach co trzecia moneta liczy się podwójnie. Gdy pingwina niesie moc albo jest pod lodem, sprzęt znika i potem wraca.
   Ulepszenia: prędkość, serduszka (do 5), mocny start, złote monety (część monet jest warta 5), więcej mocy na trasie. Wyścig na brzuszkach z tego nie korzysta, żeby był równy.
   **Mocny start i większa prędkość (0.77.0, pomysł autora):** kto kupił mocny start, ma obok „Jazda!” przycisk z rakietą (można go pominąć; szary prowadzi do warsztatu). Po „3, 2, 1” pingwin leci 150, 300, 500, 750 albo
   1000 m z prędkością ok. 150 km/h i nic nie może go zatrzymać: bałwany się rozlatują, monety same wpadają, moce z trasy zamieniają się w 5 monet, a wielkie momenty przejeżdża szybciej. Na końcu fala śniegu zmiata bałwany stojące tuż przed nim.
   Ulepszona prędkość na początku trasy dodaje niewiele, a całość (do ok. 128 km/h zamiast 76) dopiero od 1500 m; bałwany stoją wtedy rzadziej, żeby zawsze był czas skręcić. Licznik prędkości jest w rogu, a największa prędkość na karcie na końcu.
   **Ucieczka przed kulą (0.78.0, pomysł zatwierdzony przez autora):** kula czeka na górce obok toru i nie może się doczekać. Gdy pingwin przejedzie, wskakuje na lód i turla się za nim. Strzałki przyspieszają, zaspy zwalniają. Kto zostanie złapany, kula się z nią 2 sekundy, zbiera monety i wyskakuje do przodu: niczego nie traci, a drugi raz go nie złapie. Kto ucieknie, dostaje 10 monet. Na końcu kula pęka i wyskakuje z niej mieszkaniec krainy. Kamera patrzy zza kuli, z góry, żeby było widać oboje; dlatego w niskiej jaskini kuli nie ma.
   **Rozwidlenia (0.79.0, decyzja autora):** drogi mają wyglądać zupełnie inaczej. W lewo jedzie się dalej przez krainę (spokojnie), w prawo wjeżdża się do środka zupełnie innego miejsca (skocznie i więcej monet), a przed rozwidleniem stoją duże tablice z obrazkami. Od autora: dinozaury – jaskinia pełna lawy, kosmos – stacja kosmiczna, zamek – środek zamku albo jego mury. Pozostałe miejsca: góry – wielkie igloo, piraci – ładownia galeonu ze skarbem, dno morza – łódź podwodna, zorza – lodowy pałac, zabawki – pudełko z tekturowym zamkiem, jaskinia – stara kopalnia klejnotów, cukierki – fabryka czekolady. Zrobione w 0.79.0: w co drugiej krainie na zmianę z innym wielkim momentem. Kto nic nie zrobi, też przejedzie: śnieżny klin sam odsuwa na bliższą drogę. W lewo jest 14 monet i serduszko, w prawo dwie skocznie z fikołkami i dużo więcej monet. W środku miejsca zmienia się światło i słychać jego odgłosy.
   **Pęd (0.80.0, decyzja autora):** wielkie momenty nie zabierają prędkości: kto wjeżdża szybko, wyjeżdża jeszcze szybciej (wyjątki: lufa armaty, bo tam się czeka na wystrzał, i sam środek lejka). Najwyższa prędkość z pełnym warsztatem to ok. 170–180 km/h, z turbo ponad 200. Od ok. 100 km/h wiatr i złożone skrzydła, od 140 iskry i ognisty ślad, od 180 huk i kometa. Kamera ma się prawie nie trząść. Armata połyka pingwina, ten wygląda z lufy, lont, armata puchnie i strzela jak guma.
   **Turbo (0.81.0, decyzja autora):** kto wjeżdża w wielki moment z prędkością od ok. 130 km/h, dostaje jego specjalny przebieg z napisem „TURBO!”: tęczowe światło pod brzuszkiem, obręcze grające gamę, magnes na monety, dużo więcej monet i +30 na koniec (zwykle +10). Pętla: druga, większa, cała ze światła. Górka: lot ze szczytu z saltami. Otchłań: wyżej i lądowanie jak kometa. Armata: lot ponad chmury w fajerwerkach. Rozwidlenia: dwa razy dłuższe skoki. Korkociąg, tunel i lejek: tęczowa spirala. Wielka kula nie ma turbo. Naraz jest na ekranie jedno duże słowo.
2. **Wyścig na brzuszkach (0.17.0, pomysł szefa):** cztery pingwiny (od 0.17.1, wcześniej sześć), jedna trasa z metą, około minuty jazdy. Ustalone z autorem: steruje się jak na
   zjeździe, prezenty dają moc na jeden duży przycisk (rakieta, śnieżka, bańka, magnes, śluz, wielka kula, zamieć, skrzydła), a na końcu jest
   podium. Propozycje: kto jest z tyłu, dostaje lepsze moce; na trasie dwa rozwidlenia; monety za miejsce 45/35/25/20 plus zebrane;
   rywale stają się lepsi po wygranych i słabsi po przegranych; góry, jaskinia i zorza za darmo, piraci 150, słodycze 200 monet.
   W przerwanym wyścigu zostają zebrane monety. **Uwaga szefa (0.17.1):** rywale nie mogą popychać gracza ani trafić go rakietą, sami ustępują, a on może rozpychać ich.
3. **Wędkowanie:** łapiesz ryby, omijasz stary but.
4. **Wieża pingwinów:** układasz je jeden na drugim, aż wszystko runie.
5. **Kręgle:** pingwin jest kulą. Kręgle też są pingwinami.

6. **Ratunku, tulasy!** (gotowe od 0.82.0, pomysł autora): tłum bałwanków biegnie, żeby się przytulić, a pingwin rzuca sam. Opis niżej.

Grasz własnymi pingwinami, więc wyklute z jajka cudo od razu się przydaje.

### Ratunku, tulasy! (wersja 0.82.0)

Ustalone z autorem: nowa gra o tłumie bałwanków według jego ośmiu obrazków (`docs/references/hug_*.jpg`). Reszta to propozycje do sprawdzenia przez gracza.

- **Sterowanie:** jeden palec gdziekolwiek na ekranie (pojawia się gałka), rzuty same. Każdy pingwin zaczyna ze swoim atakiem z bitwy.
- **Runda:** ok. 3 minuty (autor nie wybrał między 3 a 5, więc na razie krócej; `HugsBook.GIANT_AT`). Po 2,5 minuty przychodzi olbrzym krainy. Gdy pójdzie szczęśliwy do domu,
  można grać **Dalej** bez końca, a co 75 sekund przychodzi następny olbrzym.
- **Śnieżynki i karty:** po każdym poziomie jedna z trzech kart: 12 mocy i 7 dodatków, najwyżej po 5 naraz, każda do pięciu gwiazdek. Moc z pięcioma gwiazdkami i pasującym
  dodatkiem dostaje złotą kartę **SUPER**.
- **Bałwanki:** 12 rodzajów, przychodzą po kolei. Garnek na głowie chroni, lodowy rozpada się na trzy maluchy, kartonowy udaje pudełko, narciarze jadą prosto.
- **Olbrzymy:** Babcia, DJ, Tort, Ośmiornica, Miś i Kucharz. Trzy psoty (uścisk, rzut, hop), każda najpierw pokazuje czerwone kółko.
- **Nic nie przepada:** gdy skończą się serduszka, wszyscy robią wielki przytulas, a monety są już w skarbonce. Przegrana ułatwia następną rundę, wygrana trochę utrudnia.
- **Skrzynie (wersja 0.82.1, decyzja autora):** otwieranie ma dawać emocje: widowisko, w którym losuje się 1, 2 albo 3 moce naraz. Skrzynia spada, trzęsie się trzy razy (kolor światła
  zdradza, ile będzie: niebieski, fioletowy, złoty), wybucha, a okienka z mocami kręcą się i stają po kolei; stuknięcie zatrzymuje następne. Moce są losowane i przyznane, zanim zacznie się
  widowisko. Szanse (propozycja): 55/30/15%, pierwsza skrzynia w rundzie ma co najmniej dwie, trzy razy z rzędu pojedyncza się nie zdarzy, złota od olbrzyma ma zawsze trzy.
- **Śnieżynki (0.82.1, uwaga autora):** były słabo widoczne, więc są większe, mają ciemną obwódkę i kolorowe światło pod spodem (na ciemnych krainach jasne).
- **Rzucanie (0.82.1, uwaga autora):** ma dawać przyjemność. Pingwin obraca się do celu i zamachuje, śnieżka ma smugę, trafienie gwiazdkę i odrzut, bałwanek wylatuje w powietrze i robi puf,
  dźwięki tulasów układają się w gamę, serie 25, 50, 100 i 200 są ogłaszane, a co piąty rzut jest mocny i wybucha (`HugsRound.MIGHTY`).
- **Na co monety:** krainy (150–1000) i sześć stałych ulepszeń (`Catalog.HUGS_LANDS`, `HUGS_PARTS`).
- **Przyjaciel:** dowolny własny pingwin biegnie obok i rzuca; włącza go przycisk z plusem.

## Zagrody

Lodowa zatoka na start, potem śnieżny las z gorącym źródłem, plaża, wesołe miasteczko i baza na Księżycu.
Zagrodę można powiększać i ustawiać w niej zabawki, a każda zabawka odblokowuje nowe wygłupy.

### Pingwiny (wersja 0.7.0)

Ustalone z autorem: 22 nowe pingwiny według jego arkuszy, w tym Olek z telefonem i Ola z mopem. Rzadkości i popisowe numery
to propozycje.

| Rzadkość | Pingwiny |
| --- | --- |
| Na start | Kaniek, Cesarski, Czubek, Pisklak |
| Zwykły | Kropek, Smyk, Pulpet, Łatek, Kucharz, Śpioch, Zezik, Śmigiełko |
| Rzadki | Pompon, Aloha, Strażak, Nurek, Dinuś, Arbuzik, Bidonek |
| Epicki (0.31.0) | Kociorybka, Kacha, Waldek, Tofina |
| Legendarny (0.31.0) | Domka, Gocha |
| Rzadki (0.31.0) | Fijap, Banan, Mopsik |
| Epicki | Pirat, Kosmo, Ninja, Czarodziej, Bohater, Alchemik, Kyubi, Bogacz |
| Legendarny | Lodek, Tęczuś, Złotek, Lawek, Robot, Olek |
| **WYPINGWINISTY** | Król, Smokuś, Ola |

### Moce na zjeździe, skarb i zadania dnia (wersja 0.8.0)

Ustalone z autorem: płatne moce na zjeździe (magnes, turbo rozbijające przeszkody, przerębel z bezpiecznym płynięciem pod wodą),
skarb dnia i zadania dnia. Reszta to propozycje. Liczby są w `scripts/core/catalog.gd` (`POWERS`, `FINDS`, `TASKS`).

- **Moce:** pojawiają się na trasie dopiero po kupieniu, co 4–5 odcinków, a drogę do nich pokazują monety. Pięć gwiazdek, każda
  wydłuża działanie. Magnes 60–800 monet (6–17 s), rakieta 100–1000 (3,5–9 s), przerębel 150–1200 (5–13 s). Razem 6730 monet.
- Przeręble są rzadko (uwaga gracza): co najmniej 480 m od siebie, a po wyjściu z wody około 28 sekund bez następnej.
- Monety ze zjazdu zapisują się co 3 sekundy, więc nie przepadną nawet, gdy gra się zamknie.
- Popisowy numer pingwina można wywołać w opiece z bliska przyciskiem z gwiazdką (pomysł autora).
- **Skarb:** jeden dziennie, w tym samym miejscu przez cały dzień. Śnieg ściera się palcem. W skrzyni 25–45 monet i nowe
  znalezisko; gdy gracz ma już wszystkie 12, dostaje 60–100 monet.
- **Zadania:** dwa z opieki i jedno ze zjazdu, po 15–25 monet, a za komplet 40. Nic nie przepada na zawsze: nowe są codziennie, a za
  opuszczony dzień nie ma żadnej kary.

### Sklep i powiększanie (wersja 0.6.0)

Ustalone z autorem: jest sklep i powiększanie zagrody. Reszta to propozycje. Liczby są w `scripts/core/catalog.gd`.

- Zatoka rośnie dwa razy: polana z choinkami (250 monet, 11 pingwinów), gorące źródło (600 monet, 14 pingwinów).
- Zabawki: trampolina 100, radio 150, bańki 200, karuzela 350 (po pierwszym powiększeniu), armata 500 (po drugim).
- Każda stoi w stałym miejscu, żeby dziecko nie musiało niczego ustawiać. Pingwiny bawią się same, a stuknięcie od razu kogoś woła.
- Widok przesuwa się palcem lub strzałkami. Zakup to małe widowisko: ląd wynurza się z morza, zabawka spada z nieba.

### Śnieżne gwiazdki i nowe rzeczy w jajkach (wersja 0.10.0)

Młody zebrał wszystkie pingwiny w 5–10 minut, bo jajko nie dawało powtórek, a powtórki po zebraniu całości płaciły monetami.

- **Ustalone z autorem:** jajka nie drożeją. Szanse na 3, 4 i 5 gwiazdek są mniejsze. Powtórki ulepszają pingwina zamiast płacić.
  Bez złotych wersji, bo wszystkie wyglądałyby tak samo. W jajkach będą też ubranka, zwierzaki i ozdoby wyspy (pomysł młodego).
- **Gwiazdki** (`Catalog.SNOW`, powtórki: 1, 3 i 6). W grze to śnieżynki, żeby nie myliły się z żółtymi gwiazdkami rzadkości:
  1. własny obrazek zostawiany na śniegu (`scripts/world/tracks.gd`, rysuje `tools/ui/make_tracks.py`),
  2. wielki numer: pingwin rośnie, tryskają jego obrazki, a sąsiedzi się cieszą (`penguin.gd`, `_big_number()`),
  3. maluch, który chodzi za swoim pingwinem i powtarza jego numery (`scripts/world/mini.gd`).

### Rzeczy z jajek (wersja 0.11.0)

- **Ustalone z autorem:** ubranka, zwierzaki i ozdoby według jego obrazków (`docs/references/things_*.jpg`), razem 33 rzeczy.
- Rzecz jest w około co czwartym jajku, najpóźniej w szóstym z rzędu, każda tylko raz (`Catalog.THINGS`, `THING_ODDS`). Potem z jajek
  wychodzą już same pingwiny, dopóki nie dojdą nowe rzeczy (prompty 17a–17f).
- **Ubranka** nosi każdy pingwin, któremu pasują, i kilka naraz może mieć to samo. Po jednym na głowie, twarzy, szyi i plecach.
  Przebiera się w opiece z bliska, przycisk z cylindrem. Nowe ubranko ktoś zakłada od razu po otwarciu jajka.
- **Zwierzaki** mieszkają w zatoce wszystkie naraz i żyją po swojemu. **Ozdoby** same stają na stałych miejscach.

### Wielka wyspa (wersja 0.9.0)

Ustalone z autorem: około 20 powiększeń, coraz droższych, ta lista miejsc i ich wygląd (`docs/references/island*.jpg`).
Reszta to propozycje. Kolejność i ceny są w `scripts/core/catalog.gd` (`PLACES`, `BAY_PRICE`), plan wyspy w `assets/models/places/island.json`.

- Powiększenia 1 i 2 to polana z choinkami i gorące źródło. Od trzeciego każde to nowy kawałek lądu.
- **Kształt (decyzja autora):** wyspa ma wyglądać naturalnie, nie jak okrągłe placki na mostach. Każdy ląd ma własne cyple i zatoczki,
  dziewięć par jest zrośniętych śnieżnym przesmykiem (także z zatoką), resztę łączą mostki. Na cyplach stoją choinki i kamienie.
- 3. latarnia, 4. wrak, 5. wodospad, 6. lodowisko, 7. śniegowy zamek, 8. plac zabaw, 9. stacja polarna, 10. kolejka,
  11. diabelski młyn, 12. scena, 13. rybna knajpka, 14. port, 15. kryształowa jaskinia, 16. ciepła plaża, 17. wulkan,
  18. szkielet dinozaura, 19. rakieta, 20. pałac Króla.
- W każdym miejscu pingwiny robią coś, czego nie robią nigdzie indziej. Same się tam wybierają przez mosty, a stuknięcie
  w miejsce od razu kogoś woła.
- Ceny rosną od 800 do 3000 monet, wszystkie razem to około 31 tysięcy. Co drugie miejsce daje też dom kolejnemu pingwinowi.
- Przycisk z mapą: stuknięcie w obrazek przenosi w wybrane miejsce, a ramka pokazuje, co będzie następne i za ile.
- Miejsca poza ekranem nie są rysowane, a dalekie pingwiny odpoczywają, żeby telefon dał radę.

### Ostatni na krze (wersja 0.18.0)

Ustalone z autorem: widok zza pleców pingwina, zrzut na wyspę, kilka rodzajów broni do zbierania, gra w parze z przyjacielem, bez budowania,
płynnie na telefonie. Wygląd: `docs/references/floe_*.jpg`. Reszta to propozycje:

- Pingwina wybiera się z listy, tej samej we wszystkich grach (decyzja autora): stuknięcie w pingwina albo w album obok.
- Dziesięć par albo siedem trójek (do 0.29 sześć par). Przyjaciele to pingwiny z albumu gracza. Wszystkimi oprócz gracza steruje komputer.
- Wielorybi sterowiec leci nad wyspą, wielki przycisk wyskakuje. Nad ziemią otwiera się parasol, balony albo papierowe skrzydła.
- Dziewięć śmiesznych wyrzutni śniegu: Kociorybka (nazwę wymyślił szef), proca, śnieżkomat na korbkę, trąbka, słomka z lunetą, rybia bazuka, arbuzowy moździerz, suszarka, wędka
  z przyssawką. Kolory rzadkości jak w jajkach. W torbie mieszczą się dwie, lepsza sama zastępuje gorszą.
- Kakao leczy, buteleczka daje bańkę ochronną, kosz śnieżek to szybkie rzucanie. Wszystko działa od razu po podniesieniu.
- **Celowanie (decyzja autora, od 0.26.0):** domyślnie gracz celuje sam celownikiem na środku ekranu, z małą pomocą: przy przeciwniku widok zwalnia, lekko
  za nim idzie, a śnieżka dolatuje ostatni kawałek. Pełne automatyczne celowanie (jak do 0.25) jest tylko w opcjach, nie na ekranie gry. Tam też „bez pomocy”.
- **Trzy poziomy (młodemu było za łatwo), od 0.26.0:** łatwo, średnio, trudno; monety razy 1, 1,5 i 2. Na wyższych rywale celniej rzucają, chowają się,
  uskakują i atakują parami. Kto już grał, zaczyna od średniego. Próby komputera: wygrywa ok. 8 na 10, 1 na 3 i 1 na 5 meczów.
- **Poświata (pomysł autora, od 0.30.2):** przyjaciele świecą na niebiesko, przeciwnicy na czerwono, we wszystkich zabawach. Gracz nie świeci, a przez ściany nic nie widać.
- Obsypany pingwin zamienia się w kostkę lodu. Przyjaciel obok ją rozmraża, a bez pomocy kostka odlatuje na balonach.
- Zamiast burzy pęka kra, od brzegów do środka. Z wody pingwin sam wyskakuje na brzeg. Z góry zjeżdża się na brzuchu, meduzy podrzucają.
- Mecz trwa 2–3 minuty. Tuż po lądowaniu przeciwnicy dają graczowi chwilę spokoju, tym krótszą, im trudniejszy poziom.
- Monety: za miejsce drużyny od 25 do 90 i 5 za każdą kostkę lodu, razy poziom.

**Dopieszczanie, plan ustalony z autorem** (najpierw ta gra, potem pozostałe):

- Kolejność zatwierdzona przez autora: 1) drużyna na drużynę i każdy na każdego, 2) sklepik, 3) wielki boss, 4) większa wyspa i więcej par (życzenie młodego).
- **Punkt 1 gotowy (0.27.0).** Zabawę wybiera się po prawej: Wyspa, Drużyny, Każdy sam. Mapę na wielkich obrazkach.
  - Drużyny: 4 na 4 do 20 bałwanków, niebiescy to zawsze nasi (opaski na głowach i kółka pod nogami). Każdy sam: ośmiu do 10 bałwanków, start dookoła mapy.
  - Trafiony zamienia się w bałwanka, po 3 sekundach wraca cały i zdrowy i przez chwilę chroni go bańka. Nikt nie odpada i nie czeka.
  - Mecz trwa najwyżej 3 minuty, zwykle półtorej do dwóch. Przy remisie decyduje następny bałwanek.
  - Mapy z obrazków autora, obie połowy takie same: lodowy zamek (chodzenie po murach, zjeżdżalnie, most), piracki port (wejście na statek po trapie, pomosty),
    fabryka cukierków (gar, mostki z herbatników, taśmy niosące pingwina, sprężyste galaretki). Wyrzutnie i kakao odrastają, najlepsza zawsze w środku albo wysoko.
  - Monety: wygrana drużyna 60, przegrana 40, każdy sam 60 do 25, i 3 za bałwanka, razy poziom.
  - Próby komputera: łatwy wygrywa się prawie zawsze, średni ok. 3 na 4, trudny ok. 1 na 5.
- Zamiana broni (0.28.1, uwaga autora: nie było wiadomo, jak to zrobić): przy pełnych rękach gra o nic nie decyduje za gracza. Koło broni na śniegu pojawia się duży przycisk
  „ta za tę”, a stara broń zostaje na ziemi. Komputer nadal bierze to, co rzadsze. Lepszy egzemplarz tej samej broni wskakuje sam.
- Sklepik zaczyna się od lotni (zatwierdzone). **Gotowe (0.28.0):** trzy lotnie dla każdego, osiem za 80–350 monet (`Catalog.GLIDERS`). Nie dają żadnej przewagi, tylko cieszą oko: własny ruch, iskierki i dźwięk.
  Kupiona lotnia od razu się pokazuje. Rywale też na nich latają. Na małych mapach pingwiny szybują na start i po każdym bałwanku.
- **Wielki boss (zatwierdzony, wersja 0.29.0).** Ustalone: wszyscy razem na jednego olbrzyma. Wygląd: `docs/references/floe_boss*.jpg`. Jak to działa (propozycje, czekają na opinię szefa):
  - Król Bałwanów, wielki jak dom, i ośmiu pingwinów w jednej drużynie. Trafia się w świecące guziki i nos.
  - Trzy etapy: w lodowej zbroi, bez zbroi, coraz mniejszy. Na końcu jest malutki i chce się przytulić.
  - Psoty Króla zawsze widać wcześniej na śniegu: wielka śnieżka, fala do przeskoczenia, kichnięcie marchewką, mali pomocnicy z wiadrami.
  - Trafiony zamienia się w bałwanka i po 3 sekundach wraca, jak na małych mapach. Wielka armata na dwóch pingwinów robi największe bum.
  - Rozbity mały pomocnik to dodatkowe monety. Pomocnicy gracza trafiają słabiej, żeby liczył się gracz, ale wygrywają nawet, gdy on tylko patrzy.
  - Walka trwa ok. 1,5–3 minuty. Gdy zabraknie czasu, Król zasypia i też są monety, tylko mniej.
- **Większa wyspa i więcej par (zatwierdzone).** Pomiar zrobiony: 20 pingwinów naraz kosztuje ok. 1 ms na klatkę więcej i kilka procent więcej rysowania, więc się zmieszczą.
  Przycinał za to pękający lód (4 razy dłuższa klatka), poprawione w 0.29.1. **Gotowe (0.30.0), szef zaakceptował cały pomysł.** Wygląd: `docs/references/floe_{big_map,park,volcano,space,sledge}.jpg`.
  - Dziesięć par (20 pingwinów) zamiast sześciu. Mecz nadal trwa ok. 2 minut.
  - **Drużyny po trzy pingwiny (życzenie szefa):** siedem trójek, wybór dwoma obrazkami na górze ekranu, tylko na wyspie. Trójka odpada dopiero, gdy nikt w niej nie stoi.
  - Stara wyspa zostaje w środku, dochodzą trzy miejsca: wesołe miasteczko, wulkan z gejzerami, które wyrzucają pingwina w górę, i kosmiczna baza z rakietą.
  - Sanki ze śmigłem dla całej drużyny: dziesięć stoi na wyspie w żółtych kółkach. Kto siedzi, może rzucać. Jeżdżą też po wodzie, ale poza bezpiecznym lodem nadal robi się zimno.
  - Gejzery i krater podrzucają na 30–45 m i dalej leci się na lotni. Ciepłe źródła leczą. Rakieta startuje, zanim pęknie jej lód (tylko widowisko).
  - Lunapark: winda i kręta zjeżdżalnia w wieży, karuzela, która wozi pingwina, dmuchany zamek do skakania, diabelski młyn do oglądania.
  - **Kociorybka (nazwa i życzenie szefa):** jej małe kociorybki lekko skręcają do celu i miauczą. Od 0.30.1 wygląda jak na obrazku autora (`docs/references/floe_catfish.jpg`): strzela śnieżnymi kociakami, a za nimi zostają w powietrzu ślady łapek.
  - „Każdy sam” dostał obrazek z trzema osobnymi pingwinami, bo starego nie było widać (uwaga autora).
  - Próby komputera: średni wygrywa ok. 1 na 4, trudny ok. 1 na 5 meczów, trójkami trochę łatwiej.
- **Dalsze uatrakcyjnianie, propozycje (autor jeszcze nie wybrał; robimy po nowych pingwinach):**
  - Supermoc pingwina: jeden duży przycisk, ładuje się za trafienia, osiem rodzajów rozdzielonych między gatunki.
  - Niespodzianka w każdym meczu, zawsze inna: złota skrzynia z nieba, deszcz balonów, wielki mors, śnieżna zamieć.
  - Wieczorna wyspa: latarnie, zorza, światełka w lunaparku, przy których najlepiej widać poświatę.
  - Trzy obrazkowe zadania na mecz za monety, okrzyki i gwiazdki za serie trafień, taniec i puchar na podium.
  - Chowanie się w beczce albo pod śnieżną kupką.
- Dalsze rzeczy do kupienia (propozycje): kolory i ślady śnieżek, malowania wyrzutni, tańce po wygranej, sterowce. *Bez ulepszeń siły: gra znów byłaby za łatwa.*

**Przyjemność z ruchu i rzucania (0.33.0, prośba autora; wszystko z bardzo satysfakcjonującymi dźwiękami):**

- **Ślizg na brzuszku** na przycisk: ok. 1 s i 9 m, z górki dłużej, potem krótki odpoczynek. Wciśnięty w powietrzu liczy się przy lądowaniu, skok ze ślizgu leci daleko.
  Na brzuszku pingwin jest niższy, więc trudniej go trafić. Komputer też się ślizga (uniki i długie proste).
- Bieg sam przyspiesza o 18%, dopóki się biegnie i nie rzuca. Pingwin pochyla się w zakrętach i ugina po skoku.
- Każda wyrzutnia ma swój odrzut, dudnienie i drgnięcie telefonu. Odrzut nie rusza celownika.
- Dźwięk trafienia jest tym wyższy, im bliżej kostki. Śnieg na pingwinie pokazuje to samo bez czytania.
- Finał: ok. 0,3 s zwolnienia (dłużej przy wygranej), kostka albo bałwanek podskakuje, a z niego lecą monety, dokładnie tyle, ile jest wart.

**Kręgle, kostki, głowa i serie (0.34.0):**

- **Kręgle:** kto wjedzie w przeciwnika na brzuszku, wyrzuca go w fikołka (ok. 1 s nic nie robi) i dokłada mu trochę śniegu. Ślizg jedzie dalej, więc można przewrócić kilku.
  Gracza nikt nigdy nie przewraca ani nie popycha, przyjaciół się nie potrąca.
- **Kopnięta kostka** (tylko gracz kopie) jedzie ok. 1,7 s, odbija się od ścian, przewraca przeciwników i przekazuje pęd następnej kostce.
- **Głowa:** trafienie jest 1,5 raza mocniejsze (tylko u gracza). Z małą pomocą celownik robi się złoty i kulka sama leci w głowę. Król i pomocnicy nie mają tej premii.
- **Serie:** kolejny pokonany w ciągu 9 s: „Podwójnie!”, „Potrójnie!”, „Super seria!”. Bez dodatkowych monet, sam pokaz.

**Okno przed meczem (0.35.0, prośba autora: było chaotyczne):**

- Na środku pingwiny, każdy na tabliczce ze swoim imieniem. Stuknięcie w pingwina albo tabliczkę otwiera listę.
- Na dole trzy rzeczy: w co gramy (otwiera okno z czterema dużymi obrazkami), jak trudno (każde stuknięcie to następny poziom) i start.
- Trzeci pingwin na Wyspie: cień z plusem dodaje, minus odsyła do domu. W innych trybach tego nie widać.
- Szlak i zadania razem na górze, szafa po lewej. Nowe rzeczy mają trafiać do okien za tymi przyciskami, nie na ten ekran.
- Decyzja autora: na razie nie dodajemy do tego trybu nic nowego.

**Śnieżny Szlak (0.32.0; niespodzianki, pieczątki i supermoce odłożone do zamrażarki):**

- Obrazkowa mapa ze ścieżką kamieni. Po każdym meczu pingwin idzie do przodu, także po przegranej; wygrana i zadania dają więcej kroków.
- Co 1-2 mecze mała nagroda (monety, smuga za śnieżkami), co kilka duża: taniec na podium, okrzyk, lotnia, przebranie wyrzutni. Na końcu krainy skarb i brama do następnej.
- Obok: trzy zadania obrazkowe, pieczątki pingwinów za wygrane, supermoce, niespodzianka w każdym meczu.
- Nic nie przepada, nie ma kar za dzień bez grania i nie da się kupić siły.
- Zrobione: 4 krainy po 20 kamieni, nagrody `Catalog.TRAIL`, na końcu krainy lotnia (sowa, karuzela, ognisty ptak, spodek). Kroki za mecz: 1 zawsze,
  +1 za wygraną, +1 za każde zadanie (0.41.1: autor chciał wolniejszego marszu, więc odpadły kroki za 8 trafień i za miejsce w trójce). Po 80 kamieniach szlak zaczyna się od nowa.
- Trzy zadania: dwa do zrobienia w każdym trybie, jedno na wyspie; licznik zostaje na następny mecz. Gdy zadaniem jest Kociorybka, daje ją pierwsza skrzynia.
- Szafa: lotnie, wygląd wyrzutni, smugi, tańce i okrzyki. Wygląd niczego nie wzmacnia.
- **Szlak bez końca (0.41.0, zatwierdzone przez autora):** po 80 kamieniach zaczyna się nowe okrążenie w innej porze: noc z zorzą, zachód słońca, zamieć, tęcza,
  fajerwerki, potem od początku (`Trail.TIMES`). Medal nad pingwinem pokazuje numer. Co czwarty kamień prezent, a w skrzyniach okrążeń 2–6 dwadzieścia nowych rzeczy
  (`Catalog.TRAIL_MORE`); dalej są monety. Kto minął skrzynię, gdy były w niej same monety, dostaje jej rzecz przy następnej wizycie.
- Nowe lotnie i wyrzutnie to znane modele w innych kolorach (`FloeDye`), nadal nic nie wzmacniają.
- Szlak, zadania i tańce są w grze. Na skarb na końcu szlaku czekamy na pomysł „szefa”.

### Piłka nożna (wersja 0.19.0)

Ustalone z autorem: zwariowany mecz z superstrzałami, a nie symulacja. Szef nie ma jeszcze ulubionych drużyn, więc są niebiescy (nasi) i czerwoni.
Wygląd: `docs/references/football_*.jpg`. Reszta to propozycje:

- 3 na 3, bez fauli i autów: piłka odbija się od band. W bramkach stoją mors, niedźwiedź polarny albo ośmiornica i pilnują się sami.
- Drużynę wybiera się z listy pingwinów. Gracz zawsze steruje tym, który ma piłkę albo jest najbliżej niej.
- Gałka i jeden duży guzik: przy piłce strzał, bez piłki wślizg. Mniejszy guzik podaje do kolegi.
- Złoty pierścień wokół guzika rośnie za podania, strzały i odebrane piłki. Pełny to superstrzał: jeden z ośmiu, a dziewiątka z 0.31.0 ma całkiem własne (`FootballBall.THINGS`: leci rzecz z jej ataku w bitwie).
- Pingwina gracza nikt nie przewróci ani nie zamrozi (szefa złościło popychanie w wyścigu).
- Prezenty: szybkie buty, śliskie ryby, wielka piłka, mróz dla rywali.
- Mecz trwa 100 sekund. Przy remisie gra się do złotego gola, a po pół minuty bramkarze zasypiają.
- Stadiony: śnieżny i zorza za darmo, cukierkowy (150) i piracki (200) za monety. W dwóch ostatnich są odbijacze i przyspieszacze.
- Monety: 70 za wygraną, 35 za przegraną, 5 za gola (najwyżej za 6). Trzy wygrane to puchar i 120 monet. Przegrana niczego nie zabiera.
- Rywale słabną po przegranej gracza i mocnieją po wygranej.

### Wyścigi samochodzików (wersja 0.20.0)

Ustalenia autora: gokarty z mocami zbieranymi na trasie (pomysł szefa); trasy mają być szerokie, żeby nie złościła ciasnota; przycisk gazu, żeby gra
różniła się od jazdy na brzuszku (na próbę). Wygląd: `docs/references/kart_*.jpg`. Reszta to propozycje:

- Lewy kciuk kręci kierownicą, prawy trzyma pedał. Kciuk na guziku mocy też trzyma gaz, a przejechanie z pedału na guzik odpala moc. Przełącznik „Gaz sam”
  na ekranie wyboru zdejmuje pedał.
- Kto wciśnie gaz tuż przed zielonym światłem, dostaje szybki start.
- **Nowy model jazdy (0.36.0, prośba autora):** auto jedzie tylko tam, gdzie skręci gracz, i jest o 29% szybsze (24,5 m/s). Pomoc w zakrętach jest w opcjach, domyślnie wyłączona.
- **Drift na życzenie:** guzik obok pedału. Auto ślizga się bokiem, iskry rosną: niebieskie (0,4 s), złote (1,1 s), różowe (2,2 s), a po puszczeniu guzika jest odrzut.
  Od 0.37.0 drift jest łagodny jak nasze zakręty (uwaga autora: był za ostry i nie było widać iskier). Z kciukiem na środku auto jedzie po łuku ok. 38 m, a kierownicą
  w drugą stronę można je wyprostować. Sprawdza to `tools/kart/drift_balance.gd`.
- Ten sam guzik w powietrzu robi trik (fikołek, bączek albo beczka) i daje turbo po lądowaniu. Można nacisnąć chwilę za wcześnie. Guzik sam miga, dopóki gracz go nie odkryje.
- Jazda tuż za rywalem przez sekundę wystrzeliwuje do przodu. Mocny skręt bez driftu trochę zwalnia, banda tym bardziej, im prościej się w nią wjedzie.
- Ośmiu zawodników (od 0.37.0), dwa okrążenia, około minuty. Droga ma 14–17 m szerokości, a najciaśniejszy zakręt promień 13 m. Banda tylko trochę zwalnia.
- Nikt nie spycha gracza. Cudza moc przeszkadza mu najwyżej ułamek sekundy (chmura trochę dłużej), potem przez pięć sekund jest bezpieczny.
- Osiem mocy: papryczka, bańka, śnieżka, rybka w kałuży, magnes, chmura, tęcza, pingwin-balon. Ostatni dostaje szybkie, pierwszy spokojne.
- Bez mocy guzik trąbi, a jadący tuż przed graczem ustępuje. Pojazdy mają różne klaksony, ale jeżdżą tak samo, więc można brać ulubiony.
- **Dwanaście tras (0.37.0), po trzy w klimacie:** miasteczko, wioska, góra; dywan, pokój, biurko; wodospad, kości, wulkan; księżyc, tęcza, stacja. Miasteczko i pokój
  za darmo, reszta po 60–200 monet. Wybiera się je z okna z obrazkami. Wygląd: `docs/references/kart_tracks_*.jpg`.
- **Skrót na każdej trasie:** osobna, węższa droga z bramą przy rozwidleniu. Oszczędza 1–3 sekundy i na wejściu daje małe turbo. Nie da się wypaść ani zabłądzić.
- **Ruszające się przeszkody:** kula, pług i jajko jadą drogą, robot, triceratops i asteroida chodzą w poprzek, ciuchcia przejeżdża (najpierw dzwoni i miga). Zderzenie tylko
  na chwilę zwalnia, z mocą wysyła się przeszkodę w powietrze. Światło ufo pomaga: daje turbo.
- **Ostatnie kółko:** nowe pasy turbo, szybsza muzyka i niespodzianka świata (zorza, balony, wulkan, meteory).
- Pojazdy: dwa za darmo, reszta po 60–300 monet.
- Monety za miejsca: 60/50/42/36/32/29/27/25 i te zebrane z drogi. Rywale trzymają się blisko i dopasowują poziom.

**Dopieszczanie samochodzików (w planie). Ustalenia autora:**

- Tryb kariery wyścigowej z osobną walutą na ulepszanie osiągów aut.
- Szybciej: „szef” mówi, że jeździ się za wolno.
- Nowy model jazdy: teraz każdy skręt robi drift, a auto skręca samo i nie czuć, że się je prowadzi.
- W każdym klimacie kilka różnych tras, trochę bardziej skomplikowanych.
- Przyjemność z jazdy: smugi prędkości, przechyły, drżenie telefonu, rosnące iskry driftu, triki w powietrzu, jazda w wietrze za rywalem.
- Żywsze trasy: skróty i rozwidlenia, ruszające się przeszkody, zmiana trasy na ostatnim kółku, więcej rywali.
- Warsztat z wyglądem auta (koła, kolory, naklejki, spoilery, dym). Bez osobnych supermocy aut.
- Powody, by wracać: puchary na półce, bitwa z balonikami, wyścig z własnym duchem, nowe krainy.

- Kolejność (zatwierdzona): 1) jazda i prędkość (jest w 0.36.0), 2) żywsze trasy (są w 0.37.0), 3) kariera (jest w 0.38.0), 4) warsztat i duch (są w 0.39.0), baloniki (są w 0.40.0), 5) nowe krainy.
- Ulepszenia są wspólne dla wszystkich aut: silnik, start, opony, turbo.
- Waluta to złote śrubki, także trochę za przegraną. Rywale rosną z pucharami, a nie z ulepszeniami gracza.

**Kariera samochodzików (wersja 0.38.0).** Mapa to obrazek autora (`docs/references/kart_career_map.jpg`), mistrzowie: `kart_champions.jpg`, ikonki: `kart_career_icons.jpg`.
Szczegóły to propozycje:

- 16 przystanków: w każdej krainie trzy trasy i wyścig z mistrzem, na końcu złota arena z całą czwórką. Trasy w karierze są za darmo, a zaliczone zostają otwarte.
- Zwykły przystanek: miejsce 1–3 (tyle gwiazdek: 3, 2, 1). Mistrz: wystarczy dojechać przed nim. Arena: przed całą czwórką.
- Za mistrza puchar na mapę i jego auto (nie da się go kupić). Za arenę złoty puchar, a potem kolejny sezon z szybszymi rywalami; auta, puchary i części zostają.
- Po każdej przegranej na tym samym przystanku rywale łagodnieją, więc zawsze da się przejść dalej.
- Warsztat: 4 części po 5 stopni, działają w każdym aucie i w każdym wyścigu, także zwykłym. Śrubki: za miejsce, za puchar i sześć na każdej trasie.
- Zwykłe wyścigi, bitwa i cała reszta zostają osobno: kariera jest za jednym przyciskiem.

**Kariera bez końca (wersja 0.42.0, plan zatwierdzony przez autora).** Sezon 1 jest taki jak był. Od drugiego każdy sezon miesza przystanki (tak samo u każdego, z numeru sezonu):

- Trasy z krainy w innej kolejności, część pod prąd, część nocą albo o zachodzie słońca. Dwa przystanki od razu pokazują nowość: pierwszy jest pod prąd, drugi nocą.
- W dwóch krainach bitwa z balonikami (przechodzą miejsca 1–3, każdy przebity balonik to śrubka, najwyżej sześć), w dwóch pozostałych pojedynek sam na sam z mistrzem. Znaczki na mapie mówią wszystko bez czytania.
- Za każdy złoty puchar rzecz do warsztatu, której nie da się kupić (12 sezonów, potem 400 monet), a za pierwszy także odznaka z liczbą pucharów. Kto zdobył puchary wcześniej, dostaje zaległe nagrody.
- Rywale przyspieszają tylko do piątego sezonu, a po przegranej łagodnieją jak dotąd. Gdy wszystkie części są gotowe, 10 śrubek wymienia się na 60 monet.

**Druga mapa kariery (wersja 0.47.0, pomysł zatwierdzony przez autora).** Obrazki: `docs/references/kart_career_map_2.jpg`, `kart_champions_2.jpg`. Szczegóły to propozycje:

- Mapa leży obok pierwszej i jest otwarta od razu: przełącza je mały obrazek na dole. 13 przystanków: cukierki, morze i zamek (po trzy trasy i mistrz), na końcu złota arena z całą trójką.
- Mistrzowie: Babeczka (auto Torcik), Bulbul (Muszla) i Hrabia (Dynia). Jak dotąd za wyprzedzenie mistrza jest jego auto i puchar.
- Śrubki, części, złote puchary i nagrody z sezonów są wspólne dla obu map. Każda mapa ma swoje gwiazdki i swój numer sezonu.
- Rywale na drugiej mapie patrzą też na ulepszenia auta: jest dobra i na początek, i dla kogoś, kto ma już wszystko.
- W kolejnych sezonach są tu jazdy pod prąd, noce, pojedynki i (od 0.48.0) bitwy z balonikami na arenach tych krain: w jednym sezonie w dwóch krainach, w następnym w trzeciej.

**Drugie drogi (wersja 0.43.0, pomysł autora).** Ustalone: na każdej trasie kilka alternatywnych przejazdów, które nie skracają drogi, tylko zajmują tyle samo czasu, żeby każda trasa była bardzo ekscytująca. Skróty zostają. Tak to działa:

- Dwa rozwidlenia na trasie obok skrótu (na „Dino” jedno, bo na drugie nie ma miejsca). Każda droga ma swój charakter: jedna to górki, triki i monety, druga zakręty do driftu i kostki z mocami. Przed rozwidleniem dwa obrazkowe znaki.
- Równy czas ustawiamy długością dróg i drobną zmianą prędkości na nich, a sprawdzamy przejazdami komputera (w obie strony, różnica do 0,65 s). Rywale dzielą się na obie drogi.
- Osiem rodzajów dróg z obrazka `docs/references/kart_ways.jpg`: skok pod chorągiewkami, lodowa jaskinia, tuba z kulek, grające cymbałki, pień, wiszący mostek, świecące obręcze i szklana droga.
- Na ostatnim kółku na każdej drugiej drodze zapala się dodatkowy pas przyspieszenia. Propozycja na później: jeszcze jedna droga, otwierana tylko na ostatnim kółku.
- Kolejność nowych krain (autor zaczął od cukierkowej): cukierkowa (jest w 0.44.0), podwodna (jest w 0.45.0), wesoły zamek z duszkami (jest w 0.46.0). Od razu budujemy je z rozwidleniami.
- Podwodna kraina: Kolorowa Rafa (150 monet), Zatopiony Statek (180), Podwodny Zamek (200). Przeszkody: krab (chodzi bokiem i kłapie szczypcami), ryba najeżka (nadyma się i kurczy), ośmiornica.
- Wesoły zamek z duszkami: Dyniowy Ogród (150 monet; drugie drogi: przez wydrążone dynie i przez labirynt, skrót: most nad stawem), Zamkowe Komnaty (200; biblioteka z latającymi książkami i długi stół,
  skrót: czerwony dywan), Zamkowe Wieże (250; środek zegara i świecący most duszków, skrót: most zwodzony). Przeszkody: duszek z muszką, biegnąca dynia, pingwin-rycerz. Wszystko się śmieje, nic nie straszy.
- Cukierkowa kraina: Mleczne Jezioro (120 monet), Czekoladowa Fontanna (150), Urodzinowy Tort (180). Przeszkody: pączek, piernikowy ludek i galaretka. Prompty: `docs/PROMPTY.md`, część 38.

**Warsztat z wyglądem i duch (wersja 0.39.0), bitwa z balonikami (wersja 0.40.0).** Plan zatwierdzony przez autora. Obrazki: `docs/references/kart_{workshop,wheels,spoilers,stickers,balloons,arenas}.jpg`,
prompty: `docs/PROMPTY.md`, część 37.

- Wygląd: koła, kolor, naklejka, spoiler i dym. Kupuje się za monety, a śrubki zostają na osiągi. Każdą rzecz można założyć na każde auto.
  Stuknięcie tylko przymierza, kupuje duży przycisk z ceną. Każde auto pamięta swój wygląd. Dwaj rywale w wyścigu też jadą przebrani, żeby było widać, co można mieć.
- Baloniki: każdy ma trzy. Trafienie przebija jeden i daje punkt. Kto straci wszystkie, dostaje nowe i jedzie dalej, więc nikt nie odpada. Wygrywa najwięcej punktów po około 90 sekundach.
- Areny krain z drugiej mapy (wersja 0.48.0, obrazki `docs/references/kart_arena_{candy,sea,castle}.jpg`): karuzela z żelkami, wieloryb z fontanną bąbelków i kocioł z duszkami. Na środku zawsze coś się rusza, a skocznie, tunel i mostek stoją tak samo daleko od siebie, więc żadna arena nie jest trudniejsza. Siedem aren wybiera się w jednym oknie z dużymi obrazkami.
- Każdy sam albo dwie drużyny. Balony swoich są niebieskie, rywali czerwone.
- Duch: na każdej trasie jedzie półprzezroczyste auto z najlepszego przejazdu gracza, włączane i wyłączane przez gracza.

### Piracki galeon (wersja 0.21.0, etap 1: morze)

Ustalenia autora: gracz prowadzi statek z wybraną wcześniej załogą z naszych pingwinów; woda ma ładnie falować; inne okręty można zaatakować, za wygraną
jest złoto, a po bitwie podaje się dłoń; otwarta przygoda z mapą, znacznikami skarbów i zadaniami pobocznymi, bez końca; można puścić ster, zwiedzać statek
i wychodzić na ląd (ląd w etapie 2). Wygląd: `docs/references/sea_*.jpg`. Reszta to propozycje:

- Gracz tylko steruje i strzela śnieżkami. Załoga pracuje sama, a każdy gatunek jest w czymś dobry (szybciej ładuje, szybciej płynie, więcej wytrzyma).
- Nikt nie atakuje pierwszy. Bitwę zaczyna strzał gracza, a kończy ją odpłynięcie. Przegrana nic nie kosztuje: jest uścisk dłoni i statek znów jest czysty.
- Sześć dużych okrętów: mewy 30 monet, kraby 40, morsy 55, misie 65, lisy 80, ośmiornica 180, oraz trzy rodzaje małych łódek (6–10 monet) na jeden czy dwa strzały. Większy statek gracza spotyka
  wytrzymalszych rywali, a po wygranych starają się bardziej.
- Zawsze czekają trzy skarby i dwa zadania (rozbitek albo paczka), po każdym pojawia się nowy. Butelka z listem pokazuje bogaty skarb.
- Mewa leci przodem do wybranego znaku. Kiedy gracz jest na pokładzie, statek prowadzi pomocnik i sam omija wyspy.
- Cztery krainy: słoneczna, lodowa, zachód słońca i noc. Na pokładzie: bocianie gniazdo i wędka (3 monety za rybę).
- Statki: łódka za darmo, żaglówka 200, galeon 500, złoty okręt 1200. Większy ma więcej załogi i armat.
- Podróż zapisuje się na bieżąco: miejsce, skarby i zadania.

### Piracki galeon na lądzie (wersja 0.22.0, etap 2)

**Ustalone z autorem:** można zejść ze statku i zwiedzać wyspy. Reszta to propozycje:

- Przy pomoście każdej z 12 wysp świeci przycisk z pomostem. Schodzi kapitan i dwoje z załogi, świat na morzu wtedy czeka.
- Lewy kciuk chodzi, palec po ekranie obraca kamerę, jeden duży przycisk robi to, co w danym miejscu można. Czerwone kropki prowadzą do celu.
- **Skarb:** trzy kopnięcia łopatą i skrzynia (50 monet). Zawsze czekają dwa, najpierw tam, gdzie brakuje gwiazdki. Do tego małe kopczyki (8 monet).
- **Zguby:** jeden pingwin na raz szuka trzech rzeczy (pisklaki, rybki, muszle, klejnoty, misie; 40 monet). Pisklaki idą za kapitanem.
- **Zabawy:** 2–4 na wyspie (10 monet za pierwszą zabawę przy każdym wejściu na wyspę). Nie da się przegrać ani spaść do wody.
- **Gwiazdki wyspy:** skarb, pomoc, zabawa. Komplet to 100 monet raz na wyspę; gwiazdki widać na mapie.
- Monety leżą na ścieżkach i wracają po dwóch minutach. Przycisk ze statkiem sam prowadzi z powrotem na pokład.
- Statek i załogę zmienia się w porcie, w stoczni.

### Piracki galeon pod pokładem (wersja 0.23.0, etap 3)

**Ustalone z autorem:** można zwiedzać wnętrze statku (`docs/references/sea_rooms.jpg`). Reszta to propozycje:

- Klapa z drabiną na pokładzie każdego statku. Wnętrze widać z boku, jak domek dla lalek. Statek płynie wtedy sam, a świat za oknami się rusza.
- Pokoje zależą od statku: łódka ma ładownię, żaglówka także kuchnię i pokój załogi, galeon i złoty okręt jeszcze kajutę kapitana.
- **Kajuta:** globus wybiera cel podróży, stół otwiera mapę, w łóżku kapitan drzemie.
- **Kuchnia:** cztery warzywa do garnka i zupa mocy: przez 2,5 minuty statek jest szybszy i szybciej strzela.
- **Pokój załogi:** hamak, pozytywka (wszyscy tańczą), gra w kostkę z kolegą (gracz wygrywa częściej).
- **Ładownia:** góra złota rośnie z każdym skarbem, a w jednej z trzech beczek chowa się pisklę.
- Każda zabawa daje 5 monet raz na rejs. Pod pokład nie da się zejść w czasie bitwy.

### Piracki galeon: dopieszczanie (od wersji 0.83.0)

**Ustalone z autorem:** co jakiś czas sztorm z bardzo wysokimi falami, więcej modeli okrętów, dużo większe żagle i nowa zawartość. Kolejność: 1) żagle, sztormy
i mocniejsze bitwy, 2) nowe okręty i stocznia, 3) Kraken, 4) piracka sława bez końca i morskie niespodzianki.

**Zrobione w 0.83.0 (szczegóły to propozycje):**

- Żagle wszystkich statków są prawie dwa razy szersze i wyższe, falują i przepuszczają słońce. Kamera stoi trochę dalej.
- Sztorm nadchodzi po minucie rejsu, potem co 3–5 minut, i trwa minutę. Najpierw widać na horyzoncie ciemną chmurę i znaczek na mapie. Kto ją ominie, ma spokój.
- Fale mają do kilkunastu metrów od dołka do czubka. Pod górę statek prawie nie zwalnia, z góry pędzi, a z czubka leci i robi wielki plusk (2 monety).
- Na falach leżą monety i skrzynki. Na koniec jest tęcza i 60 monet. Sztorm niczego nie zabiera, a przy wyspach woda zostaje spokojna.

**Mocniejsze bitwy (0.84.0). Ustalone z autorem:** młody ma się poczuć jak w wielkiej pirackiej przygodzie i mieć dużo do roboty, bo najbardziej cieszy się,
gdy może robić, co chce. **Szczegóły to propozycje:**

- Pięć rodzajów strzałów, wszystkie za darmo i bez końca, zmieniane jednym przyciskiem: kule z całej burty, potrójne, wielka kula (rozbujany i odepchnięty statek),
  fajerwerki (same lecą za wrogiem) i bańka (statek wisi 5 sekund nad wodą i nie strzela, potem spada z pluskiem). Mocniejszy strzał dłużej się ładuje.
- Można strzelać zawsze i do wszystkiego: bez wroga jest salut na obie burty, beczki i skrzynki dają monety, a z palmy coś spada.
- Przy armacie na pokładzie celuje się palcem: czerwony pierścień pokazuje, gdzie spadną kule. Kapitana też można wystrzelić. Chlupnie do wody i wróci na linie. Z bocianiego gniazda się skacze.
- Abordaż: w bitwie obok większego statku świeci się kapitan z mieczem. Z bliska leci się na linie, z daleka z armaty, z dwoma kolegami. Załoga wroga po dwóch trafieniach
  wpada do wody w kółku do pływania, kilku wraca. Na końcu kapitan, skrzynia i flaga, która potem wisi na naszej rufie (sześć do zebrania). Trafiony gracz tylko siada na chwilę,
  a wrócić na swój statek można w każdym momencie.
- Beczki z fajerwerkami wybuchają od strzału i od siebie nawzajem. Statek gracza tylko śmiesznie podskakuje. Można też stuknąć wroga dziobem.
- Pokonany statek siedzi pod górą śniegu z białą flagą, a po podaniu dłoni płynie z nami około czterech minut i strzela do następnego wroga (najwyżej dwa naraz).
- Nikt nie atakuje pierwszy, a przegrana nic nie kosztuje. Tak jak dotąd.

**Nowe okręty i stocznia (0.85.0). Ustalone z autorem:** więcej modeli okrętów, stocznia z ulepszeniami i wyglądem. **Szczegóły to propozycje:**

- Cztery nowe statki gracza, każdy potrafi coś swojego: smocza łódź (800 monet) pływa szybko i mocno uderza dziobem, parowca (1600) nie zwalniają fale sztormu, lodołamacz (2200) ma twardy kadłub
  i przebija góry lodowe na wylot (15 monet, góra odrasta po dwóch minutach), latający statek (3500) pod żaglami unosi się nad morzem, przelatuje nad wyspami i innymi statkami,
  a na kotwicy i przed abordażem siada na wodzie.
- Sześć nowych statków do spotkania z własnymi załogami i flagami (razem dwanaście flag do zebrania): duchy, myszy na torcie, żaby na żółwiu z fortem, hipcie w wannie, szopy w dyni i krety w okręcie podwodnym.
  Duchy co jakiś czas znikają, a rekin nurkuje. Po chwili wracają z drugiej strony. Jak dotąd nikt nie atakuje pierwszy.
- Stocznia (młotek przy wyborze statku): trzy ulepszenia po pięć gwiazdek, wspólne dla wszystkich statków (żagle = prędkość, armaty = szybsze ładowanie, kadłub = więcej śniegu się zmieści),
  oraz wygląd: 10 żagli, 5 figur na dziób, 5 flag i 10 farb. Stuknięcie przymierza, kupiona rzecz pasuje na każdy statek, a każdy statek pamięta swój strój. Statki na parę nie mają żagli.

**Kraken (0.86.0).** Śpi w jednym z sześciu miejsc (na mapie ikonka ośmiornicy, z daleka widać machającą mackę i bąbelki) i budzi się, gdy podpłyniemy bliżej
niż 46 m. Robi się burza, ale nikt nic nie traci: kto odpłynie, ma spokój. Trzy rundy po 4, 6 i 8 macek. Śnieżki zasypują macki (trafiona w porę
przerywa plaśnięcie), a gdy wszystkie leżą, Kraken ma zawroty głowy i jego głowa liczy się podwójnie. Psoty: plaśnięcie w czerwony pas, atrament
(fioletowe plamy na brzegach ekranu na 2,6 s), okrągła fala, na której statek podskakuje, i wyrzucane beczki. Całkiem biały statek Kraken podnosi, kręci nim
i odkłada czysty. Koniec: osiem piątek wzdłuż burty (stuknięciem albo same), tęcza, 300 monet za pierwszy raz, potem 150. Nagrody na zawsze: szósty
rodzaj strzału „macka Krakena” i figura na dziób. Po 200 s Kraken śpi już w następnym miejscu. Walka trwa ok. 60–85 s nawet u kogoś, kto strzela rzadko.

**Piracka sława i niespodzianki (0.87.0).** Pomysł mój, zatwierdzony przez autora („piracka sława i morskie niespodzianki”); liczby to moje propozycje.

- Za wszystko, co fajne na morzu, są gwiazdki sławy (1–8): bitwa, także przegrana, abordaż, skarb, zlecenie, wieloryb, sztorm, ryba, gwiazdka wyspy, Kraken i niespodzianki. Gwiazdek nigdy nie ubywa.
- Medal ma numer, który rośnie bez końca: drewniana kotwica, miedziana lina (3), srebrny ster (6), złoty statek (10), korona (15). Pierwszy awans jest po 5 gwiazdkach, później potrzeba najwyżej 31.
- Medal daje monety (60–300) albo bąbelki za statkiem (12 rodzajów, ostatni przy medalu 25). Wybiera się je w oknie medalu przed rejsem. Awans pokazuje się, gdy nic innego się nie dzieje.
- Niespodzianki przypływają co około minutę, po jednej, nigdy w bitwie, sztormie ani przy Krakenie. Niebieska strzałka pokazuje, gdzie są. Można je minąć, nic się nie traci.
- **Delfiny:** dziewięć kół z bąbelków, każde następne pojawia się przed dziobem, więc zgubić się nie da. Statek płynie szybciej, na końcu wspólny skok.
- **Tęcza:** wjazd z obu stron, statek sam jedzie górą i zbiera monety.
- **Wir:** karuzela coraz szybciej, chlup pod wodę i wystrzał w niebo, lądowanie na otwartej wodzie.

**Dalej:** galeon dopieszczony. Teraz kolej na nową grę (na zmianę).

### Fabryka wynalazków

**Ustalone z autorem:** pingwiny budują śmieszne wyrzutnie zamiast prawdziwej broni (pomysł młodego po pingwiniemu). Jedna fabryka na stałe,
bez krótkich plansz-zagadek: można w niej siedzieć, ile się chce, budować wszystko w jednym miejscu i odbierać zamówienia.
Muszą być taśmociągi i ramiona przenoszące towary. Zasady odchudzone do minimum. Gotowe wynalazki testuje się na poligonie.
Reszta to propozycje, tak jak są w grze od 0.24.0:

- Jedna zasada: **taśma zawozi, ramię wyciąga**. Pociągnięcie palcem od maszyny do maszyny samo stawia ramię i taśmę, w poprzek innej taśmy robi się mostek.
- Bez prądu, paliwa, psucia i wrogów. Taśmy są za darmo, a zburzenie czegoś oddaje wszystkie monety, więc nie da się nic zepsuć.
- **Podpowiedzi (uwaga autora: „brakowało mi, co do czego potrzebuje”), od 0.24.1:** po prawej stoi lista maszyn do wybranego zamówienia
  (plus = brakuje, strzałka = stoi, ale nic nie wywozi towaru, ptaszek = działa). Stuknięcie w plus bierze maszynę do ręki. Nad maszyną dymek pokazuje, co przychodzi, a czego brak.
  Na karcie maszyny widać, co z niej wychodzi. Stuknięta maszyna dostaje własną wskazówkę. Taśmę można ciągnąć prosto z maszyny, bez wybierania karty.
- **Rozdzielacz (3 gwiazdki) i tunel (4 gwiazdki) przychodzą z pierwszym wynalazkiem** (decyzja autora). Tunel ma do sześciu pól, przechodzi też pod maszynami.
- Surowiec → część → wynalazek (śnieg → śnieżka; śnieżka + rura + sprężyna → śnieżkomat). Wszystkie przepisy: `factory_book.gd`.
- Do trzech klientów naraz (ciężarówka, sanie, łódka), bez limitu czasu. Za zamówienie monety i gwiazdka; gwiazdki odblokowują maszyny, wynalazki i hale.
  Pierwszych pięć zamówień jest zawsze takich samych i dobrze płatnych. Później zamówienie daje najwyżej 16 monet, bo fabryka pracuje sama,
  a inne gry mają się dalej opłacać.
- Na start stoi linia rybki → puszki z brakującym kawałkiem taśmy. Skrzydełko pokazuje następny krok (na początku samo, później po stuknięciu w żarówkę).
- Fabryka pracuje, gdy gracz strzela na poligonie. Po powrocie do gry część towarów czeka w składzie, z limitem.
- Kamera patrzy prawie na wprost, a nie z rogu jak na obrazku: kratki są wtedy proste i łatwiej trafić palcem.

### Pingwinie stado

**Ustalone z autorem:** bieg po prostej drodze, a wejście w bramkę (+10, x2, -10 i podobne) zmienia liczbę pingwinów. Jeden bieg trwa dłużej niż minutę, ale nie trzy: pierwsza wersja była dla młodego za długa, więc od 0.25.1 jest o połowę krótsza.
Reszta to propozycje, tak jak są w grze od 0.25.0:

- Jeden palec przesuwa stado w lewo i w prawo, pingwiny biegną same. Bieg z finałem trwa ok. półtorej minuty i prowadzi przez cztery krainy (lód, cukierki, plaża, noc), za każdym razem zaczyna się w następnej.
- Zaczyna wybrany pingwin. Zielona bramka jest dobra, czerwona zła, więc da się grać bez liczenia. Liczby rosną razem ze stadem. Stado ma najwyżej 120 pingwinów, nadmiar zamienia się w monety.
- Tęczowa bramka zmienia gatunek całego stada, złota daje monety. Po drodze są samotne pingwiny, jajka, monety, magnes i tarcza.
- Przeszkody są miękkie i śmieszne: pingwin robi „fik” i znika w śniegu. Jedna zabiera najwyżej 12 pingwinów, a prowadzący zostaje zawsze, więc nie ma „koniec gry” w połowie drogi.
- Finał na zmianę: pingwinia piramida (im więcej pingwinów, tym wyższy schodek i nagroda) i łaskotanie wielkiego morsa stukaniem.
- Monety z drogi zostają, nawet gdy gracz wyjdzie wcześniej.
- Płynność: w tłumie biegną malutkie pingwiny (ok. 620 trójkątów) rysowane jako MultiMesh, tylko prowadzący jest pełnym modelem w ubranku.

### Pingwinia budowa

**Ustalone z autorem:** piaskownica z maszynami. Wsiada się do nich, burzy budynki i kopie doły. Wśród maszyn do odblokowania jest czołg, który burzy wybuchowo.
Postawione domy też można burzyć (0.58.0), a burzenie ma dawać jak najwięcej frajdy.
Kamera się obraca, a z nią góra maszyn, które naprawdę ją obracają. Czołg ma celownik, koparka znacznik miejsca kopania, a jazda ma cieszyć (0.59.0).
Beczki z fajerwerkami, rampy i skoki są w grze od 0.60.0. Budowanie gdzie się chce i 18 domów do wyboru: od 0.61.0. Magnes i woda: od 0.62.0. Szalone maszyny: od 0.63.0. Noc: od 0.64.0.
Dom ustawia się z widoku z góry, wyznaczonych miejsc na domy nie ma, a osobny tryb to gotowe miasteczko do zrównania z ziemią (0.65.0).
Reszta to propozycje, tak jak są w grze od 0.57.0:

- Sterowanie: przeciągnięcie po prawej stronie (także z wciśniętego przycisku) obraca kamerę i górę maszyny, w górę i w dół zmienia odległość albo wysokość celu. Znacznik zawsze pokazuje prawdę.
  Kto się nie rozgląda, gra jak dotąd: maszyna pracuje przed sobą. Po 2,5 s jazdy bez rozglądania góra wraca do przodu, a kamera zostaje.
- Worek z zabawkami (0.60.0): beczka, rakieta, skrzynia fajerwerków, złoty guzik, rampa, skocznia, trampolina, poducha, kula do kręgli, domino. Wszystko za darmo i zapisuje się razem z placem.
- Noc (0.64.0): przycisk z księżycem pod domkiem (nocą jest na nim słoneczko), darmowy, gra pamięta wybór. Zachód trwa niecałe 3 sekundy, okna zapalają się domek po domku.
  Świecą latarnie za płotem, latarnie i ogniska z worka, basen i reflektory maszyny, a wybuchy i fajerwerki oświetlają śnieg. Noc jest jasna i niebieska, żeby wszystko było widać. Noc niczego nie zmienia w zasadach.
- Szalone maszyny (0.63.0). Śnieżna kula (500 monet): kula rośnie w czasie jazdy, guzik ją wypuszcza, im większa, tym mocniej burzy; dwie kule dają bałwana, a w wodzie kula się topi.
  Odkurzacz (550): trzymany wciąga klocki (także z domu), drobiazgi i wodę z dołków. Gdy zmieści 12 rzeczy albo nie ma już co wciągać, strzela nimi do przodu (obrazek na guziku mówi, co zrobi).
  Monster (700): najszybszy, miażdży klocki kołami, guzik to skok, drugi raz w powietrzu salto. Robot (800): dwa ciosy pięścią i trzeci obiema w ziemię, góra obraca się z kamerą.
- Magnes i woda (0.62.0): magnes (350 monet) chwyta do sześciu klocków albo jedną zabawkę i odkłada tam, gdzie jest znacznik. Straż (450) leje wodę: gasi, popycha, podlewa (drzewa, kwiaty i bałwan rosną, zostają duże).
  Każdy dołek to jeden basen z jednym poziomem wody, najwyżej do brzegu; ziemia wsypana do wody zajmuje jej miejsce, rów łączy dwa baseny. Klocki, beczki i kaczka pływają, maszyny nie toną. Woda zapisuje się z placem.
- Miasteczka do zburzenia (0.65.0): po wejściu na budowę wybiera się obrazek „Budujemy!” albo „Burzymy miasto!”. Miasteczko ma ulice, drzewa i latarnie, a na górze pasek z procentami. Pierwsze ma 6 domów, każde następne o jeden więcej, najwyżej 12.
  Za każdy dom są monety, za całe miasto 120, potem fajerwerki i karta z obrazkami zburzonych domów. Bez czasu i bez przegranej, a niedokończone miasto czeka. W worku są tam tylko zabawki, a wywrotka sama się napełnia. Plac budowy ma osobny zapis.
- Pełne domy (0.66.1, autor): nowe domy nie są puste w środku. Każdy odłamany klocek ma ściany ze wszystkich stron, w samym środku domu są klocki z cegieł, a części na dźwigu mają grube mury, podłogę z desek i spód.
- Moje miasto (0.66.0, autor): trzeci obrazek przy wejściu to burzenie kopii miasteczka, które gracz sam zbudował, ze wszystkimi domami, drobiazgami, dołkami i wodą. Kopia ma zawsze całe domy, nigdy się nie zapisuje i nie rusza oryginału,
  a po zburzeniu można zacząć od nowa („Jeszcze raz!”). Premia to 10 monet za każdy dom. Obrazek jest zamknięty, dopóki nie stoi choć jeden nowy dom. Gdy gracz przejdzie na nowy plac, gra pamięta miasteczko z poprzedniego, dopóki nie powstanie nowe.
- Stawianie domu (0.65.0): po wyborze domu kamera wzlatuje nad cały plac. Dom przesuwa się palcem albo woła stuknięciem, zielone pole mówi „pasuje”, czerwone „tu nie”, a gdy obok jest miejsce, dom sam na nie wskakuje.
  Potem przyjeżdża dźwig, a na koniec kamera objeżdża gotowy dom. Naraz stoi najwyżej 12 domów. Po zburzeniu miejsce od razu jest wolne. Stare domy do burzenia są w worku na osobnej stronie i wyskakują bez dźwigu.
- Własne miasteczko (0.61.0): worek ma strony: zabawki, domy, drobiazgi i (od 0.65.0) stare domy. Skarb, na którym stanąłby dom, sam chowa się gdzie indziej. Drobiazgi po uderzeniu odlatują i znikają: nic nie zawadza maszynom.
  Po wyborze wielki guzik stawia rzecz przed maszyną, stuknięcie w plac stawia ją pod palcem, a jazda z wciśniętym guzikiem zostawia rząd za maszyną. Mały krzyżyk wraca do pracy.
  Beczki odpala łyżka, kula, pocisk, spadający klocek, sąsiednia beczka albo stuknięcie palcem. Maszynie nic się nie dzieje, najwyżej podskoczy. Skok daje 2–9 monet, trafienie w poduchę 5 albo 10 więcej.
- Lewy kciuk jeździ, prawy ma jeden wielki przycisk: to, co robi maszyna. Można też stuknąć w dom albo w śnieg, a maszyna popracuje tam, gdzie dosięgnie.
- Na start koparka, spychacz i wywrotka. Za monety: walec (120), dźwig z kulą (200), betoniarka (250), wiertło (300), dinoszczęki (400), czołg (600).
- Kierowcą jest wybrany pingwin w kasku. Domy są zawsze puste, a inne pingwiny patrzą z daleka i klaszczą.
- Na każdym placu są cztery nieobowiązkowe zlecenia z obrazkami: zburz trzy domy, postaw trzy nowe, wykop basen, znajdź cztery skarby. Nic nie można przegrać i nic się nie spieszy.
- Nowy dom stawia dźwig: część wisi na linie, stuknięcie ją upuszcza. Zawsze wychodzi dom, a równe trafienia dają więcej monet.
- Zburzony nowy dom robi miejsce na inny: domy z całej szóstki idą po kolei. Zlecenia raz zrobione zostają zrobione, a za powtórki jest mniej monet.
- Burzenie: szyby, trzaski desek, obity klocek ciemnieje, licznik klocków spadających naraz (dziesięć klocków = moneta), a na koniec zwolnienie, fala kurzu i BUM.
- W ziemi są skrzynia, kryształy, korona, skamielina i kości dinozaura. Cztery kości to cały szkielet w muzeum i 150 monet.
- Z przodu jest plac, na którym stary dom staje od nowa, ile razy się chce. Samo burzenie nigdy się nie kończy.
- Po czterech zleceniach można jechać na nowy plac albo zostać. Doły, kupki i domy zapisują się same.
- Płynność: ziemia to jedna siatka wysokości, a klocki domów mają własną, lekką fizykę (rusza się najwyżej 110 naraz).

### Pingwini superbohaterowie (etapy 1 i 2 gotowe: 0.88.0, 0.89.0)

**Gotowe:** miasto 10 na 10 kwartałów z parkiem, zatoką i mostem, auta i przechodnie, trzech bohaterów (Kapitan Płetwa, Pingwin-Lina, Mrozik), 38 złotych rybek
(za rybki otwierają się stroje), trasy z kółek na gwiazdki, monety i bałwanki do rozbijania. Nic nie można przegrać, wszystko zapisuje się od razu.

**Etap 2 (0.89.0):**
- **Władca Owadów** (3 serduszka) zawsze jeździ na żuku: żuk galopuje, sam wchodzi na ściany, a w powietrzu otwiera pancerz i leci. Pszczoły lecą do czterech łobuzów lub bałwanków, reszta przynosi monety.
- **Kapitan Fala** (6 serduszek) surfuje na fali: trzymanie guzika ją podnosi (do wysokości domu), puszczenie opuszcza, strzałka w dół to zejście. Strumień wody zmywa łobuzów i gasi ogień.
- **Pomaganie:** naraz wołają cztery osoby: kotek na drzewie lub latarni (zanieść do kumpla na dole), uciekający balonik, babcia do podwiezienia (słup światła pokazuje dokąd), pożar (gasi go każda moc i pęd) i szajka
  3–5 łobuzów. Każda pomoc to serduszko i 15 monet, łobuz 5 monet. Kto zostaje daleko, przestaje wołać, a woła ktoś bliżej. Nie ma czasu ani kar.
- **Łobuzy:** bałwanek z workiem (ucieka), szop (rzuca z dachu śnieżkami, które tylko chlapią), robot (jeździ szybko), mewa z kanapką (lata), bałwan z wiadrem (drzwi jak tarcza, trzeba trafić dwa razy). Trafiony widzi gwiazdki, macha i idzie do domu.

**Sterowanie (0.89.1, decyzja autora):** leci się dokładnie tam, gdzie patrzy kamera, także w górę i w dół (Kapitan, żuk, lodowa droga Mrozika); gałka w bok leci poziomo, sam duży przycisk to pęd prosto przed siebie,
strzałka w dół ląduje, a białe kółko pokazuje, dokąd się leci. Lina łapie daleko z przodu (nie nad głową), jeden zamach to 70–90 m, niesie tam, gdzie patrzy kamera, a patrzenie w górę daje wyższy wyrzut.

**Ustalone z autorem:** otwarte pingwinie miasto widziane zza pleców bohatera, bardzo szybkie i zwinne poruszanie się, kilka rodzajów
bohaterów do odblokowania i wybrania (każdy rusza się inaczej i umie co innego), cele w mieście i walki ze złoczyńcami.
Muszą być bohaterowie od **wody**, **owadów** i **lodu**. Wszyscy są nasi własni, nie z cudzych filmów i gier.
**Pojazdy superbohaterów** to roboty, które się przekształcają. Jest ich pięć, a zebrane wszystkie łączą się w jednego naprawdę wielkiego mecha, który staje
do walki z naprawdę wielkimi przeciwnikami. Pierwszy: **robo-pająk**, który chodzi po ścianach i zmienia się w **myśliwiec**.
Roboty i mech mają być **cool, a nie słodkie**, mech **nie wygląda jak pingwin**, a wszystkie mają **dużo ruchomych części** (tłoki, przeguby, płyty, śmigła, działka).

**Propozycje:**
- Każdy pingwin z albumu może założyć każdy strój. Zmiana bohatera w locie jednym przyciskiem.
- Bohaterowie: Kapitan Płetwa (lot), Pingwin-Lina (bujanie się), Mrozik (jeździ po lodowej drodze, którą sam tworzy w powietrzu, zamraża łobuzów i wodę),
  Władca Owadów (skrzydełka, rój pszczół i świetlików, jazda na wielkim żuku), Kapitan Fala (fala niesie go ulicami i po ścianach, gasi pożary, woła rybki),
  Błyskawica (bieg po ścianach i wodzie), Wielki Puch (ogromne skoki), Robo-Ping (odrzut), Nocny Dziób (szybowanie), Magik (portale).
- Moce łączą się: woda i mróz robią ślizgawkę, świetliki oświetlają ciemne miejsca.
- Cele: pomaganie (kociak, balonik, pożar), pierścienie, złote rybki, sława miasta bez końca, tajna baza.
- Złoczyńcy śmieszni: małe łobuzy, Doktor Mors, Baron Mróz, Królowa Mew. Nikt nie ginie, przegrać się nie da.
- Każdy pojazd jest inną częścią wielkiego mecha (nogi, skrzydła, ręce, głowa). Piątka: Robo-Pająk i myśliwiec (plecy, skrzydła), Robo-Goryl i ciężarówka (ramiona), Robo-Nosorożec i czołg ze świdrem (noga), Robo-Rekin (noga; zmienia się w **poduszkowiec**, decyzja autora: łódź podwodna za bardzo przypominała rekina; po wodzie i po ulicach, obrazki `robot_shark.jpg` i `robot_hovercraft_icon.jpg`), Robo-Tygrys i motocykl (głowa, miecz ze światła). Robocza nazwa mecha: **Gromotron**. Prompty: `docs/PROMPTY.md`, część 50.
- **Roboty w grze (0.90.0):** pięć kryształów energii w mieście budzi robota. Od tej pory jest na własnym przycisku: spada z nieba tam, gdzie stoi bohater (i rozrzuca łobuzy), a koło zębate zmienia jego kształt.
  Nie ma paliwa ani czasu, nie da się go zepsuć. Wysiada się buzią bohatera, robot sam odlatuje. Robo-Pająk: chodzi po ulicach, ścianach i dachach, duży przycisk to wielki skok. Myśliwiec: leci tam, gdzie patrzy kamera, duży przycisk to beczka i dopalacz;
  gdy dotknie ziemi, sam staje na nogi. Mały przycisk w obu: dwie rakiety, które same szukają celu. Kolejne roboty budzą się za następne kryształy.
- **Robo-Goryl (0.91.0):** budzi się przy 10 kryształach (5 nowych). Galopuje na pięściach, wspina się po ścianach, duży przycisk to skok ponad domami, a drugi klik w powietrzu albo mocne lądowanie to uderzenie obiema pięściami
  (fala rozrzuca łobuzy i bałwany, auta podskakują). Mały przycisk: skok prosto na cel. Ciężarówka: jeździ po ulicach, duży przycisk to turbo z ogniem z kominów, mały rzuca trzy śnieżne kule z wywrotki,
  auta na drodze robią nad nią salto (nikt się nie zderza), pływa, a gdy goryl wpadnie do wody, sam się w nią zmienia. Od dwóch robotów przycisk rozwija ich buzie do wyboru; gra pamięta ostatniego.
- **Robo-Nosorożec (0.92.0):** budzi się przy 15 kryształach (5 nowych). Duży przycisk to szarża (trzymany trwa dalej): auta przeskakują nad nim, o dom uderza rogiem i wbiega po ścianie. Mały przycisk: tupnięcie, fala połamanej ulicy
  biegnie do celu (dosięga go też na dachu). Czołg: duży przycisk wkopuje go pod ulicę, jedzie pod autami, drzewami i domami (widać kopiec, wieżyczkę i antenę), drugi klik albo chwila bez trzymania i wyskakuje w górę.
  Nigdy nie wychodzi we wnętrzu domu, a przed morzem wyskakuje sam. W powietrzu klik = nurkowanie prosto w ziemię. Mały przycisk: armata z jednym wielkim wybuchem, wieżyczka patrzy tam, gdzie kamera. Pływa jak ciężarówka.
- **Robo-Rekin (0.93.0):** budzi się przy 20 kryształach (5 nowych). Pływa w powietrzu nad ulicą, po ścianach i dachach, a w morzu jest najszybszy. Duży przycisk: skok jak delfin i drugi w powietrzu (trzymany: długo szybuje). Mały przycisk:
  rekin sam leci do celu i gryzie (dosięga też na dachu). Druga postać to **poduszkowiec** (decyzja autora, łódź podwodna była zbyt podobna do rekina): ta sama jazda po lądzie i po wodzie, w zakręcie się ślizga. Duży przycisk: poduszka wystrzeliwuje
  go w górę i podrzuca auta, trzymany dalej opada powoli. Mały przycisk: wielka fala, która biegnie do celu.
- **Robo-Tygrys (0.93.0):** budzi się przy 25 kryształach (5 nowych, razem 25). Najszybszy na łapach, galopuje też po ścianach. Duży przycisk: trzy susy pod rząd z pazurami do przodu (trzymany: sprint). Mały przycisk: trzy ostrza ze światła z grzbietu,
  każde leci do kogoś innego i wraca. **Motocykl** to najszybszy pojazd na ziemi: kładzie się w zakrętach, staje na tylnym kole, wjeżdża na ściany i wyskakuje z dachów. Duży przycisk: skok z saltem (drugi w powietrzu). Mały: szerokie cięcie przez całą ulicę.
  Rozpędzony jedzie po wodzie, a gdy zwolni, sam zmienia się w pływającego tygrysa. Pierścienie kół to stawy barków i bioder, a głowa tygrysa to przód motocykla.
- **Gromotron (0.93.0):** wielki mech z pięciu robotów, ma 24 metry. Budzi się, gdy gracz ma 25 kryształów i obejrzy jego kartę. Goryl to tułów i ręce, nosorożec i rekin to nogi, pająk to plecy i skrzydła, tygrys to głowa i miecz.
  Chodzi po ulicach, przechodzi nad niskimi rzeczami i brodzi w morzu. Duży przycisk to silniki na plecach (trzymany: leci tam, gdzie patrzy kamera). Mały: cięcie mieczem, uderzenie z góry i lecąca pięść, po kolei. Trzeci: promień z klaty, potem 4 sekundy odpoczynku. Wysiada się buzią bohatera.
- **Filmy robotów, ustalone z autorem:** łączenie Gromotrona pokazuje cały proces: przyjaciele przyjeżdżają na pozostałych robotach, roboty łączą się w niebie, widać kabinę z całą ekipą i kamera odjeżdża za plecy mecha. Krótkie filmy mają też zwykłe roboty.
  Film leci za pierwszym razem, potem co jakiś czas (Gromotron co 4., inne co 7. wezwanie), a klaps filmowy przy buziach robotów włącza go zawsze. Każdy film da się pominąć.
- **Tajna baza (0.95.0), ustalone z autorem:** lodowa jaskinia, do której wchodzi się z ekranu wyboru bohatera. Wszystkie zdobyte stroje stoją na manekinach, a pięć robotów parkuje w pięciu boksach w półokręgu.
  Gracz sam wybiera tu cztery pingwiny na współbohaterów, którzy przyjeżdżają na robotach i siedzą w kabinie Gromotrona.
  - Stroje są na galerii nad boksami, więc z jednego miejsca widać i roboty, i stroje. Dotknięty strój gracz od razu ma na sobie.
  - Czego jeszcze nie ma, stoi jako ciemny cień z licznikiem (rybki, serduszka, kryształy).
  - Dotknięty robot ryczy, przycisk zmienia go w pojazd, a „Do akcji!” zabiera do miasta od razu z nim i z jego filmem. Tak samo z małym Gromotronem na podstawce.
  - Ekipa stoi na świecącej scenie: dotknięcie pingwina otwiera listę. Kto już tam stoi, zamienia się miejscem.
  - Do zabawy: zjeżdżalnia (gracz zjeżdża nią przy każdym wejściu), wielki ekran i akwarium.
- **Ładowanie mocy (0.98.0), ustalone z autorem:** gracz ma czuć się naprawdę potężny. Krótkie stuknięcie działa jak dawniej, a przytrzymanie (1,3 s do pełna) ładuje: złote kółko na guziku, poświata, buczenie, wibracje.
  Po puszczeniu: Kapitan Płetwa = kometa przez wszystkich, Lina = sieć na całą bandę, Błyskawica = burza, Puch = kula wielka jak dom, Robo-Ping = 12 rakiet, Nocny Dziób = 5 bumerangów, Magik = deszcz ryb.
  Mrozik, Władca Owadów i Fala nie ładują, tylko używają mocy bez końca. Naładowany cios na chwilę zwalnia czas, łamie ulicę, podrzuca auta, a łobuzy fruną i siadają z gwiazdkami nad głową (nikomu nic się nie dzieje).
  Co drugi gang to wielka banda (8–10, od 5 serduszek), biegnie razem i daje potrójną nagrodę. Wielcy przeciwnicy mają o jedną trzecią więcej zdrowia. Roboty na razie nie ładują.
- **Druga umiejętność (ustalone, następny etap):** własny guzik dla każdego bohatera, od razu otwarta: laser z oczu, kręcenie łobuzem na linie, lodowe kolce na całą ulicę, tornado motyli, tsunami; spowolniony czas, ryk, promień z piersi,
  nietoperze i zniknięcie w dymie, podnoszenie wszystkiego w powietrze. Ikonki: `docs/PROMPTY.md`, część 51.
- **Sława miasta bez końca (0.97.0), ustalone z autorem:** gwiazdki za pomaganie (2), łobuzów (3), wielkich przeciwników (8), kółka (2), rybki, kryształy i co piątego bałwana (1). Odznaki nie mają końca.
  Prezenty na zmianę: 15 smug za bohaterem (do odznaki 30), dumne miasto (3 plakaty, 5 pomnik, 7 kibice z chorągiewkami, 9 fajerwerki, 11 wielki balon), a pomiędzy i potem monety.
  Plakaty, pomnik i balon zawsze pokazują bohatera, którym właśnie gramy. Pomnik rośnie z każdą odznaką, a co pięć odznak jest z czegoś innego: śnieg, brąz, srebro, złoto, kryształ, tęcza.
- **Pięciu nowych bohaterów (0.96.0):** każdy rusza się zupełnie inaczej. Otwierają się na przemian za rybki i serduszka.
  - **Błyskawica** (15 rybek): bieg do ok. 250 km/h, po ścianach i wodzie, z dachu skacze dalej. Piorun skacze po siedmiu celach.
  - **Wielki Puch** (10 serduszek): skoki jak piłka, z trzymanym przyciskiem coraz wyższe, także od ścian. Stuknięcie w powietrzu to klaps brzuchem. Śnieżna kula toczy się i rośnie.
  - **Robo-Ping** (21 rybek): bez przycisku wisi w powietrzu, z przyciskiem jest rakietą. Pięć fajerwerków samo szuka celów.
  - **Nocny Dziób** (15 serduszek): szybuje, w dół się rozpędza, w górę zwalnia, przycisk to machnięcie skrzydłami. Tęczowy bumerang oblatuje kilka celów i wraca.
  - **Magik** (28 rybek): portal przenosi na 46 m, a gdy po drodze stoi dom, na jego dach; kółko pokazuje miejsce. Z portalu nad celem spada wielka ryba.
  - Przyjaciele na scenie i w filmie Gromotrona noszą najnowsze zdobyte stroje.
- **Wielcy przeciwnicy (0.94.0):** Doktor Mors (kroczący robot z rękawicami na sprężynach), Baron Mróz (dmuchawa śnieżna z armatą i ślimakiem) i Królowa Mew (balon ciągnięty przez mewy).
  Przychodzi jeden naraz: pierwszy po ok. 35 s zabawy, następny minutę po wygranej, zawsze ten pokonany najmniej razy. Chodzą po ulicach, a psotę zapowiada czerwone pole.
  Po każdej psocie maszyna jest zmęczona, świeci na złoto i traci więcej. Ma 3 albo 4 części, które odpadają; ostatniej nie da się trafić, póki są inne.
  Nikt nie ginie i nie da się przegrać: trafiony bohater tylko podskakuje, a łobuz odlatuje na spadochronie. Pokona ich każdy bohater i robot, Gromotron najszybciej.
  Film jest przy pierwszym przyjściu każdego (potem gdy włączony jest klaps filmowy) i przy każdej wygranej. Nagroda: 60 monet i 2 serduszka.
- **Jedna duża paczka (decyzja autora):** rekin, tygrys i mech wychodzą razem, dopiero gdy wszystkie są gotowe.
- Etapy: 1. miasto i radość z ruchu (Kapitan, Lina, Mrozik), 2. owady i woda, pomaganie i małe łobuzy, 3. pojazdy-roboty (najpierw robo-pająk) i baza, 4. reszta bohaterów,
  5. wielcy bossowie i wielki mech, sława bez końca.

## Wygląd

Krągłe, zabawkowe 3D, duże głowy, miękkie światło, śnieg z niebieskim cieniem. Ekran w poziomie.
Modele mają mało detali, żeby stado płynnie działało na telefonie.

## Aktualizacje

Updater z Fun of War: GitHub buduje grę po zmianie na `main`, a menu pobiera małą paczkę zamiast całej aplikacji.
Pełny APK jest potrzebny tylko przy zmianie Godota, uprawnień lub ikony.
Wszystkie APK muszą mieć ten sam podpis, inaczej trzeba odinstalować grę i **przepadają zapisane pingwiny**.
Zapis gry dostanie numer wersji i kopię zapasową, gdy tylko będzie co zapisywać (M1).
