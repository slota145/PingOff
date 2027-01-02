# Wypingwiniaj! (repo: PingOff)

Gra 3D na telefon (Android) o hodowaniu i podglądaniu pingwinów, robiona dla pasierba autora, który uwielbia pingwiny.
Tytuł wymyślił on.

**Projekt gry: `docs/GDD.md`. Plan: `docs/ROADMAP.md`. Prompty do Gemini: `docs/PROMPTY.md`.**

## Współpraca

- Rozmawiaj z autorem **po polsku, przyjacielsko i zabawnie**. Pingwinie żarty mile widziane, byle nie zasłaniały treści.
- Pisz prosto, najpierw o tym, co z danej rzeczy wynika dla gry.
- Proponuj własne pomysły, ale oddzielaj je od ustaleń. W `docs/GDD.md` ustalenia i propozycje są osobno.
- Bądź szczery: jeśli pomysł jest ryzykowny albo zbyt pracochłonny, powiedz to i zaproponuj lepszą opcję.
- Autor generuje w Gemini koncepty i referencje modeli. Przed nowym modelem lub ekranem daj mu gotowy prompt po angielsku.
  Zbliżaj wygląd gry do obrazków z `docs/references/`.
- **Wydania bez pytania (decyzja autora):** gotowe i przetestowane wersje wypychaj sam na `main` i napisz autorowi, co się zmieniło.
- Dźwięki rób na bieżąco w PixelLabie (decyzja autora).
- Na zmianę (decyzja autora): raz dopieszczamy jedną starszą grę, a raz robimy nową.
- Nową decyzję autora zapisz w dokumentach w tym samym commicie co zmianę.

## Ustalone z autorem

- Sercem gry są pingwiny: hodowanie, obserwowanie, czesanie, mycie i głaskanie.
- Nowe pingwiny wychodzą z jajek. Im większa rzadkość, tym bardziej imponująca animacja i dźwięk otwierania.
- Minigierki dają pieniążki na jajka, nowe zagrody i powiększanie starych.
- Godot **4.7.2** (decyzja autora, choć jest już 4.8), modele z Blendera.
- Pieniążki to monety z symbolem rybki. Młody lubi je zbierać, więc zdobywanie ma cieszyć oko i ucho.
- Różne modele pingwinów, nie jeden przemalowany: gatunki różnią się kształtem.
- Pierwszy pingwin nazywa się **Kaniek**.
- Gracz dopiero zaczyna czytać: duże przyciski, ikony, krótkie słowa, proste minigierki.
- Od początku: aktualizacja gry z menu przez GitHub, jak w Fun of War (`slota145/FunOfWar`).

## Technika

- Kod, nazwy plików i commity po angielsku, dokumenty po polsku. GDScript ze statycznym typowaniem.
- Repozytorium jest publiczne: bez danych prywatnych (także o dziecku), haseł i materiałów z cudzych gier.
- Teksty dla gracza tylko przez klucze w `translations/strings.csv` (kolumny `pl` i `en`). Domyślnie zawsze polski.
- Zmiana widoczna dla gracza: wpis w `docs/CHANGELOG.md` (gra pokazuje go w „Co nowego”), krótko i dla dziecka.
- Pliki `*.uid` i `*.import` commitujemy, `.godot/` i `build/` nie.

```bash
tests/run_tests.sh                      # testy, przed każdym commitem
tools/screenshot.sh [folder] [pl|en] [1600x720] ["menu enclosure care album slide egg_cosmic shop0 shop1 shop2 powers daily place_lighthouse island snow things"]  # zrzuty -> build/screenshots; obejrzyj po zmianie wyglądu
tools/blender/build.sh [skrypt.py]      # modele z kodu -> assets/models/ (nie edytuj ich ręcznie)
python3 tools/ui/make_ui.py             # przyciski i ikona wycięte z obrazków autora (docs/references/) -> assets/
python3 tools/sounds/convert.py <wav>   # dźwięki z PixelLaba (w bibliotece autora: wyp_*) -> assets/sounds/
tools/build.sh                          # APK i paczka aktualizacji -> build/
```

- Pingwiny: `tools/blender/penguin_base.py` (wspólny szkielet) i `tools/blender/species/*.py` (słowniki `SPECIES`, wzór: `kaniek.py`).
  Tylko wybrane: `tools/blender/build.sh "penguins.py kaniek king"`, porównanie z obrazkiem: `tools/turnaround.gd`.
  Animacje: `scripts/world/penguin_tricks.gd` (popisowy numer każdego gatunku: `trick("signature")`), klatki: `tools/animation_sheet.gd`.
  Numery nowszych gatunków: `scripts/world/tricks/*.gd` (iskry `puff()`, dźwięki `sound()`). Części `Spin*` kręcą się, `Flame*` migoczą,
  `Hold*` to rzeczy trzymane w skrzydle (`p.hold()`).
  Każdy ma części o tych samych nazwach, a `Sway*` (szalik, pompon, peleryna) dyndają, dlatego `scripts/world/penguin.gd` porusza wszystkimi. Menu: `scenes/main_menu.tscn`, tło `scenes/menu_bay.tscn`.
- Lekkie bliźniaki (wiele pingwinów naraz, z daleka od ok. 6 m): `tools/blender/light.py` robi je sam z gotowych modeli po każdym `penguins.py`
  (`assets/models/light/`), `scripts/world/penguin_rig.gd`. Przed wejściem na scenę `adaptive = true` (pełny z bliska, lekki z daleka) albo
  `light = true` (tylko lekki, bez ubranek). Porównanie i pomiar: `tools/light_sheet.gd`. Nic w `penguin.gd` nie może losować więcej liczb niż dotąd bez potrzeby: testy zagrody mają stałe ziarno.
- Zagroda: `scenes/enclosure.tscn`, `scripts/world/enclosure.gd` (plany, psoty, życzenia, nagrody), `resident.gd` (lista kroków
  pingwina), `care.gd` (opieka z bliska), `bay_map.gd` (gdzie wolno chodzić). Kształt wyspy, zjeżdżalni i mapa chodzenia
  powstają razem w `tools/blender/enclosure.py`. Rozmiary pingwinów gra czyta z
  `assets/models/penguins.json`, który zapisuje `penguins.py`.
- Sklep: `scripts/ui/shop.gd`, ceny i miejsca zabawek w `Catalog.TOYS`, zabawa w `scripts/world/toys.gd` (krok `act` w `resident.gd`), modele
  `tools/blender/toys.py`. Większe zatoki: `tools/blender/build.sh "enclosure.py 1"` i `"enclosure.py 2"` (po zmianie zbuduj wszystkie trzy).
  Obrazki do sklepu: `tools/shop_pictures.gd`, potem `tools/ui/make_ui.py`.
- Wielka wyspa: miejsca `Catalog.PLACES` (kolejność zakupu, pole na mapie), plan `assets/models/places/island.json`
  (gdzie leżą, co jest zrośnięte, a gdzie most; brzegi liczy `tools/blender/island_plan.py`, po zmianie zbuduj wszystkie miejsca), `scripts/world/island.gd` (mosty, drogi, brzeg),
  `scripts/world/place.gd` i `scripts/world/places/<id>.gd` (zabawa), `scripts/ui/map_window.gd` (mapa). Modele:
  `tools/blender/build.sh "places.py <id>"` z `tools/blender/lands/<id>.py`; przepis na nowe miejsce: `tools/blender/lands/README.md`.
  Test wybranych miejsc: `tests/test_places.gd -- <id>`, obrazki: `tools/shop_pictures.gd -- places`.
- Jajka: `scripts/core/catalog.gd` (rzadkości, szanse, ceny), `scripts/world/egg_show.gd` (widowisko), `tools/blender/eggs.py`.
  Wynik losuje i zapisuje `Save.buy_egg()` jeszcze przed widowiskiem. Album: `scripts/ui/album.gd`.
- Śnieżne gwiazdki za powtórki: `Catalog.SNOW`, `Save.again`, ślady `scripts/world/tracks.gd` (obrazki `tools/ui/make_tracks.py`: nowy pingwin
  musi tam mieć swój), wielki numer w `penguin.gd`, maluchy `scripts/world/mini.gd`. Zrzut: `snow`.
- Rzeczy z jajek: `Catalog.THINGS`, `Save.things` i `Save.dress`. Ubranka: `scripts/world/wear.gd` (`wear_head.gd`, `wear_body.gd`: jak leżą na
  każdym gatunku; nowy pingwin: sprawdź `tools/wear_sheet.gd`), zwierzaki: `scripts/world/pet.gd` i `pets/<id>.gd`, ozdoby: `scripts/world/decor.gd`. Modele:
  `tools/blender/wear_*.py`, `pets_*.py`, `decor*.py`. Ile naraz w zatoce: limity `Catalog.THING_ROOM`, wybór gracza `Save.away_things`. Obrazki: `tools/shop_pictures.gd -- things`. Zrzut: `things`.
- Lodowy domek: `scenes/house.tscn`, `scripts/world/house.gd` (pokoje, pingwiny), `house_furnish.gd` (urządzanie), meble `Catalog.FURNITURE`
  i `scripts/world/house/<id>.gd` (zabawa; wspólne: `furniture.gd`, `house_bits.gd`), `scripts/ui/house_*.gd`. Modele: `tools/blender/house.py`,
  `furniture_0.py`–`furniture_3.py`, porównanie z arkuszem: `tools/furniture_sheet.gd`, obrazki: `tools/shop_pictures.gd -- house`.
- Wybór pingwina w każdej grze: lista `scripts/ui/penguin_picker.gd` (`PenguinPicker.opener()` + okno; bitwa dokłada medale w `battle_album.gd`), zrzuty: `tools/lists.gd`.
- Wygląd okienek: `scripts/ui/ice.gd`, `ice_box.gd`, `screen.gd` (`make_window`), obrazki z arkuszy: `tools/ui/make_ui.py ice`, zrzuty wszystkich: `tools/windows.gd`.
  Lista minigier: `Catalog.GAMES`, `scripts/ui/games_window.gd`.
- Zmiana ekranu zawsze przez `Game.go(scena)`, nie `change_scene_to_file()` (przycisk „wstecz” w telefonie przychodzi w złym momencie).
- Zjazd: `scenes/slide.tscn`, `scripts/world/slide.gd` (jazda), `slide_track.gd` (trasa bez końca, rośnie w `follow(s)`: s = metry w dół, u = w bok, poziomy w `KINDS`), `scripts/ui/slide_hud.gd`,
  rekwizyty `tools/blender/slide.py`. Zakręty jak w bobslejach: `lean(s)` (1 = lód wspina się po prawej), `_bowl()`, `tilt()`, `leaning()`, przekrój `_bob_section()`; tylko zjazd (`bob`), wyścig ma płaski lód.
  Kolor obrzeży: `trim` w klimacie, tablice ze strzałkami `slide_bob.py`, zdjęcia zakrętów: `tools/climate_sheet.gd -- <folder> <klimat> turns`.
- Krainy zjazdu wczytują się w tle po kolei (`_fetch()` w `slide_track.gd`), nigdy wszystkie naraz, a `slide.gd` i `race.gd` zaczynają od `ShaderWarm.run()`: inaczej pierwszy start po instalacji potrafił stanąć na zawsze.
- Klimaty zjazdu i tras wyścigu: `scripts/world/slide/slide_theme.gd` (kolejność `ORDER`, wspólne części i haki) i `slide/<klimat>.gd`, światło i niebo `slide_climate.gd`,
  modele `tools/blender/slide_<klimat>.py`, obrazki trasy: `tools/climate_sheet.gd`. Każdy zjazd zaczyna się w następnym klimacie.
  Dolina dinozaurów: `slide/dino.gd` i `slide_dino.py` (zwierzaki i rośliny z `kart_beasts.py`), wybuchy wulkanu `_erupt()` w `slide.gd`, maluch z jajka `_hatch()`,
  wybrane metry trasy: `tools/climate_sheet.gd -- <folder> dino first at:120,150,178,181,184,187,190,330`, test `tests/test_slide_dino.gd`.
  Kosmos: `slide/space.gd` i `slide_space.py`; krainy bez morza mają `floats`, słabszą grawitację `weight` (`track.gravity(s)`), a niespodzianki `surprises` (`_watch_surprises()` w `slide.gd`: wulkan, rakieta),
  zrzut `tools/climate_sheet.gd -- <folder> space first bump at:55,172,177,184,192,203,225,300`, test `tests/test_slide_space.gd`.
  Dno morza: `slide/reef.gd` i `slide_reef.py`. Krainy bez morza pod lodem: `dry` (bez przerębli), podłoga `ground_floor()` w `slide_painted.gd` i `slide_floor.gdshader`; `wet` = bąbelki zamiast śniegu, ściana wody `slide_curtain.gdshader`.
  Niespodziankę wybiera `surprise`, a odejście stukniętego gościa `visitor` (`_goes_home()` w `slide.gd`). Wspólny test krain: `tests/slide_land.gd`.
  Zamek z duszkami: `slide/ghosts.gd` i `slide_ghosts.py`, latarnie w `glow()` (co `LAMPS` metrów). Łuki nad torem wpisz w `arches`: kto leci (śmigłowiec, balony), zniża się pod nimi.
  Wielkie momenty (pętla, sprężyna, tunel, górka, lejek, skok, wystrzał): jeden w każdej krainie, plan `SlideTrack.spots` i `GREAT` (metry krainy; zakręty tam zasypiają: `_awake()`), kształt i kamera `slide/slide_moment.gd` i `slide/moments/<id>.gd` (q = metry wzdłuż własnej drogi),
  przejazd `slide/slide_moments.gd`, modele `tools/blender/slide_moments.py`, co pasuje do krainy i co trzyma pętlę: `moments`, `pillar` w klimacie. `SlideTrack.only` = tylko ten jeden (testy i zdjęcia),
  zrzuty `tools/slide_moments.gd -- <folder> [ends] <moment>[:<klimat>[:<moc>]]` (jeden na raz), test `tests/test_slide_moments.gd -- <moment>`.
  Wielka kula (`chase`): kształt, strzałki i zaspy `moments/chase.gd`, kula i zasady `scripts/world/slide/slide_chase.gd` (`SlideChase`: `state` wait, fall, roll, with, over), modele `tools/blender/slide_balls.py` (nowa kraina: `ball` w klimacie), wszystkie naraz `tools/ball_sheet.gd -- <plik.png>`,
  ucieczka po strzałkach w zrzutach: `tools/slide_moments.gd -- <folder> away chase:<klimat>`.
  Rozwidlenia (`fork`, co druga kraina): cztery kawałki drogi `moments/fork.gd` (`role`: split, left, right, join; `next()`, `lift()` = skocznie, `hall` = od–do wnętrza), miejsca za bramami `scripts/world/slide/slide_inside.gd` (`PLACES`: światło i odgłos),
  modele `tools/blender/slide_inside.py` i `slide_inside_2.py` (wspólne `inside_kit.py`; `Hall`, `HallB` = kawałki po 12 m wyginane wzdłuż toru, `whole` = rzecz, której nie wolno wyginać; gdzie co stoi: `assets/models/slide/inside.json`, nie edytuj), znaki i rampa `slide_fork.py`,
  zrzuty `tools/slide_moments.gd -- <folder> [left] at:0.02,0.18,0.3 fork:<klimat>`, test `tests/test_slide_fork.gd -- <klimat> ...`.
  Loty (`funnel`, `abyss`, `cannon`): `gaps` = kawałki drogi bez lodu, `air()`, `hidden()`, `events` (co się dzieje po drodze: `_happens()` w `slide_moments.gd`), `others()` = inne bryły z lodu (sam lejek), a w klimacie `gun`, `chasm`, `cloud`, `pillow`, `heap`; w zrzutach `at:0.1,0.5` = inne miejsca.
  Pokój zabawek: `slide/toys.gd` i `slide_toys.py` (ściany pokoju `FarRoom` jadą z kamerą), domino `_dominoes()` w `slide.gd`.
- Wyścig na brzuszkach: `scenes/race.tscn`, `scripts/world/race.gd` (obraz), `scripts/world/race/` (zasady bez grafiki: `race_round.gd`, `race_brain.gd`, trasa z metą
  `race_track.gd`; wygląd zawodnika `race_actor.gd`), `scripts/ui/race_*.gd`, ceny tras i monety `Catalog.RACE_*`, `Save.race` (poziom rywali sam się dopasowuje).
  Modele `tools/blender/race.py`, wyrównanie sił: `tools/race_balance.gd`. Zrzuty: `race`, `race_<klimat>`.
- Śnieżna bitwa: `scenes/battle.tscn`, `scripts/world/battle.gd` (obraz), `scripts/world/battle/` (zasady bez grafiki: `battle_round.gd`; style, supermoce,
  komputer), `scripts/ui/battle_*.gd`, liczby w `Catalog.BATTLE_*`, sposób rzucania każdego gatunku w `Catalog.THROWS` (nowy pingwin musi mieć swój
  i własną supermoc). Areny: `tools/blender/arena*.py`. Wyrównanie sił: `tools/battle_balance.gd`. Zrzuty: `battle`, `battle_<gatunek>`.
- Atak i supermoc jednego pingwina: `scripts/world/battle/kits/<gatunek>.gd` (wzór `kaniek.gd`, opis `battle_kit.gd`; połowa z zasadami bez węzłów i grafiki),
  modele `tools/blender/battle_{kaniek,kitchen,magic,sport,treasure}.py`, klatki: `tools/attack_sheet.gd`, medale na przyciskach: `attack_*.png` i `power_*.png`
  (`tools/ui/make_ui.py medals`). Nowy pingwin musi mieć oba medale.
- Gadżety w bitwie (zielony przycisk): `scripts/world/battle/battle_gadget.gd` i `gadgets/<gatunek>.gd` (nowy pingwin musi mieć swój i obrazek `gadget_<id>.png`, `tools/ui/make_ui.py gadgets`),
  modele `tools/blender/battle_gadgets.py` (podgląd `tools/gadget_sheet.gd`), klatki `tools/gadget_shots.gd -- <plik.png> <gatunek> ...` (`golden` = złota supermoc), ekran `tools/battle_shots.gd -- <folder> [gatunek]`.
  Złota supermoc: `BattleFighter.GOLD`, `BattleRound._golden()`, `Save.battle.gold`.
- Pokazy sztuczek w bitwie (stuknięcie w obrazek): reżyser `scripts/world/battle/battle_demo.gd` (kto gdzie stoi, `UNDER_FIRE`, `WALKS`, `THROWS_AFTER`), okno `scripts/ui/battle_about.gd`, stan `show` w `battle.gd`
  (nic nie zapisuje). Teksty `BATTLE_ATTACK_<ID>`, `BATTLE_POWER_<ID>`, `BATTLE_GADGET_<ID>` jako „nazwa|opis” (nowy pingwin musi mieć wszystkie trzy; po zmianie zasad popraw opis). Zrzuty `tools/battle_about.gd`, test `tests/test_battle_about.gd`.
- Wielkie mapy bitwy i tryby „każdy sam”, dwójki, trójki: `Catalog.BATTLE_MODES`, zasady „the hunt” w `battle_round.gd` (`together` > 0, punkty, korona, `ranking()`; pingwinów jest 10–12, więc nigdy nie zakładaj sześciu),
  mapy `BattleArena.LANDS` (numery od 11), obraz `battle_stage.gd` (taśmy, skoki, toczące się rzeczy, prześwitywanie), `scripts/ui/battle_{modes,lands,marks,score}.gd`, `Save.hunt_over()`. Modele: `tools/blender/land_kit.py` (klasa `Land`: ściany,
  kryjówki `hide`, taśmy `belt`, skoki `pad`, `mover`, `spring`, na końcu sprawdza drogi) i `land_<id>.py`. Podgląd `tools/land_sheet.gd -- <plik.png> <mapa> all rules x,z`, zrzuty `tools/hunt_shots.gd -- <folder> <tryb> <mapa> choose modes lands play:<s> crown hide pad end podium weigh`,
  wyrównanie sił `tools/hunt_balance.gd -- [tryb|all] [mapa|all] [ile] [poziom] [little|child]`, karty trybów `tools/mode_pictures.gd`, test `tests/test_hunt.gd`.
- Ostatni pingwin i Ostatnia para w bitwie (tryby `last` i `pair`, `goal` 0): zasady `scripts/world/battle/battle_royal.gd` (skrzynki, gwiazdki, śnieżyca, kto odpadł; `BattleRound.royal`), obraz `battle_royal_view.gd`
  i `assets/shaders/battle_storm.gdshader`, model `tools/blender/battle_royal.py`. Skrzynki rozbija `thrown()` według `numbers.aim`, nie lecąca rzecz. Zrzuty `tools/hunt_shots.gd -- <folder> last <mapa> crates storm edge lost`,
  wyrównanie sił `tools/hunt_balance.gd -- last all 24 3`, karty `tools/mode_pictures.gd -- last pair`, test `tests/test_royal.gd`.
- Sejf w bitwie (tryb `safe`, `goal` -1, małe areny, `together` 0): zasady `scripts/world/battle/battle_heist.gd` (`BattleRound.heist`; trafienia liczy `BattleRoyal.meets()`), obraz `battle_heist_view.gd`, komputer `_smash()` w `battle_bot.gd`,
  model `tools/blender/battle_safe.py`, ikonki sejfów i obrazki trybów `tools/mode_pictures.gd -- icons safe`, zrzuty `tools/hunt_shots.gd -- <folder> safe <1..3> safe home burst end`, wyrównanie sił `tools/hunt_balance.gd -- safe all 24 5`,
  test `tests/test_heist.gd`. Okno trybów (`battle_modes.gd`) to siatka 4 na 2, znaczek w rogu: `STAMPS`.
- Wielki Yeti w bitwie (tryb `yeti`, `goal` -2, własna arena 10): zasady `scripts/world/battle/battle_boss.gd` (`BattleRound.boss`; etapy, psoty, znaki `Mark`, małe yeti, kakao), postać z części `battle_yeti.gd`, obraz `battle_boss_view.gd`,
  czerwone znaki `assets/shaders/battle_mark.gdshader`, komputer `_flee()` i `_tease()` w `battle_bot.gd`. Modele `tools/blender/battle_yeti.py` i `arena_yeti.py`, pozy i miny `tools/yeti_sheet.gd`, ikonki `tools/mode_pictures.gd -- icons yeti`,
  zrzuty `tools/hunt_shots.gd -- <folder> yeti 10 cave prank:<psota>:<klatki> dizzy angry cup bed card`, wyrównanie sił `tools/hunt_balance.gd -- yeti all 14 3`, test `tests/test_boss.gd`.
- Droga sezonu w bitwie: liczby i rzeczy `Catalog.BATTLE_STEPS`, `BATTLE_STOPS`, `BATTLE_THINGS`, `BATTLE_SEASON`, zapis `Save.battle.season/steps/taken/looks/frames/arenas` (`season_take()`, `season_over()`, `season_wear()`), mapa
  `scripts/ui/battle_season.gd` (`LINE`: droga leży na wszystkich czterech obrazkach tak samo), skrzynia `battle_chest.gd`, nagroda `battle_prize.gd`, szafa `battle_closet.gd`. Nowa śnieżka: model `tools/blender/battle_balls.py`, wpis w `BattleMeshes.LOOKS` i `Catalog.BATTLE_LOOKS`;
  obrazki `tools/ui/make_ui.py battle_season`, podgląd `tools/gadget_sheet.gd -- <plik.png> fun_<id>`, zrzuty `tools/battle_season.gd -- <folder> map:<sezon>:<kroki>:<odebrane> closet:frame chest fly:<gatunek>:<śnieżka>`, test `tests/test_season.gd`.
- Poziomy pingwinów w bitwie: liczby i prezenty `Catalog.BATTLE_RANKS`, `BATTLE_SPARKS`, `BATTLE_DANCES`, `battle_rank_gives()` (kolejność zależy od miejsca pingwina w `THROWS`: nowego dopisuj na końcu), zapis `Save.battle.wear` (sam poziom liczy się z bitew: `Save.battle_rank()`),
  kółko `scripts/ui/battle_rank_badge.gd`, okno `battle_rank.gd`, iskry `scripts/world/battle/battle_sparks.gd` (obrazki i kształty wspólne ze Szlakiem: `FloeSparks`), zrzuty `tools/battle_season.gd -- <folder> rank:<gatunek>:<punkty> won:<gatunek>:<punkty>:<klatki> sparks:<gatunek>:<iskry>`, test `tests/test_rank.gd`.
- Ostatni na krze: `scenes/floe.tscn`, `scripts/world/floe.gd` (obraz), `scripts/world/floe/` (zasady bez grafiki: `floe_round.gd`, komputer `floe_bot.gd`, wyrzutnie `floe_guns.gd`, celownik gracza `floe_aim.gd` (`Game.floe_aim()`, wybór w opcjach), poziomy `Catalog.FLOE_HARD`; smugi, błyski i kolory strzałów: `floe_sparks.gd`),
  kształt wyspy `floe_shape.gd` (po zmianie `godot --headless --path . -s res://tools/floe/bake.gd`), co gdzie stoi i jakie jest duże `floe_layout.gd`, `scripts/ui/floe_*.gd`, liczby `Catalog.FLOE_*`,
  ikonki `tools/ui/make_ui.py floe`. Modele `tools/blender/floe_*.py` (wspólne: `floe_kit.py`), podgląd `tools/floe/sheet.gd`, wyrównanie sił `tools/floe/balance.gd`, zrzuty meczu `tools/floe/shots.gd`.
- Małe mapy ostatniego na krze (drużyny i każdy sam): zasady `scripts/world/floe/floe_match.gd` (komputer `floe_match_bot.gd`), co gdzie stoi i jak jest duże `floe_arena.gd` (połowa mapy, druga
  jest obrócona), drogi na kilku piętrach `floe_nav.gd`; po zmianie `tools/floe/bake.gd` (piecze też `floe_map_<mapa>.png`; `land.res` wyspy się nie zmienia). Opaski, kółka i bałwanek `floe_team.gd`, taśmy i para
  `floe_sweets.gd`, wybór mapy `scripts/ui/floe_maps.gd`. Modele `tools/blender/floe_{castle,port,candy}.py`. Zrzuty `tools/floe/match_shots.gd -- <folder> <team|solo> <castle|port|candy> [tour | co ile klatek] [ile]`,
  wyrównanie sił `tools/floe/match_balance.gd -- <team|solo> <mapa> [ile] [poziom]`, test `tests/test_floe_match.gd`.
- Duża wyspa ostatniego na krze: drużyny `FloeRound.TEAMS` (po 2 albo 3, `mates()`, wybór w `Save.floe.pals`), to, co się rusza (młyn, karuzela, gejzery, rakieta, sanki), rysuje `floe_fun.gd`, zasady sanek,
  gejzerów, windy i karuzeli są w `floe_round.gd` („what moves on the island”, „sledges”), miejsca sanek i mosty w `floe_layout.gd`. Plan z góry `tools/floe/plan.gd`, zrzuty nowości `tools/floe/fun_shots.gd -- <folder> choose2 choose3 sledge spout chute ...`.
- Ile trwa klatka na dużej wyspie (bez rysowania): `tools/floe/speed.gd`. Tonący lód rusza tylko rzeczami ze swojego kawałka (`FloeScenery._on`), nigdy całą wyspą.
- Poświata w ostatnim na krze: `scripts/world/floe/floe_glow.gd` (obwódka `assets/shaders/floe_glow.gdshader` przez `Penguin.overlay()`, miękki blask jako jeden MultiMesh), zrzut `tools/floe/fun_shots.gd -- <folder> glow`.
- Okno przed meczem ostatniego na krze: `floe_hud.gd` (`_make_choice()`), tryby na dużych obrazkach `scripts/ui/floe_modes.gd`. Ma zostać spokojne: nowe rzeczy chowaj w oknach za przyciskami, nie na tym ekranie.
- Zamiana broni w ostatnim na krze: `FloeRound.offer()` i `swap()`, przycisk w `floe_pad.gd`, zrzuty `tools/floe/swap_shots.gd`.
- Król Bałwanów w ostatnim na krze: zasady `scripts/world/floe/floe_boss.gd` (etapy, psoty, armaty; `targets()` = pingwiny, pomocnicy i Król), komputer `floe_boss_bot.gd` i `floe_imp_brain.gd`,
  wygląd Króla `floe_king.gd` (składany z części), znaki na śniegu, fala i armaty `floe_boss_view.gd`, arena `boss` w `floe_arena.gd`. Król i pomocnicy mają numery od 99 i nie ma ich w `actors`.
  Modele `tools/blender/floe_boss.py`, wyrównanie sił `tools/floe/boss_balance.gd -- [ile] [poziom] [lazy]`, zrzuty `tools/floe/boss_shots.gd -- <folder> choose tour acts ends sleep`, test `tests/test_floe_boss.gd`.
- Śnieżny Szlak: `scenes/trail.tscn`, `scripts/world/trail.gd` (krainy, kamienie, nagrody, światło każdej krainy), `scripts/ui/trail_hud.gd`, nagrody `Catalog.TRAIL`, zadania `Catalog.FLOE_TASKS`,
  kroki i zapis: `Save.trail_walk()`, `floe_tasks()`, `floe_did()`, `_trail_round()`. Nagroda ma przedrostek `gun_`, `smoke_`, `dance_`, `shout_` albo `glider_`, obrazek `assets/ui/<id>.png` i nazwę `NAME_<ID>`.
  Smugi `FloeSparks.SMOKES`, tańce `scripts/world/tricks/dances.gd` (nowy pingwin: uruchom `tools/trail/dance_fit.gd`, obrazki `tools/trail/dance_pictures.gd`), wyrzutnie `tools/blender/floe_outfits.py`, szafa `scripts/ui/floe_closet.gd`, zadania na ekranie `floe_tasks.gd`. Modele krain `tools/blender/trail_*.py`
  (ruchome części, para i skrzynia: `assets/models/trail/lands.json`), ikonki `tools/ui/make_ui.py trail`, zrzuty `tools/trail/shots.gd -- <folder> at:<krok> walk:<od>:<do> look:<x> closet:<strona> smoke:<id> choose card`.
- Szlak bez końca: pory okrążeń i pogoda `Trail.TIMES`, `_weather()`, rzeczy w skrzyniach `Catalog.TRAIL_MORE`, zaległe z minionych skrzyń `Save.floe.gifts`, medal `scripts/ui/trail_lap.gd`. Przemalowane wyrzutnie i lotnie:
  `scripts/world/floe/floe_dye.gd` (`DYES`, kolory liczone w grze z gotowego modelu), ich obrazki `tools/floe/pictures.gd -- - <id> ...`, karty nowych smug `tools/trail/smoke_pictures.gd` (oba pod Vulkanem, inaczej kolory są za ciemne).
- Lotnie w ostatnim na krze: ceny `Catalog.GLIDERS` (-1 = tylko ze szlaku), `Save.floe.glider` i `gliders`, ruch, iskry i dźwięk `scripts/world/floe/floe_glider.gd` (`KINDS`), sklepik w szafie, modele `tools/blender/floe_gliders.py`,
  obrazki na karty `tools/floe/pictures.gd`, zrzuty `tools/floe/glider_shots.gd -- <folder> <last|team|solo> <mapa|-> <lotnia> ...`.
- Przyjemność z biegania i rzucania w ostatnim na krze: ślizg i rozpęd w `floe_round.gd` (`SLIDE*`, `PACE`, `slides_well()` dla komputera), odrzuty, dźwięki trafień, zwolnienie i monety
  `scripts/world/floe/floe_feel.gd` (nowa wyrzutnia: wpis w `KICKS`), przechyły, ugięcia i śnieg na pingwinie `floe_actor.gd` i `assets/shaders/floe_snow.gdshader`, wibracje zawsze przez `Buzz.go()`,
  zrzuty `tools/floe/feel_shots.gd -- <folder> run slide kick:<wyrzutnia> coat last bowl cube ding row options`, test `tests/test_floe_feel.gd`.
  Kręgle i kopnięte kostki: `_bowl()` w `floe_round.gd` (nigdy nie rusza gracza), trafienie w głowę `FloeAim.on_head()` i sygnał `dinged`, serie `_series()` w `floe.gd`. Uderzenia w `tools/sounds/convert.py`: `BLOWS` (początek od razu, środek pasma dla głośników telefonu).
- Piłka nożna: `scenes/football.tscn`, `scripts/world/football.gd` (obraz), `scripts/world/football/` (zasady bez grafiki: `football_round.gd`, komputer `football_brain.gd`,
  boisko `football_pitch.gd`; superstrzały `football_shots.gd`: nowy pingwin musi mieć swój w `OF`, a własny latający przedmiot z bitwy w `FootballBall.THINGS`), `scripts/ui/football_*.gd`, liczby `Catalog.FOOTBALL_*`, ikonki `tools/ui/make_ui.py football`.
  Modele `tools/blender/football_*.py` i `stadium_<id>.py` (wspólne części: `stadium_snow.py`, `stadium_candy.py`), małe modele przez `FootballStadium.painted()`. Podgląd `tools/football/*_sheet.gd`,
  wyrównanie sił `tools/football/balance.gd`, zrzuty meczu `tools/football/shots.gd -- <folder> [stadion]`.
- Samochodziki: `scenes/kart.tscn`, `scripts/world/kart.gd` (obraz), `scripts/world/kart/` (zasady bez grafiki: `kart_round.gd`, komputer `kart_brain.gd`, trasa `kart_track.gd`),
  `scripts/ui/kart_*.gd` (`kart_pad.gd`: kierownica i gaz), liczby `Catalog.KART*`, `Save.kart`, ikonki `tools/ui/make_ui.py kart`. Kształt tras: `kart_shape.gd`, po zmianie
  `godot --headless --path . -s res://tools/kart/bake.gd` i budowa światów. Światy: `tools/blender/kart_{town,room,dino,space}.py` (wspólne: `kart_road.py`, `kart_soft.py`), gra czyta je w
  `kart_world.gd` (ruch po nazwach węzłów). Auta: `tools/blender/kart_cars.py`, `kart_cars_2.py`, `kart_car.gd`, obrazki `tools/kart/pictures.gd`. Rzeczy na drodze: `kart_things.py`.
  Kształty 21 tras, skróty (`cut`), mosty (`lifted`), kanion (`jump`) i przeszkody: `TRACKS` w `kart_shape.gd`; nowe światy: `kart_{village,mountain,carpet,desk,falls,bones,moon,station}.py`.
  Podwodna kraina: `kart_{reef,wreck,atlantis}.py`, wspólne rzeczy z dna morza `kart_deep.py`, jej drugie drogi `kart_sea_ways.py` (bąbelki wokół kamery: klucz `bubbles` w jsonie świata). Świat ma rysować najwyżej ok. 170 tys. trójkątów naraz.
  Zamek z duszkami: `kart_{pumpkins,hall,towers}.py`, wspólne dynie, duszki, mury, bruk, noc z księżycem i to, co wyskakuje na ostatnim kółku `kart_ghosts.py`, drugie drogi `kart_castle_ways.py`.
  Cukierkowa kraina: `kart_{milk,choco,cake}.py`, wspólne słodycze, wyspa i płoty `kart_sweets.py`, jej drugie drogi `kart_sweet_ways.py`. Nowa kraina: wiersze w `Catalog.KART_TRACKS` idą krainami (tyle kolumn ma okno `kart_tracks.gd`), obrazki tras `tools/ui/make_ui.py kart`.
  Drugie drogi (tyle samo czasu co główna): `WAYS` w `kart_shape.gd`, modele `tools/blender/kart_ways.py` (rzeczy świata, które na nich stoją, budowa sama pomija i wypisuje), znaki `_lay_signs()` w `kart.gd`.
  Po każdej zmianie trasy albo jazdy: `tools/kart/ways_balance.gd -- <trasa> ...` podaje nowe `quick`, wpisz je i upiecz. Zdjęcia: `world_sheet.gd -- <trasa> <folder> way:0,60` i `mover_shots.gd -- <folder> <trasa> way1 way2`, test `tests/test_kart_ways.gd`.
  Skrót to druga droga: `who.cut` (0 = główna, 1 = skrót, dalej drugie drogi, `track.sides`), a pytania do trasy (`at`, `way_at`, `slope_at`...) biorą `cut`. Przeszkody: `kart_mover.gd` (zasady), `kart_mover_actor.gd` (obraz), `tools/blender/kart_movers.py`; węzły świata `Late*` wyskakują na
  ostatnim kółku. Okno tras `scripts/ui/kart_tracks.gd`, zrzuty nowości `tools/kart/mover_shots.gd -- <folder> <trasa> movers cut finale`.
  Podgląd `tools/kart/*_sheet.gd`, Jazda (`_steer()`, `hop()`, `_wind()` w `kart_round.gd`; `turn` = dokąd patrzy nos, `way` = dokąd auto naprawdę jedzie), smugi `kart_wind.gd`, ślady opon `kart_marks.gd`,
  zrzuty driftu, trików i wiatru `tools/kart/drive_shots.gd -- <folder> [trasa] [auto]`, wyrównanie sił `tools/kart/balance.gd`, długość driftu i kolory iskier `tools/kart/drift_balance.gd`, zrzuty wyścigu `tools/kart/shots.gd -- <folder> [trasa] [auto] [pingwin]`, rodzaje materiałów `tools/kart/keys.gd`.
- Kariera samochodzików: zasady i liczby `scripts/world/kart/kart_career.gd`, `Save.kart.career` (`career_over()`, `buy_part()`, `new_season()`), mapa `scripts/ui/kart_career_map.gd` (współrzędne na obrazku 1600x900),
  `kart_stop.gd`, `kart_workshop.gd`, ikonki `tools/ui/make_ui.py career`. Mistrzowie to pingwiny `champ_<kraina>` (`species/champions.py`, `champions_2.py`), których nie ma w `Catalog.RARITY`; ich auta `tools/blender/kart_cars_3.py`, `kart_cars_4.py` (cena -1),
  dwie mapy: przystanki 0–16 i 17–29 (`FIRST`, `FINALS`, `map_of()`), sezon i przegrane osobno (`Save.career_at()`, `career_hard()`, `season2`), obrazki pucharów `tools/kart/pictures.gd -- cup_<kraina>`,
  puchary i śrubka `kart_prizes.py`. Cała kariera bez grafiki: `tools/kart/career_balance.gd -- <small|child|good> [ziarno] [ile]`, zrzuty `tools/kart/career_shots.gd -- <folder> choose map tools garage stop:<nr> meet:<nr> run:<nr> won:<nr> lost:<nr> back:<nr>`, test `tests/test_kart_career.gd`.
- Kariera bez końca: `KartCareer.plan(sezon, mapa)` i `at(przystanek, sezon)` (trasa albo arena, `back`, `sky`, `balloons`, `duel`), nagrody `PRIZES` (w `Catalog.KART_LOOKS` cena -1, nazwa `KART_LOOK_<ID>`, okno `scripts/ui/kart_prize.gd`), znaczki `kart_sign.gd`.
  Pod prąd: `KartTrack.new(id, true)`, górki i lampiony `kart_ramp.gd`; noc i zachód: `KartWorld.SKIES`. Bitwa na przystanku: statyczne `stop` w `kart_balloons.gd`. Przemalowane koła i tyły: `KartLook.DYES` (karty: `tools/kart/look_pictures.gd` pod Vulkanem),
  odznaka i cyfry: `tools/ui/make_ui.py season`. Zrzuty sezonu: `career_shots.gd -- <folder> season=2 map:6 prize look:<nr> pops:<nr> full`, kilka sezonów: `career_balance.gd -- child 1 75 4`, druga mapa: `child 1 60 1 1 <ile części>`.
- Warsztat z wyglądem auta: `scenes/kart_shop.tscn`, `scripts/world/kart_shop.gd`, `scripts/ui/kart_shop_hud.gd`, co auto może nosić `scripts/world/kart/kart_look.gd` (nowe auto: wpis w `OLD`, czyli które kolory się przemalowują), ceny `Catalog.KART_LOOKS`,
  `Save.kart.trims` i `looks`. Modele `tools/blender/kart_looks.py` (koła, tyły, pomieszczenie), miejsca naklejek i tyłów liczy `kart_stickers.py` (po każdej zmianie aut), obrazki `tools/ui/make_ui.py looks`,
  zrzuty `tools/kart/shop_shots.gd -- <folder> choose page:<rodzaj> try:<rodzaj>:<id> wear:<auto>:<rodzaj>=<id>,...`, wszystkie auta w jednym stroju `tools/kart/wear_sheet.gd`. Mechanik to pingwin `mechanic`, którego nie ma w `Catalog.RARITY`.
  Duch najlepszego przejazdu: `scripts/world/kart/kart_ghost.gd`, osobny plik dla każdej trasy, zrzut `tools/kart/ghost_shot.gd`. Test: `tests/test_kart_looks.gd`.
- Bitwa z balonikami: `scenes/kart_balloons.tscn`, `scripts/world/kart_balloons.gd` (obraz), zasady `scripts/world/kart/kart_melee.gd`, auto `kart_fighter.gd`, komputer `kart_hunter.gd`, arena `kart_arena.gd`
  (kąt: sin = x, cos = z, skręt w prawo zmniejsza kąt), wygląd auta z balonami `kart_fighter_actor.gd`, `scripts/ui/kart_balloons_hud.gd`, `kart_radar.gd`, ceny aren `Catalog.KART_ARENAS`, `Save.kart.balloons`. Areny: `tools/blender/kart_arena*.py`
  (piszą też `assets/models/kart/arenas.json`: mapa wysokości, ściany, miejsca, sieć dróg), podgląd `tools/kart/arena_sheet.gd`, wyrównanie sił `tools/kart/balloon_balance.gd -- <arena> [poziom] [solo|team] [ile]`,
  areny krain z drugiej mapy (`kart_arena_{candy,sea,castle}.py`) mają wspólny plan `kart_arena_plan.py` (gdzie tunel, mostek, oczko i skocznie), jedna arena: `tools/blender/build.sh "kart_arena.py candy"`, okno z arenami to `kart_tracks.gd` (`arenas`),
  zrzuty `tools/kart/balloon_shots.gd -- <folder> <arena> <solo|team> choose 3 aim pop end card`, test `tests/test_kart_balloons.gd`.
- Piracki galeon: `scenes/sea.tscn`, `scripts/world/sea.gd` (obraz), `scripts/world/sea/` (zasady bez grafiki: `sea_voyage.gd`, statki i liczby `sea_ship.gd`, mapa świata `sea_chart.gd`,
  zawody pingwinów `sea_crew.gd`: nowy pingwin musi mieć swój w `JOBS`), chodzenie po pokładzie `sea_deck.gd`, wygląd statku `sea_ship_actor.gd`, `scripts/ui/sea_*.gd`, ceny `Catalog.SHIPS`, `Save.sea`.
  Fale liczą tak samo `sea_waves.gd` i `assets/shaders/sea_waves.gdshaderinc` (zmieniaj oba naraz). Modele: `tools/blender/sea_{ships,rivals,crew,creatures,things,islands,scenery}.py`
  (wspólne: `sea_hull.py`, `sea_land.py`, `sea_harbor.py`), wybrane: `tools/blender/build.sh "sea_islands.py harbor"`; miejsca na pokładach i mapy wysp: `assets/models/sea/*.json` (nie edytuj).
  Po zmianie wysp albo `sea_chart.gd`: `godot --headless --path . -s res://tools/sea/bake_shore.gd`. Podgląd `tools/sea/*_sheet.gd`, zrzuty `tools/sea/shots.gd`, karty statków `tools/sea/pictures.gd`,
  ikonki `tools/ui/make_ui.py sea`, wyrównanie sił `tools/sea/balance.gd`, materiały `tools/sea/keys.gd`.
- Bitwy galeonu: rodzaje strzałów `scripts/world/sea/sea_ammo.gd` (`KINDS`), ich wygląd, fajerwerki i pierścień celowania `sea_blasts.gd`, salwy, beczki z fajerwerkami (`boom`), taranowanie (`rammed`) i statki, które płyną z nami
  (stan `friend`) w `sea_voyage.gd`, celowanie z pokładu (stan `gun` w `sea.gd`), lot kapitana `sea_flight.gd`. Abordaż: zasady bez grafiki `sea_boarding.gd`, obraz `sea_boarding_view.gd`, mapa chodzenia po wrogim pokładzie w `rivals.json` (`walk`, pisze `sea_rivals.py`),
  flagi `Save.sea.flags`, modele `tools/blender/build.sh "sea_things.py sword boom heap white trophy_<statek>"`, przyciski `tools/sea/icons.gd` (pod Vulkanem), zrzuty `tools/sea/shots.gd -- <folder> galleon "ammo gun boom beaten board:<statek>[:far] weigh"`, test `tests/test_sea_battle.gd`.
- Stocznia i nowe okręty galeonu: ceny `Catalog.SEA_PARTS`, `SEA_LOOKS`, zapis `Save.sea.parts/looks/wear` (`buy_sea_part()`, `buy_sea_look()`), okno `scripts/ui/sea_yard.gd`, strój na modelu `scripts/world/sea/sea_look.gd` (węzły `Sail*`, `Balloon`, `Flag0`, `Figure`, `Planks`;
  gdzie na płótnie jest który żagiel: `cloths` w `ships.json`), figury `tools/blender/sea_figures.py`, płótna, flagi i ikonki `tools/ui/make_ui.py yard`. Statki gracza `sea_ships_2.py`, spotykane `sea_rivals_2.py` i `sea_rivals_3.py`; co który umie: `rams`, `steam`, `breaks`, `flies`, `hides` w `sea_ship.gd`
  (`_soar()`, `_break_ice()` w `sea_voyage.gd`). Nowy statek gracza: `OWN`, `ROOMS`, `HATCH`, `Catalog.SHIPS`, `SHIP_*`; nowy przeciwnik: `RIVALS`, `HOMES`, `SeaAmmo.RIVALS`, `SeaBoarding.AGAIN`, `FRIENDS`.
  Zrzuty `tools/sea/yard_shots.gd -- <folder> <statek> "choose page:<strona> try:<rodzaj>:<id> wear:<rodzaj>=<id>,... sea"`, przeciwnik z bliska `tools/sea/shots.gd -- <folder> galleon show:<statek>`, test `tests/test_sea_yard.gd`.
- Kraken w galeonie: zasady `scripts/world/sea/sea_kraken.gd` (`state`, `DENS`, psoty `prank()`, `happened`), obraz `sea_kraken_actor.gd`, macka `sea_arm.gd` (`POSES`: kąty takie same jak w `assets/shaders/sea_arm.gdshader`), czerwone pola `sea_mark.gdshader`, atrament `scripts/ui/sea_ink.gd`,
  w `sea.gd` `_on_kraken()` i stan `five` (piątki), strzał `kraken` w `SeaAmmo` tylko po wygranej (`Save.sea.kraken`), figura `kraken` bez ceny (-1). Modele `tools/blender/sea_kraken.py`, zrzuty `tools/sea/kraken_shots.gd -- <folder> <statek> "den wake slap:60:28 ink wave dizzy lift beaten five:60 friend call:43"`,
  test `tests/test_sea_kraken.gd`.
- Morskie niespodzianki: zasady `scripts/world/sea/sea_wonders.gd` (`kind` dolphins, rainbow, whirl; `state` away, there, ride, end; `riding()` = statek jest niesiony i `voyage.paused`, wtedy `me.high` i `me.steep`), obraz `sea_wonders_view.gd`, lej wiru: `SeaWaves.whirl` i `sea_whirl()`
  w `sea_waves.gdshaderinc` (zmieniaj oba naraz), piana w `sea_water.gdshader`, w `sea.gd` `_on_wonder()`. Piracka sława: `Catalog.SEA_FAME`, `SEA_FOAMS`, `sea_rank_gives()`, `Save.add_sea_fame()`, `next_medal()`, w `sea.gd` `_fame("...")`, medal `scripts/ui/sea_medal.gd`, awans `sea_promotion.gd`,
  okno `sea_fame.gd`, bąbelki za statkiem `sea_foam.gd` (kształty z `FloeSparks.SMOKES`). Zrzuty `tools/sea/wonder_shots.gd -- <folder> <statek> "deck dolphins:20:50 rainbow:40 whirl:60:60 medal:<gwiazdki>:40 foam:<id>:60"` albo `fame:<gwiazdki>`, test `tests/test_sea_wonders.gd`.
- Sztorm i żagle galeonu: zasady `sea_storm.gd` (`SeaStorm`: `state` away, near, in, over; przed `voyage.step()` ustaw `storm.clock`), deszcz, chmura, piorun i tęcza `sea_gale.gd`, wysokie fale `SWELL`, `CROSS` i `storm` w obu plikach z falami
  (`SeaWaves.height()` = wysokość wody, `land()` = spokój przy wyspach), żagle falują w `sea_sail.gdshader` (węzły `Sail*`), ich rozmiar: `big()` w `sea_hull.py` i `sea_rivals.py`. Zrzuty `tools/sea/shots.gd -- <folder> galleon storm`.
- Galeon na lądzie: zasady `scripts/world/sea/sea_land.gd` (`PLAYS`: co jest do zabawy na której wyspie), obraz i zabawy `sea_land_view.gd` (współrzędne modelu wyspy), gwiazdki `Save.sea.stars`,
  zrzuty `tools/sea/shots.gd -- <folder> galleon "land treasure help plays" 4 "palm_a"`.
- Galeon pod pokładem: zasady `scripts/world/sea/sea_rooms.gd` (`ROOMS`: pokoje statku, `HATCH`: gdzie jest klapa), obraz i zabawy `sea_below.gd`,
  modele `tools/blender/sea_rooms.py`, zrzuty `tools/sea/shots.gd -- <folder> galleon "below do" 4` (bez `do` same pokoje).
- Fabryka wynalazków: `scenes/factory.tscn`, `scripts/world/factory.gd` (palce, kamera, wskazówki), `scripts/world/factory/` (zasady bez grafiki: `factory_works.gd`, rzecz `factory_thing.gd`;
  maszyny, przepisy, ceny, gwiazdki i hale: `factory_book.gd`; obraz hali `factory_view.gd`: taśmy, towary i ramiona jako MultiMesh; klienci i robotnicy `factory_yard.gd`; poligon `factory_range.gd`),
  `scripts/ui/factory_*.gd`, `Save.factory`, ikonki `tools/ui/make_ui.py factory`. Modele `tools/blender/factory_*.py` (towary to `good_<id>`, maszyny `<id>`, wynalazki `<id>` i `mini_<id>`), obrazki na karty
  `tools/factory/pictures.gd`, podgląd `tools/factory/sheet.gd`, zrzuty `tools/factory/shots.gd -- <folder> "start built busy plan big range windows"`, materiały `tools/factory/keys.gd`.
- Pingwinie stado: `scenes/flock.tscn`, `scripts/world/flock.gd` (palec, kamera, dźwięki), `scripts/world/flock/` (zasady bez grafiki: `flock_run.gd`, droga `flock_road.gd`, rzeczy na drodze `flock_item.gd`,
  komputer `flock_brain.gd`; obraz: `flock_view.gd`, tłum jako MultiMesh `flock_crowd.gd`, krainy `flock_world.gd`, finały `flock_finale.gd`), `scripts/ui/flock_hud.gd`, liczby `Catalog.FLOCK_*`, `Save.flock`, ikonki `tools/ui/make_ui.py flock`.
  Modele `tools/blender/flock_*.py`, malutkie pingwiny `tools/blender/tiny.py` (nowy pingwin musi mieć swojego: `tools/blender/build.sh "tiny.py <id>"`; rusza nimi `assets/shaders/flock.gdshader`),
  podgląd `tools/flock/sheet.gd` i `crowd_sheet.gd`, zrzuty biegu `tools/flock/shots.gd`, wyrównanie sił `tools/flock/balance.gd`, czas klatki `tools/flock/speed.gd`.
- Ratunku, tulasy!: `scenes/hugs.tscn`, `scripts/world/hugs.gd` (palec, kamera, dźwięki), `scripts/world/hugs/` (zasady bez grafiki: `hugs_round.gd`, liczby bałwanków, mocy i śnieżynek `hugs_book.gd`, gdzie co stoi `hugs_field.gd`, komputer `hugs_brain.gd`;
  obraz: `hugs_view.gd`, tłum i wszystko, czego jest dużo, jako MultiMesh `hugs_many.gd`, śnieżek i iskier `hugs_bits.gd`, olbrzymy `hugs_giant.gd`, krainy `hugs_land.gd`), `scripts/ui/hugs_*.gd`, ceny `Catalog.HUGS_*`, `Save.hugs`, ikonki `tools/ui/make_ui.py hugs`.
  Skrzynia: losowanie `_draw_prize()` i `prize` w `hugs_round.gd` (runda czeka do `prize_over()`), widowisko `scripts/ui/hugs_prize.gd`, zrzut `chest:<1-3, 4 = złota>:<klatki>`; ruch klatka po klatce: `row:<sekunda>:<ile>`.
  Nowy pingwin: jego sposób rzucania musi być w `HugsBook.THROWN`. Modele `tools/blender/hugs_{snowmen,giants,things,lands}.py` (bałwankami rusza `assets/shaders/hugs.gdshader`), podgląd `tools/hugs/sheet.gd` i `land_sheet.gd`,
  zrzuty `tools/hugs/shots.gd -- <folder> [land:<kraina>] [who:<gatunek>] [friend:<gatunek>] [all:<gwiazdki>] start 20 60 cards super giant:<s> won end lands parts`,
  wyrównanie sił i czas kroku `tools/hugs/balance.gd -- [zręczność 0-1] [kraina] [poziom] [ile] [ulepszenia 0-5]`, test `tests/test_hugs.gd`.
  Jasność krain oceniaj tylko pod Vulkanem (`mesa-vulkan-drivers`): bez niego wszystko wychodzi prześwietlone.
- Pingwinia budowa: `scenes/site.tscn`, `scripts/world/site.gd` (palce, kamera, dźwięki), `scripts/world/site/` (zasady bez grafiki: plac i zlecenia `site_game.gd`, maszyny `site_machine.gd`, siatka ziemi `site_ground.gd`,
  klocki domów z własną fizyką `site_blocks.gd`, plany domów z liter `site_plans.gd`; obraz: `site_view.gd`, `site_machine_actor.gd` (ramiona, gąsienice, siłowniki), `site_blocks_view.gd`, `site_ground_view.gd`, stawianie domu `site_crane.gd`),
  `scripts/ui/site_*.gd`, ceny `Catalog.SITE_*`, `Save.site`, a cały plac w osobnym pliku `user://site.dat`. Modele `tools/blender/site_*.py` (wspólne: `site_clay.py`; miejsca i rozmiary: `machines.json`, `things.json`, nie edytuj),
  podgląd `tools/site/sheet.gd` i `machine_sheet.gd`, ikonki `tools/site/pictures.gd` i potem `tools/ui/make_ui.py site`, zrzuty `tools/site/shots.gd -- <folder> car:<maszyna>[:klatki] near:<plac>:<maszyna>[:klatki] pool find:<n> build:<dom>:x,z:<części> plan:<dom>:x,z garage card`,
  obracanie i celowanie: `look`, `rise`, `mark` w `site_machine.gd` (`_aim()`: to, co robi przycisk, musi zgadzać się ze znacznikiem), rysunek znacznika `scripts/ui/site_aim.gd`, zrzut `turn:<stopnie>:<wysokość 0-1>[:<klatki>]`,
  nowe domy pocięte na klocki: `tools/blender/site_break.py` (po każdej zmianie `site_town*.py`; pisze `c_<dom>.glb`, `breaks.json` i `i_<dom>.glb`: mury i podłogi części na dźwigu; pełne ściany cięć liczy `site_solid.py`, podgląd `tools/site/inside_sheet.gd -- <plik.png> <built|under|broken> <dom> ...`), dom nietknięty (`Ruin.whole`) rysuje się w całości; zrzut `new:<plac>:<dom>:<klatki>`,
  domy gdziekolwiek (stałych placów nie ma, decyzja autora): `SiteGame.add_lot()`, `has_room()`, `room_near()` (stan `gone` = wolne, numeru używa następny dom, w `lots` nic nie usuwaj), widok z góry `site_planner.gd` i stany `plan`, `build`, `show` w `site.gd`, lista domów `SitePlans.TOWN`, modele `site_town_2.py`, `site_town_3.py`; drobiazgi to też `KINDS` z polem `decor` (`site_decor.py`, `toss()`), zrzut `house:<dom>:x,z bag:<strona>`,
  zabawki z worka (beczki, rampy, domino...): zasady `site_toys.gd` (`KINDS`; `slope()` = ten sam łuk co w modelu), obraz `site_toys_view.gd`, okno `scripts/ui/site_bag.gd`, modele `f_<id>` w `tools/blender/site_fun.py`, skoki: `_rise()`, `_sail()` w `site_machine.gd`,
  zrzuty `toy:<rodzaj>:x,z,kąt put:<rodzaj> light:<nr>:<klatki> push:<nr>:x,z:<klatki> bag`,
  woda w dołkach: `site_water.gd` (`Pool`: jeden dołek = jeden poziom; `pour()`, `depth()`, `top()`; zmiany ziemi przychodzą przez `SiteGround.moved`), obraz `site_water_view.gd` i `assets/shaders/site_water.gdshader`, magnes i straż na końcu `site_machine.gd` (blok w magnesie ma stan `HELD`, zabawka `held`), zrzuty `hole:x,z:<promień>:<m3> grab:<klatki> face:x:z:<stopnie>`,
  szalone maszyny (robot, odkurzacz, śnieżna kula, monster): zasady `site_crazy.gd` (liczby trzyma `site_machine.gd`), wciągnięty blok ma stan `GONE` i wraca przez `SiteBlocks.throw()`, zrzuty `act:<x>:<y>:<klatki jazdy>:<klatki z guzikiem>`,
  noc: `site_night.gd` (`SKIES`: dzień, zachód, noc; `_find()`: co świeci, prawdziwe światło ma tylko kilka najbliższych lamp), szyby domów to w modelach rodzaj `lit` (`site_clay.py`: punkty bez alfy) i `assets/shaders/site_paint.gdshader`,
  gwiazdy i księżyc `scripts/world/night_sky.gd` (wspólne z autkami), zrzut `night:<0-1>`,
  miasteczka do zburzenia (`Save.site.mode` = `town`, plik `user://town.dat`): układ `site_towns.gd`, wybór trybu `scripts/ui/site_modes.gd`, zrzuty `town:<nr> flat:<ile domów zostaje> modes card`,
  „Moje miasto” (`own`): kopia z `SiteGame.own_town()` (`site.dat`, a gdy tam nic nie zbudowano, `mytown.dat`), nigdy jej nie zapisuj; zrzut: `own` po `house:...`,
  ile trwa burzenie: `tools/site/balance.gd -- [maszyna ...]`, test `tests/test_site.gd`.
- Pingwini superbohaterowie: `scenes/hero.tscn`, `scripts/world/hero.gd` (palce, kamera, dźwięki), `scripts/world/hero/` (zasady bez grafiki: miasto `hero_city.gd`, ruch bohatera `hero_body.gd`, auta `hero_traffic.gd`, rybki, kółka i moce `hero_game.gd`,
  liczby i bohaterowie `hero_book.gd`; obraz: miasto zlane w kwartały `hero_town.gd`, reszta `hero_view.gd`, bohater `hero_actor.gd`, stroje na każdego pingwina `hero_suit.gd`), `scripts/ui/hero_{pad,hud}.gd`, `Save.hero`, ikonki `tools/ui/make_ui.py hero`.
  Modele `tools/blender/city_{houses,street}.py` (wspólne `city_kit.py`), korona i lód na ramionach `hero_wear.py`, malowane stroje `tools/ui/make_suits.py`, portrety `tools/hero/pictures.gd`. Nowy bohater: wpisy w `HeroBook` i `HeroSuit.SUITS`, stan ruchu w `hero_body.gd`, poza w `hero_actor.gd`,
  `HERO_<ID>`, strój `suit_<id>.png`. Podgląd (wszystko pod Vulkanem) `tools/hero/sheet.gd`, `town_sheet.gd`, `suit_sheet.gd -- <plik.png> <bohater...> <gatunek...>`, `folk_sheet.gd`, zrzuty `tools/hero/shots.gd -- <folder> choose card:<bohater> <bohater>:<klatki>[:x,y,z,kąt][:hold,fast,swing,row,side,weigh...]`,
  zrzut pomagania `deed-<kitten|gang|balloon|fire|granny>[-with|-<nr łobuza>]`, `helps=<serduszka>`, ile rysuje każda rzecz `tools/hero/weigh.gd` (cel: do ok. 260 tys. trójkątów), materiały `tools/hero/keys.gd`, test `tests/test_hero.gd`.
  Późniejsi bohaterowie (część „the five later heroes” w `hero_body.gd`, moce „what the later heroes throw” w `hero_game.gd`): `run` (Błyskawica, `bolt`), `leap` (Wielki Puch, `puff`: `_bounce_up()`), `boost` (Robo-Ping, `robo`), `soar` (Nocny Dziób, `night`: stan `soar`), `portal` (Magik, `magic`: stan `blink`, `portal_goal()` = to samo miejsce co kółko).
  Ich rzeczy rysuje `_show_thrown()`, `lightning()` i `portal()` w `hero_view.gd`, hełmy i dodatki (`x_jetpack`, `x_capewing`...) `hero_wear.py`; kto nosi jaki strój obok gracza: `HeroBook.others()`. Zrzut mocy klatka po klatce: `power,soon`.
  Sterowanie: `HeroBody.look_along(obrót, pochylenie kamery)` ustawia `view` i `rise`, `ahead()` = dokąd leci (kółko `pad.spot`), `LEVEL` = pochylenie kamery, przy którym leci poziomo. W locie kamera nie pochyla się sama (`_see()` w `hero.gd`), a na linie kiwa się tylko `_nod`, bo inaczej sama by sterowała.
  Lina: `_rope()` (długość `_long`, zanurkowanie `_dive`) i `_swing()`; zrzut lotu w górę albo w dół: `look-0.6`, `look0.6`.
  Pomaganie i łobuzy: zasady `hero_deeds.gd` (`Deed`: `state` wait, with, done; `Rascal`: busy, dizzy, bye, gone), obraz `hero_folk.gd`, modele `tools/blender/hero_folk.py` (`r_*` łobuzy, `f_*` mieszkańcy i żuk, `x_*` dodatki do strojów; rozmiary `folk.json`), znaczki na ekranie `scripts/ui/hero_mark.gd`.
  Żuk `hero_beetle.gd`, fala i strumień wody `hero_wave.gd` z `assets/shaders/hero_wave.gdshader`. Bohater otwiera się za rybki (`fish`) albo serduszka (`helps`) w `HeroBook.HEROES`; okrągłe obrazki `tools/hero/pictures.gd -- f_<kto>`.
  Roboty: `HeroBook.ROBOTS` i `CRYSTALS`, zasady `hero_body.gd` (`robot`, `machine`, `board()`, `leave()`, `shift()`; sposób ruchu `way()` z `beast_way` i `machine_way`: `crawl`, `stomp` (skok i `pound`), `charge` (szarża, tupnięcie = `Quake`), `glide` (rekin: pływa w powietrzu, `biting()`), `prowl` (tygrys: trzy skoki, `pouncing()`), `jet`, `drive`, `hover` (poduszkowiec: `floats()`, fala = `Quake.water`), `ride` (motocykl: wjeżdża na ściany `climbs()`, po wodzie tylko rozpędzony), `drill` (stan `dig`: pod ulicą i pod domami); koła i gąsienice: `rolls()`) i część „robots” w `hero_game.gd` (wezwanie, rakiety, kule śniegu i pocisk `Rocket`, ostrza ze światła `Blade`), podskakujące auta `HeroTraffic.toss()`, wybór z kilku robotów `robots` w `hero_pad.gd` (ostatni: `Save.hero.robot`, wygląd `scripts/world/hero/robots/robot.gd` (wspólne) i `robots/<id>.gd`
  (`shape` 0 = zwierzak, 1 = pojazd; części składa `_fold()`, `_place()` albo `_blend()`, chód i łapy: `_stand()`, `_round()`, `_bend()`), modele `tools/blender/hero_robots.py`, podgląd `tools/hero/robot_sheet.gd -- <plik.png> spider <0-1>[:<kąt>[:<pochylenie>]] ...` (jeden kształt = obrazek na kartę `robot_full_<id>.png`), zrzuty w `tools/hero/shots.gd`: `robot-beast[-<robot>]`, `robot-machine[-<robot>]`, `robots`, `call`, `shift`, `quiet`, `gems=<ile>`, `card:<robot>`, test `tests/test_robots.gd`.
  Gromotron (`HeroBook.MECH`, sposób ruchu `giant`): model i kabina `tools/blender/hero_mech.py`, obraz `robots/mech.gd` (`joined` = ile części już jest, `act_out()` w filmie), miecz, pięść i promień `_mighty()` w `hero_game.gd`.
  Filmy: `scripts/world/hero/hero_film.gd` (lista ujęć `_plan_mech()`, `_plan_robot()`; same obrazy, gra stoi), kiedy lecą: `_call()` w `hero.gd`, `Save.hero.calls` i `films`, zrzuty `film:<robot>[:<co ile klatek>[:<od>[:<do>[:weigh]]]]`, test `tests/test_mech.gd`.
  Wielcy przeciwnicy: zasady `hero_villains.gd` (`KINDS`: części i zdrowie, `Villain.state` come, walk, aim, do, open, beaten, `Mark` = czerwone pole), obraz `hero_villain_view.gd` i `villains/<id>.gd` (wspólne `machine.gd`; część, która odpadła, znika z `_parts`, więc najpierw `who.has()`), film `hero_foe_film.gd`,
  pasek `scripts/ui/hero_foe_bar.gd`, `Save.hero.foes`, modele `tools/blender/hero_foes.py`, buzie `tools/hero/pictures.gd -- foe_mors foe_baron foe_queen`, podgląd `tools/hero/foe_sheet.gd -- <plik.png> machine_mors:-0.5 ...`, zrzuty w `tools/hero/shots.gd`: słowo `foe-<mors|frost|gull>[-<psota>|open[-<ile części odpadło>]]`, filmy `foe:<id>:<come|end>[:<co ile klatek>]`,
  ile trwa walka: `tests/test_foes.gd -- <bohater albo robot> ...`.
  Tajna baza: `scenes/hero_base.tscn`, `scripts/world/hero_base.gd` (stroje, garaż, ekipa, co robi dotknięcie: `goals`; świat jest 1,25 raza większy niż modele, roboty stoją w swoim rozmiarze), `scripts/ui/hero_base_hud.gd`, roboty i manekiny, na które nikt nie patrzy, to jedna bryła `scripts/world/hero/hero_still.gd`,
  płaska podłoga dla robotów `hero_hall.gd`, modele `tools/blender/hero_base.py` (wymiary i droga zjeżdżalni powtórzone w skrypcie), ekipa `Save.hero.crew` i `HeroBook.crew()` (bierze ją też film Gromotrona), wyjście z robotem: statyczne `arrive` w `hero.gd`. Nowy bohater dostaje gablotę sam (odstęp `CASE`, kąt `case_turn()`; manekiny bez mrugających oczu: `_plain()`).
  Zrzuty `tools/hero/base_shots.gd -- <folder> [gems=<n>] [fish=<n>] [helps=<n>] all slide suit-<nr> robot-<nr> shift-<nr> mech list all:60:weigh`, materiały `tools/hero/keys.gd -- base`, test `tests/test_hero_base.gd`.
  Przytrzymany guzik mocy: zasady `hero_might.gd` (`press()`, `release()`, `drop()`; `charge` 0–1, `STREAMS` = moc bez końca, reszta ładuje; `burst()` = co robi naładowana moc), obraz i dźwięki `hero_might_view.gd` z `assets/shaders/hero_aura.gdshader`,
  lecące rzeczy z `might` > 0 w `hero_game.gd`, kometa `body.mega`, siła na wielkich przeciwników `villains.boost`, fruwające łobuzy `HeroDeeds.blow` i `_sail()`, wielka banda `Deed.big` i `CROWD`, zwolnienie czasu `_slow` i nauka `Save.hero.held` w `hero.gd`. Nowy bohater: wpis w `burst()` albo `STREAMS`.
  Zrzuty w `tools/hero/shots.gd`: `<bohater>:8:stand,deed-gang-0,crowd,might5` (trzymanie, puszczenie, co 5 klatek), walki z przytrzymaniem `tests/test_foes.gd -- held <bohater>`, test `tests/test_hero_might.gd`.
  Sława miasta: `Catalog.HERO_FAME`, `HERO_TRAILS`, `HERO_GLORY`, `hero_rank_gives()` (próg odznaki wspólny z piratami: `sea_rank_need()`), `Save.hero.fame/medal/trail` (`add_hero_fame()`, `next_hero_medal()`), w `hero.gd` `_fame("...")` i `_medal()`, okno `scripts/ui/hero_fame.gd`, odznaka i awans wspólne z piratami (`family` w `SeaMedal`, `SeaPromotion`), smuga `SeaFoam.follow()`.
  Dumne miasto: `scripts/world/hero/hero_glory.gd` (plakaty, pomnik `assets/shaders/hero_statue.gdshader`, kibice, fajerwerki, balon; nowa przeszkoda w mieście: `HeroCity.stand()`), odznaki, plakaty i obrazki `tools/ui/make_glory.py` (nowy bohater: wpis w `HEROES`).
  Zrzuty w `tools/hero/shots.gd`: `medal=<n> trail=<id> fame promote:<klatki> see:<bohater>:<oko x,y,z>:<na co patrzy x,y,z>[:<gdzie stoi bohater>]`, test `tests/test_hero_fame.gd`.
- Zimny start: silnik potrafi stanąć na zawsze, gdy nowy rodzaj materiału pojawia się zaraz po wczytaniu modeli. `ShaderWarm.run()` (`scripts/core/shader_warm.gd`)
  szykuje shadery przed modelami; nowy rodzaj materiału w piłce dopisz w `KINDS` (`tools/football/keys.gd` je wypisze).
- Płynność: `scripts/core/smooth.gd` (`Game.smooth`) sam zmniejsza ostrość 3D, gdy telefon nie nadąża. Licznik klatek: hasło „klatki” w tym samym polu co tajne hasło autora.
- Moce na zjeździe: `Catalog.POWERS`, `slide.gd` (część „powers”), podwodny świat `slide_deep.gd`, kupowanie w `shop.gd` (strona `slide`).
  Śmigłowiec, balony, wieloryb, kula, pociąg, rybka i ufo: zasady i obraz `scripts/world/slide/slide_powers.gd` (`BIG` = niesie pingwina, tylko jedna naraz), modele `tools/blender/slide_powers.py` (`T_<id>` = to, co leży w bańce), ikonki `tools/ui/make_ui.py slide`,
  zrzuty `tools/slide_powers.gd -- <folder> [at:<klimat>] <moc>[:<klatki>,-<klatki po końcu>] shop`, test `tests/test_slide_powers.gd`.
- Warsztat i sprzęt na zjeździe: `Catalog.SLIDE_GEAR`, `SLIDE_PARTS`, `Save.slide` (`buy_gear()`, `slide_part()`), wygląd, siedzenie i cechy `scripts/world/slide/slide_gear.gd` (`SEATS`), okno `scripts/ui/slide_workshop.gd`, modele `tools/blender/slide_gear.py`,
  obrazki `gear_<id>.png` i `slide_room.jpg` (`tools/ui/make_ui.py slide`), zrzuty `tools/slide_gear.gd -- <folder> [who:<gatunek>] [at:<klimat>] <sprzęt>[:<klatki>] choose:<sprzęt> end:<sprzęt> work:<sprzęt>[:try] parts`, test `tests/test_slide_gear.gd`.
- Mocny start i prędkość na zjeździe: `count_down()`, `dashing()`, `mighty()`, `_dash_over()` w `slide.gd`, `SlideTrack.quick`, `pace()` (prawdziwa prędkość; `speed_at()` = bez ulepszeń) i `_thin_out()` (rzadsze bałwany), licznik `scripts/ui/speed_dial.gd`,
  zrzuty `tools/slide_start.gd -- <folder> [parts:<start>,<prędkość>] [at:<klimat>] choose count:<klatki> dash:<metry> cruise:<metry> end parts`, test `tests/test_slide_start.gd`.
- Pęd na zjeździe: co widać i słychać `scripts/world/slide/slide_rush.gd` (`WINDY`, `HOT`, `SONIC` = m/s: wiatr, iskry i ślad, kometa z hukiem; `assets/shaders/slide_comet.gdshader`). Wielki moment nie hamuje: `carry` i `_wanted()` w `slide_moments.gd`,
  wyjątki `holds()` (lufa armaty) i `limit()` (ciasny lejek), nadwyżka po wyjeździe `_rush` w `slide.gd`, a `_stride` pilnuje, by szybki pingwin nie przeskakiwał rzeczy. Armata: `stop`, `wait`, `beats`, `posture()` w `moments/cannon.gd`, guma `slide_gun.gdshader`,
  zrzuty `tools/slide_speed.gd -- <folder> cannon:<klimat>[:<klatki>] fast:<klimat>[:<m/s>]`, test `tests/test_slide_speed.gd -- tiers <moment>`.
- Turbo w wielkich momentach: próg `TURBO`, `_turbo()`, `_ring()`, `BONUS_FAST` w `slide_moments.gd`; w `slide_moment.gd` „a turbo run”: `wild()`, `lights()` (świecący lód, `assets/shaders/slide_light.gdshader`), `rings()`, `_change()` (dodatkowe `events`), `lift()`, `glide()`,
  a gdy sama droga jest inna: `has_twin()` (pętla). Monety i światło czekają schowane (`ready_fast()` w `slide_track.gd`), nowy moment: `coins()` pyta o `turbo`. Zrzuty `tools/slide_speed.gd -- <folder> <moment>:<klimat>[:<0-1>,...] cannon:<klimat>:<klatki>:fast fork:<klimat>:<0-1>:left`,
  test `tests/test_slide_speed.gd -- turbo=<moment>`.
- Muzyka: `scripts/core/music.gd` (`Game.music.play("menu_song")` w `_ready()` sceny; cichnie przy radiu i jajku; głośność w `SONGS`), pliki
  `assets/sounds/*_song.ogg` z PixelLaba (`create_music`, `make_music_loop`, część „loop” w mono).
- Tajne hasło autora do testów (opcje, pięć stuknięć w numer wersji): `options.gd`, `Save.open_everything()`. Nie wspominaj o nim w „Co nowego”.
- Codzienność: `Save.daily` (zadania, `Save.progress(rodzaj, ile)` po każdej czynności), okno `scripts/ui/daily_window.gd`,
  skarb `scripts/world/treasure.gd`, znaleziska `Catalog.FINDS` i `tools/blender/treasure.py` (obrazki: `tools/shop_pictures.gd`).
- Nowy pingwin: `SPECIES` w `tools/blender/species/` (nowy plik dopisz w `penguins.py`), `Catalog.RARITY` i `PITCH`, `NAME_*` w tłumaczeniach, potem `tools/portraits.gd`.
- Ekran gry: `scripts/ui/hud.gd`. Postęp: `scripts/core/save.gd` (przy zmianie znaczenia danych podbij `VERSION`).

**Uwaga na wywalanie gry:** w wersji na telefon użycie usuniętego węzła (albo `null`) zamyka całą grę, choć w testach to tylko „SCRIPT ERROR”.
Tween ruszający węzłem twórz na nim (`node.create_tween()`), a przed użyciem zapamiętanego węzła sprawdź `is_instance_valid()`.
Pingwiny z zatoki nie są kasowane: `enclosure._to_igloo()` tylko je chowa. Typowany argument albo zmienna (`who: Resident`) też wywraca się na
skasowanym węźle, zanim dojdzie do `is_instance_valid()`.

## Aktualizacje gry

Numer wersji to najnowszy nagłówek w `docs/CHANGELOG.md`. Wersji w `project.godot` i `export_presets.cfg` nie ruszaj przy zwykłym
wydaniu, bo wymusi to pełne APK.

`scripts/core/updater.gd` (z Fun of War): po wypchnięciu na `main` CI publikuje wydanie `nightly`, a gra pobiera samą paczkę
`game.pck`. Samo pobieranie robi `scripts/core/update_fetch.gd` (`Game.fetch`): tylko zmienione pliki, po kawałku, wznawia po zerwaniu; ten plik można
zmieniać zwykłym wydaniem. `updater.gd` tylko wczytuje paczkę przy starcie. `tools/ci/steady_imports.py` (w `tools/build.sh`) dba, by te same modele
miały w każdym wydaniu te same bajty: bez tego każda aktualizacja waży tyle co cała gra.
`tools/ci/keep_old.py` zostawia modele z poprzedniego wydania, gdy różnią się tylko zaokrągleniem (każdy serwer CI liczy odrobinę inaczej). Przy zmianie `project.godot`, `export_presets.cfg`, ikony, samego updatera albo wersji Godota **podbij `BASE_LEVEL`**
(gra poprosi o pełne APK). Podpis `tools/android/debug.keystore` jest jawny i testowy: **nie zmieniaj go**, bo nowe APK
nie zainstaluje się na starym i przepadnie zapis gry.
