# Śnieżny Szlak: ustalenia dla prac równoległych (plik roboczy, zniknie przed wydaniem)

Obrazki: `docs/references/trail_*.jpg`. Lista nagród: `Catalog.TRAIL`.

## Krainy (`assets/models/trail/`, `tools/blender/trail_*.py`)
- Oś szlaku: gra x = 0..40 na krainę (Blender x), głębokość gra z = -Blender y. Środek ścieżki: z(x) = 2.4 * sin(2*pi*x/20), wysokość 0.
- Kamienie stawia gra: i = 0..19, x = 1.5 + 1.9*i, z = z(x). Brama stoi w x = 39.6 w poprzek ścieżki (prześwit co najmniej 3.4 m szerokości i 3.4 m wysokości).
- Pas |z - z(x)| < 4.6 jest płaski (y = 0) i pusty: gra stawia tam kopczyki z nagrodami. Ozdoby stoją dalej: tył (z do -18) wysoki i bogaty,
  przód (z od +6 do +12) niski (do 1 m), żeby nie zasłaniał. Kamera patrzy z z = +11, y = 6.5, w stronę -z i trochę w +x.
- `land_forest`, `land_park`, `land_volcano`, `land_space`: cały grunt i ozdoby krainy, x dokładnie 0..40, brzegi x=0 i x=40 na wysokości 0 w całym pasie |z| < 8, dalej wolno pagórki, ale takie same po obu stronach.
- `gate_<kraina>`; `stone` (płaski lodowy kamień ok. 1.45 x 0.25 m, TINT, żeby gra go malowała: błękit, złoto, kolory krain), `mound` (kopczyk śniegu z chorągiewkami, średnica 1.9, wierzch y = 0.45),
  `coins` (stosik monet z rybką), `gift` (paczka z kokardą, ok. 0.9 m), `chest` i `chest_lid` (osobno, oś zawiasu w (0,0,0) wieka), `podium` (niski lodowy krążek, średnica 2.2, wysokość 0.3, śnieżny brzeg jak w `trail_dances.jpg`).
- Rzeczy, które się ruszają, osobno: `wheel_trail` (koło młyńskie, oś obrotu = z gry w (0,0,0)), miejsce w `assets/models/trail/lands.json`: {"park": [{"model": "wheel_trail", "at": [x,y,z], "spin": 0.3}], ...}.

## Wyrzutnie i lotnie (`assets/models/floe/`)
- `gun_candy, gun_croc, gun_melon, gun_pirate, gun_rainbow, gun_volcano, gun_night, gun_gold`: ten sam środek uchwytu, kierunek i wielkość co `sling`/`straw`, wylot do przodu.
- `glider_owl, glider_swing, glider_phoenix, glider_saucer`: jak inne w `tools/blender/floe_gliders.py`, ale okazalsze. Wpisy w `FloeGlider.KINDS`.
- Obrazki na karty: `assets/ui/<id>.png` (`tools/floe/pictures.gd`).

## Tańce (`scripts/world/tricks/dances.gd`)
- Sztuczki `dance_top, dance_hips, dance_juggle, dance_star, dance_robot, dance_guitar, dance_wave, dance_head`, dla każdego gatunku, 3-5 s, zaczynają i kończą w zwykłej pozie, żeby można było zapętlić.
- Obrazki na karty: `assets/ui/dance_<id>.png`: Kaniek w najlepszej chwili tańca, przezroczyste tło, 256 px.
