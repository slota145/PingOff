extends "res://tests/test_base.gd"
## The career of the karts: the map, golden screws, parts, champions, cups and the next season.

const STEP := 1.0 / 30.0


func run() -> void:
	_rules()
	_parts()
	_seasons()
	_backwards()
	_saved()
	_golden()
	await _on_screen()


func _round(stop := 0, fails := 0) -> KartRound:
	var race := KartRound.new(KartTrack.new(KartCareer.TRACKS[stop]), ["kaniek", "chick", "king", "ninja", "bee", "olek", "ola", "gentoo"] as Array[String],
		["red", "fish", "egg", "bath", "dino", "donut", "fire", "royal"] as Array[String], KartCareer.level(stop, fails, 1), 5)
	race.make_career(stop, fails, 1)
	return race


func _rules() -> void:
	check(KartCareer.TRACKS.size() == KartCareer.FINALS[1] + 1 and KartCareer.FIRST[1] == KartCareer.FINALS[0] + 1 and KartCareer.TRACKS.all(func(id: String) -> bool: return Catalog.KART_TRACKS.has(id)), "every stop has a track")
	var places: Dictionary = (load("res://scripts/ui/kart_career_map.gd") as GDScript).get_script_constant_map()
	check(places.STOPS.size() == KartCareer.TRACKS.size() and KartCareer.LANDS.all(func(land: String) -> bool: return places.CUPS.has(land)), "every stop and every cup has its place on the map")
	var all := true
	for land in KartCareer.LANDS:
		var car := KartCareer.CARS[land]
		all = all and Catalog.KARTS[car] == -1 and ResourceLoader.exists("res://assets/models/penguin_champ_%s.glb" % land) and ResourceLoader.exists("res://assets/ui/penguin_champ_%s.png" % land) and ResourceLoader.exists("res://assets/ui/kart_cup_%s.png" % land) \
			and ResourceLoader.exists("res://assets/models/kart/cup_%s.glb" % land) and tr("NAME_CHAMP_" + land.to_upper()) != "NAME_CHAMP_" + land.to_upper()
	check(all, "every champion has a model, a portrait, a cup, a kart and a name")
	check(KartCareer.passed(0, 3, []) and not KartCareer.passed(0, 4, []), "a normal stop needs one of the first three places")
	check(KartCareer.passed(3, 5, [6]) and not KartCareer.passed(3, 2, [1]), "a champion has to be behind the player")
	check(KartCareer.passed(16, 1, [2, 3, 4, 5]) and not KartCareer.passed(16, 3, [2, 4, 5, 6]), "in the arena all four")
	check(KartCareer.lands(1) == (["candy", "sea", "castle"] as Array[String]) and KartCareer.land_of(20) == "candy" and KartCareer.is_champion(28) and KartCareer.land_of(28) == "castle" and not KartCareer.is_champion(29) and KartCareer.land_of(29) == "gold" \
		and KartCareer.rivals(29).size() == 3 and KartCareer.map_of(16) == 0 and KartCareer.map_of(17) == 1, "the second map has three lands and its own arena")
	check(KartCareer.extra(17, 0, 1, 20) > KartCareer.extra(17, 0, 1, 0) + 1.5 and KartCareer.extra(5, 0, 1, 20) == KartCareer.extra(5, 0, 1, 0), "there the others know how good the kart is")
	check(KartCareer.level(8, 2, 1) < KartCareer.level(8, 0, 1) and KartCareer.extra(8, 2, 1) < KartCareer.extra(8, 0, 1), "lost races make the others gentler")
	check(_round(3).racers.filter(func(who: KartRacer) -> bool: return who.champion == "snow").size() == 1 and _round(16).champion_places().size() == 4, "champions race at their stops")
	all = true
	for stop in KartCareer.TRACKS.size():
		var race := _round(stop)
		all = all and race.screws.size() == KartCareer.ON_ROAD
		for one in race.screws:
			all = all and one.s > 10.0 and one.s < race.finish() and not (not one.cut and race.track.no_road(fposmod(one.s, race.track.long))) and absf(one.u) < race.track.half_at(one.s, one.cut) if not one.cut else all
	check(all, "golden screws lie on the road of every stop")
	var alone := _round()
	alone.start()
	alone.screws = [{"id": 0, "s": 30.0, "u": 0.0, "cut": 0}]
	alone.me.s = 20.0
	alone.me.gas = true
	for i in 90:
		alone.me.steer = 0.0
		alone.step(STEP)
	check(alone.me.screws == 1 and alone.screws.is_empty(), "driving over a screw takes it")


## So far in 6 seconds on a straight road with these parts.
func _far(part: String, steps: int, start := false) -> float:
	var race := _round()
	if part != "":
		race.me.set(part, steps)
	race.me.gas = true
	if start:
		race.step(0.5)
	race.start()
	for who in race.racers:
		if who != race.me:
			who.s = -300.0 - 9.0 * who.index
	race.screws.clear()
	race.movers.clear()
	race.me.s = 5.0
	if part == "turbo":
		race.me.push(1.5)
	race.help = KartRound.HELP
	for i in (60 if start else 150):
		race.step(STEP)
	return race.me.s


func _parts() -> void:
	check(_far("engine", 5) > _far("engine", 0) + 6.0, "a better engine: quicker (%.0f m, %.0f m)" % [_far("engine", 0), _far("engine", 5)])
	check(_far("start", 5, true) > _far("start", 0, true) + 3.0, "a better start: away sooner (%.0f m, %.0f m)" % [_far("start", 0, true), _far("start", 5, true)])
	check(_far("turbo", 5) > _far("turbo", 0) + 3.0, "a better turbo: longer pushes (%.0f m, %.0f m)" % [_far("turbo", 0), _far("turbo", 5)])
	var slow: Array[float] = []
	for steps: int in [0, 5]:
		var race := _round()
		race.me.tyres = steps
		race.start()
		race.me.gas = true
		for i in 130:
			race.me.steer = 1.0
			race.me.wheel = 1.0
			race.me.u = 0.0
			race.me.turn = 0.0
			race.step(STEP)
		slow.append(race.me.speed)
	check(slow[1] > slow[0] + 0.5, "better tyres: faster round bends (%.1f, %.1f)" % slow)


func _seasons() -> void:
	var all := true
	for season in range(1, 40):
		var stops := KartCareer.plan(season)
		var pops := stops.filter(func(at: Dictionary) -> bool: return at.balloons).size()
		var duels := stops.filter(func(at: Dictionary) -> bool: return at.duel).size()
		all = all and stops.size() == 17 and stops == KartCareer.plan(season)
		for i in stops.size():
			var at: Dictionary = stops[i]
			all = all and (Catalog.KART_ARENAS if at.balloons else Catalog.KART_TRACKS).has(at.track) and at.sky in KartCareer.EVENING and not (at.balloons and (KartCareer.is_champion(i) or at.back))
		if season == 1:
			all = all and stops.all(func(at: Dictionary) -> bool: return not at.back and at.sky == "" and not at.balloons and not at.duel)
		else:
			all = all and pops == 2 and duels == 2 and stops[0].back and stops[1].sky == "night"
	check(all, "the first season as always, later ones mixed: backwards, by night, balloons and duels")
	all = true
	for season in range(1, 40):
		var stops := KartCareer.plan(season, 1)
		all = all and stops.size() == 13 and stops[3] == KartCareer.at(20, season)
		for i in stops.size():
			var at: Dictionary = stops[i]
			var land := KartCareer.land_of(17 + i)
			all = all and at.sky in KartCareer.EVENING
			if at.balloons:
				all = all and at.track == land and Catalog.KART_ARENAS.has(land) and not KartCareer.is_champion(17 + i)
			else:
				all = all and Catalog.KART_TRACKS.has(at.track) and (land == "gold" or at.track in KartCareer.TRACKS.slice(17 + i / 4 * 4, 20 + i / 4 * 4))
		all = all and (stops.any(func(at: Dictionary) -> bool: return at.duel) == (season > 1)) and (stops.any(func(at: Dictionary) -> bool: return at.balloons) == (season > 1))
	check(all, "the seasons of the second map: always its own lands, balloons and duels")
	check(KartCareer.plan(2) != KartCareer.plan(3), "every season is another one")
	all = true
	for id in KartCareer.PRIZES:
		var kind := id.get_slice("_", 0)
		all = all and Catalog.KART_LOOKS[kind].get(id.trim_prefix(kind + "_"), 0) == -1 and tr("KART_LOOK_" + id.to_upper()) != "KART_LOOK_" + id.to_upper()
	check(all, "every prize of a season is in the workshop and has a name")
	check(is_equal_approx(KartCareer.extra(5, 0, 5), KartCareer.extra(5, 0, 50)) and is_equal_approx(KartCareer.level(5, 0, 5), KartCareer.level(5, 0, 50)), "from the fifth season on the others do not get any quicker")


func _backwards() -> void:
	var all := true
	for id: String in KartShape.TRACKS:
		var there := KartTrack.new(id)
		var back := KartTrack.new(id, true)
		for i in 40:
			var s := there.long * i / 40.0
			all = all and there.at(s, 2.0).distance_to(back.at(there.long - s, -2.0)) < 0.6 and absf(there.bend_at(s) + back.bend_at(there.long - s)) < 0.01
		all = all and back.ramps.size() == there.ramps.size() and back.movers().size() == there.movers().size()
		for down in back.downs:
			all = all and back.ramp_at(down - 0.1) > 1.2 and back.ramp_at(down + 0.3) > 1.2 or back.no_road(down + 1.0) or back.jump != Vector2.ZERO
			KartRamp.slope(back, down, 0).free()
		KartRamp.lanterns(back).free()
	check(all, "every track can be driven the other way round")
	var race := KartRound.new(KartTrack.new("town", true), ["kaniek", "champ_snow"] as Array[String], ["red", "plow"] as Array[String], 0.3, 5)
	race.make_career(3, 0, 2)
	var jumps := [0]
	race.jumped.connect(func(who: KartRacer) -> void: jumps[0] += int(who == race.me))
	race.start()
	var time := 0.0
	while not race.me.done() and time < 120.0:
		KartBrain.think(race, race.me, STEP)
		race.step(STEP)
		time += STEP
	check(race.me.done() and jumps[0] >= 3 and race.champion_places().size() == 1 and race.me.place + race.champion_places()[0] == 3, "a duel backwards: over every hill and to the end (%d jumps, %.0f s)" % [jumps[0], time])


## What the golden cups bring.
func _golden() -> void:
	save.kart = save._known_kart({"career": {"gold": 2, "season": 3, "parts": {"engine": 5, "start": 5, "tyres": 5, "turbo": 5}, "screws": 25}})
	check(save.kart.trims == ["paint_aurora", "sticker_season", "smoke_notes"] or save.kart.trims.size() == 3 and save.has_look("paint", "aurora"), "golden cups from before the update bring their prizes, too")
	check(save.new_prizes() == (["sticker_season", "paint_aurora", "smoke_notes"] as Array[String]) and save.new_prizes().is_empty(), "every prize is shown once")
	save.coins = 1000
	check(not save.buy_look("tail", "goldwings") and save.coins == 1000, "a prize cannot be bought")
	check(save.sell_screws() and save.sell_screws() and not save.sell_screws() and save.coins == 1000 + 2 * KartCareer.TRADE.y and save.kart.career.screws == 5, "with all parts ready screws become coins")
	for i in 16:
		save.kart.career.stars[i] = 1
	var won: Dictionary = save.career_over(16, 1, [2, 3, 4, 5] as Array[int], 0, 0)
	check(won.cup == "gold" and save.has_look("tail", "goldwings") and KartLook.number == 3, "the third golden cup: golden wings and a 3 on the badge")
	save.kart.career.stars[16] = 0
	save.kart.career.gold = 40
	save.coins = 0
	won = save.career_over(16, 1, [2, 3, 4, 5] as Array[int], 0, 0)
	check(save.coins == won.coins and won.coins > KartCareer.SEASON_COINS, "when all prizes are won: a heap of coins")
	save.kart = save._known_kart({"career": {"gold": 1, "season": 2, "stars": [1, 1]}})
	var free: float = save.kart.balloons.level
	won = save.career_over(2, 3, [] as Array[int], 4, 5, 7)
	check(won.passed and won.stars == 1 and won.screws == KartCareer.SCREWS[2] + 5 and save.kart.balloons.popped == 7 and is_equal_approx(save.kart.balloons.level, free) and save.career_stop() == 3, "a balloon battle is a stop like any other")
	KartLook.number = 0


func _saved() -> void:
	save.path = "user://test_kart_career.json"
	save.kart = save._known_kart(null)
	save.coins = 0
	check(save.career_stop() == 0 and not save.can_buy_part(), "a new career begins at the first stop")
	var lost: Dictionary = save.career_over(0, 8, [] as Array[int], 0, 1)
	check(not lost.passed and lost.screws == KartCareer.SCREWS[7] + 1 and save.career_stop() == 0 and save.kart.career.fails == 1 and save.coins > 0, "a lost race brings screws and coins, too")
	check(is_zero_approx(save.kart.level), "the free races keep their opponents")
	var won: Dictionary = save.career_over(0, 2, [] as Array[int], 0, 2)
	check(won.passed and won.stars == 2 and won.first and save.career_stop() == 1 and save.kart.career.fails == 0, "a good one opens the next stop")
	save.kart.career.screws = KartCareer.PRICES[0] + 1
	check(save.buy_part("engine") and save.kart.career.parts.engine == 1 and save.kart.career.screws == 1 and not save.buy_part("engine"), "a part is bought with screws")
	for stop: int in [1, 2]:
		save.career_over(stop, 1, [] as Array[int], 0, 0)
	check(save.kart_open("mountain"), "a passed track stays open for free races")
	var beaten: Dictionary = save.career_over(3, 4, [5] as Array[int], 0, 0)
	check(beaten.cup == "snow" and beaten.car == "plow" and save.has_kart("plow") and "snow" in save.kart.career.cups, "the champion's cup and kart")
	check(not save.buy_kart("hover") and not save.has_kart("hover"), "nobody can buy a champion's kart")
	for stop in range(4, 17):
		save.career_over(stop, 1, [2] as Array[int], 0, 0)
	check(save.kart.career.gold == 1 and save.career_stop() == KartCareer.FINALS[0] and save.kart.career.cups.size() == 4, "the golden cup")
	save.new_season()
	check(save.career_stop() == 0 and save.kart.career.season == 2 and save.has_kart("hover") and save.kart.career.cups.size() == 4, "a new season: the map begins again, everything else stays")
	for i in 2:
		save.career_over(17, 8, [] as Array[int], 0, 0)
	check(save.kart.career.map == 1 and save.career_stop() == 17 and save.kart.career.fails2 == 2 and save.kart.career.fails == 0 and save.career_hard(17) == [17, 2, 1, 1], "the second map has its own lost races")
	for stop in range(17, 30):
		save.career_over(stop, 1, [2] as Array[int], 0, 0)
	check(save.kart.career.gold == 2 and save.career_stop() == 29 and save.kart.career.cups.size() == 7 and save.has_kart("cake") and save.has_kart("shell") and save.has_kart("pumpkin"), "its cups, karts and a golden cup")
	save.career_over(0, 1, [] as Array[int], 0, 0)
	save.new_season(1)
	check(save.kart.career.season == 2 and save.kart.career.season2 == 2 and save.kart.career.stars[0] == 3 and save.career_stop(0) == 1 and save.career_stop(1) == 17, "a new season there does not touch the first map")
	var again: Dictionary = save._known_kart(JSON.parse_string(JSON.stringify(save.kart)))
	(again.trims as Array).sort()
	(save.kart.trims as Array).sort()
	check(again == save.kart, "the save comes back the same")
	var bad: Dictionary = save._known_career({"stars": [9, "x"], "screws": -4, "parts": {"engine": 99, "wings": 2}, "cups": ["mars", "dino"], "season": "x"})
	check(bad.stars.size() == 30 and bad.season2 == 1 and bad.map == 0 and bad.stars[0] == 3 and bad.screws == 0 and bad.parts.engine == 5 and bad.parts.size() == 4 and bad.cups == ["dino"] and bad.season == 1, "a broken save does no harm")


func _on_screen() -> void:
	save.path = "user://test_kart_career_2.json"
	save.kart = save._known_kart(null)
	for i in 3:
		save.kart.career.stars[i] = 3
	save.kart.career.screws = 6
	save.penguins.assign(["kaniek"])
	change_scene_to_file("res://scenes/kart.tscn")
	await wait_frames(4)
	game = current_scene
	(game.hud.find_child("Career", true, false) as Button).pressed.emit()
	await wait_frames(3)
	var map: Control = game.hud._window
	(map.find_child("Tools", true, false) as Button).pressed.emit()
	await wait_frames(2)
	(map._window.find_child("turbo", true, false) as Button).pressed.emit()
	check(save.kart.career.parts.turbo == 1 and save.kart.career.screws == 1, "the workshop makes the turbo better")
	game.go_back()
	await wait_frames(2)
	check(is_instance_valid(map) and not map.is_queued_for_deletion(), "back closes the workshop first")
	check((map.find_child("Stop4", true, false) as Button).disabled, "later stops wait")
	(map.find_child("Stop3", true, false) as Button).pressed.emit()
	await wait_frames(2)
	(map._window.find_child("Go", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(game.state == "meet" and game.race.champion_places().size() == 1 and game.me.turbo == 1 and game.actors[4].penguin.species == "champ_snow" and game.actors[4].who.car == "plow", "the champion is introduced")
	for i in 400:
		if game.state == "run":
			break
		await process_frame
	check(game.state == "run" and game._screws.size() == KartCareer.ON_ROAD, "then the lamps and the race")
	game.robot = true
	game._on_screwed(game.me, game.race.screws.pop_back())
	for who: KartRacer in game.race.racers:
		who.s += game.race.finish() - (70.0 if who == game.me else 140.0)
	for i in 900:
		if game.state == "card":
			break
		await process_frame
	await wait_frames(60)
	check(game.state == "card" and game.result.get("cup") == "snow" and save.has_kart("plow") and game.find_child("Cup", true, false) != null and game.find_child("Car", true, false) != null, "the cup and the new kart jump out")
	game._again()
	await wait_frames(6)
	game = current_scene
	check(game.state == "choose" and game.hud._window.name == "Career" and save.career_stop() == 4, "the map shows what the race brought")
	await wait_frames(120)
	check(game.hud._window._pawn.position.distance_to(Vector2(642, 633)) < 1.0, "the kart has driven to the next stop")
	game.go_back()
	await wait_frames(4)
	check(current_scene == game and game.state == "choose" and game.track.id == "town" and save.kart_open(game.where), "back from the map: free races as before")
	game.start_stop(4)
	await wait_frames(3)
	check(game.state == "ready" and game.track.id == "room", "a normal stop starts at once")
	game.go_back()
	await wait_frames(6)
	current_scene.start_stop(4)
	current_scene.result = {"passed": false}
	current_scene._again()
	await wait_frames(6)
	check(current_scene != game and current_scene.state == "ready" and current_scene.track.id == "room", "again: the same stop, at once")
	current_scene.go_back()
	await wait_frames(6)
	check(current_scene.hud._window.name == "Career", "leaving a race of the career leads to the map")
	current_scene.go_back()
	await wait_frames(3)
	current_scene.go_back()
	await wait_frames(4)
	check(current_scene.name != "Kart", "and from there home")
	await _other_map()
	await _next_season()


## The small picture leads to the second map and back.
func _other_map() -> void:
	save.path = "user://test_kart_career_4.json"
	save.kart = save._known_kart({"career": {"stars": [1, 1]}})
	var kart: GDScript = load("res://scripts/world/kart.gd")
	kart.first = "map"
	kart.news = {}
	change_scene_to_file("res://scenes/kart.tscn")
	await wait_frames(4)
	(current_scene.hud._window.find_child("OtherMap", true, false) as Button).pressed.emit()
	await wait_frames(6)
	var map: Control = current_scene.hud._window
	check(map.map == 1 and map._next == 17 and map.find_child("Stop0", true, false) == null and not (map.find_child("Stop17", true, false) as Button).disabled and (map.find_child("Stop18", true, false) as Button).disabled, "the second map is open from the beginning")
	map.chosen.emit(17)
	await wait_frames(3)
	check(current_scene.state == "ready" and current_scene.track.id == "milk", "and its first race starts")
	current_scene.go_back()
	await wait_frames(6)
	check(current_scene.hud._window.map == 1, "back on the same map")
	for i in range(17, 29):
		save.kart.career.stars[i] = 1
	current_scene.hud._window.chosen.emit(29)
	await wait_frames(3)
	check(current_scene.state == "meet" and current_scene.race.champion_places().size() == 3, "three champions wait in the arena")
	current_scene.go_back()
	await wait_frames(6)
	(current_scene.hud._window.find_child("OtherMap", true, false) as Button).pressed.emit()
	await wait_frames(6)
	check(current_scene.hud._window.map == 0 and current_scene.hud._window._next == 2, "and back to the first")


func _next_season() -> void:
	save.path = "user://test_kart_career_3.json"
	save.kart = save._known_kart({"career": {"season": 1, "gold": 1, "stars": range(17).map(func(_i: int) -> int: return 2)}})
	var kart: GDScript = load("res://scripts/world/kart.gd")
	kart.first = "map"
	kart.news = {}
	change_scene_to_file("res://scenes/kart.tscn")
	await wait_frames(60)
	game = current_scene
	var map: Control = game.hud._window
	check(map._window != null and map._window.name == "Prize", "the map shows the prize of the golden cup")
	map._window.find_child("Wear", true, false).pressed.emit()
	await wait_frames(30)
	game.go_back()
	await wait_frames(4)
	check(save.kart_look("red") == {"sticker": "season"} and is_instance_valid(map) and not is_instance_valid(map._window), "put on at once; the button of the phone closes the next one")
	(map.find_child("Season", true, false) as Button).pressed.emit()
	await wait_frames(6)
	game = current_scene
	check(save.kart.career.season == 2 and game.hud._window.name == "Career" and game.hud._window.find_child("Sign_back", true, false) != null and game.hud._window.find_child("Round", true, false) != null, "the new season is on the map at once, with its signs")
	for stop: int in [0, 1]:
		game.hud._window.chosen.emit(stop)
		await wait_frames(4)
		check(game.state == "ready" and game.track.back == (stop == 0) and (game.world.sky == "night") == (stop == 1) and game.track.id == KartCareer.at(stop, 2).track, "backwards" if stop == 0 else "by night")
		game.robot = true
		for i in 150:
			await process_frame
		check(game.state == "run" and game.me.s > 5.0, "and it can be driven")
		game.go_back()
		await wait_frames(6)
		game = current_scene
		save.kart.career.stars[stop] = 1
	game.hud._window.chosen.emit(2)
	for i in 8:
		await process_frame
	game = current_scene
	check(game.name == "KartBalloons" and game.career == 2 and game.state == "ready" and game.arena.id == "snow" and not game.game.teams, "the balloon battle of the career")
	game.robot = true
	while game.state != "run":
		await process_frame
	game.game.left = 0.1
	while game.state != "card":
		await process_frame
	await wait_frames(40)
	check(game.result.has("passed") and save.kart.career.screws > 0, "it brings screws")
	game.result = {"passed": false}
	game._again()
	await wait_frames(6)
	game = current_scene
	check(game.name == "KartBalloons" and game.state == "ready" and game.career == 2, "again")
	game.go_back()
	await wait_frames(6)
	check(current_scene.name == "Kart" and current_scene.hud._window.name == "Career", "and back to the map")
	save.kart.career.stars.assign([1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
	current_scene.start_stop(7)
	await wait_frames(3)
	check(current_scene.state == "meet" and current_scene.actors.size() == 2 and current_scene.race.racers[1].champion == "room", "a duel: only the champion")
	current_scene.go_back()
	await wait_frames(4)
	change_scene_to_file("res://scenes/kart_balloons.tscn")
	await wait_frames(4)
	check(current_scene.career == -1 and current_scene.state == "choose", "free battles stay free")
