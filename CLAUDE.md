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
- Nową decyzję autora zapisz w dokumentach w tym samym commicie co zmianę.

## Ustalone z autorem

- Sercem gry są pingwiny: hodowanie, obserwowanie, czesanie, mycie i głaskanie.
- Nowe pingwiny wychodzą z jajek. Im większa rzadkość, tym bardziej imponująca animacja i dźwięk otwierania.
- Minigierki dają pieniążki na jajka, nowe zagrody i powiększanie starych.
- Najnowszy stabilny Godot (teraz 4.8), modele z Blendera.
- Od początku: aktualizacja gry z menu przez GitHub, jak w Fun of War (`slota145/FunOfWar`).

## Technika

- Kod, nazwy plików i commity po angielsku, dokumenty po polsku. GDScript ze statycznym typowaniem.
- Repozytorium jest publiczne: bez danych prywatnych (także o dziecku), haseł i materiałów z cudzych gier.
- Środowisko w chmurze ma domyślnie Godota 4.7.2: polecenie `godot` to **nie** 4.8. Sprawdź `godot --version`.
- Wzór updatera: `scripts/core/updater.gd`, `tools/build.sh`, `tools/ci/` i `.github/workflows/ci.yml` z Fun of War (tam Godot 4.7.2).
