extends Node
## The player's progress (autoload "Save"): coins and friendship with penguins.
## Written to a temporary file first, and the last good save is kept as a copy, so a phone switched off
## in the middle of writing never loses the penguins.

signal coins_changed(coins: int)
signal task_done(kind: String)

## Bump when the meaning of the data changes, and convert older saves in load_game().
const VERSION := 1

var path := "user://save.json"
var coins := 0:
	set(value):  # whoever changes it, the plate on the screen always knows
		coins = value
		coins_changed.emit(value)
## How many times the player took care of each penguin (by species).
var love: Dictionary[String, int] = {}
## Penguins the player has, in the order they came.
var penguins: Array[String] = Catalog.STARTERS.duplicate()
## Those walking in the bay; the rest sleeps in the igloo. Kaniek is always first.
var out: Array[String] = Catalog.STARTERS.duplicate()
## How many times each penguin has been found in an egg again (Catalog.SNOW).
var again: Dictionary[String, int] = {}
## Things from eggs (Catalog.THINGS), those put out last at the end, and what each penguin has on.
var things: Array[String] = []
## Animals and decorations that are put away.
var away_things: Array[String] = []
var dress: Dictionary[String, Array] = {}
## Eggs without a thing in a row.
var plain := 0
## Eggs opened, and how many since the last rare, epic, legendary (or better) and cosmic one.
var eggs := 0
var dry: Array[int] = [0, 0, 0, 0]
## Best results of the minigames ("slide": metres).
var records: Dictionary[String, int] = {}
## From the shop: how many times the bay has grown, and the toys.
var bay := 0
var toys: Array[String] = []
## Powers of the belly slide: how far each has been improved (Catalog.POWERS).
var powers: Dictionary[String, int] = {Catalog.POWER_GIFT: 1}
## The workshop of the belly slide: {gear: what is slid on, own: bought gear, parts: {what: level}}.
var slide: Dictionary = _known_slide(null)
## Things from the daily treasures.
var finds: Array[String] = []
## The snowball battle, see _known_battle().
var battle: Dictionary = _known_battle(null)
## The belly race, see _known_race().
var race: Dictionary = _known_race(null)
## The last one on the floe: {hard: chosen level, 0..2; rounds; wins; best: best place; friend, friend_2: who came along last time; pals: 2 or 3 in a team; mode: last, team or solo;
## gliders: the bought ones, glider: the one used now; on the snowy trail: steps made so far, seen: those the player has watched, won: things from it, the ones
## used now: gun, smoke, dance, shout ("" = none), tasks: [{id, goal, have}]}.
var floe: Dictionary = _known_floe(null)
## Football: {level: how good the others are, 0..1; matches; wins; goals; cup: wins towards the next cup; cups; fields: bought ones; mates: the two who
## play along; seen: the hands have shown the buttons}.
var football: Dictionary = _known_football(null)
## Kart racing: {level, races, wins, tracks and cars: bought ones, car: the last one, best: {track: best place}, auto: the gas presses itself, seen,
## career: see _known_career()}.
var kart: Dictionary = _known_kart(null)
## The open sea: own ships, the one sailed, its crew, and where everything is (SeaVoyage.memory()).
var sea: Dictionary = _known_sea(null)
## The factory of inventions: {hall, stars, things: [[kind, x, y, way, gives]], orders, store, made, rate: deliveries per minute, left: when the player left, seen}.
var factory: Dictionary = _known_factory(null)
## The penguin crowd: {best: the biggest crowd at the finish, runs, seen}.
var flock: Dictionary = _known_flock(null)
var hugs: Dictionary = _known_hugs(null)
## The superheroes: see _known_hero.
var hero: Dictionary = _known_hero(null)
var site: Dictionary = _known_site(null)
## Today: {day, tasks: [{kind, goal, done, taken}], bonus (taken), treasure (dug out)}.
var daily: Dictionary = {}
## The ice house: rooms, furniture ({room, x, z, turn}; room "" = in the box), patterns ("wall_ice"), what each room looks like ({wall, floor}).
var rooms: Array[String] = ["living"]
var furniture: Dictionary[String, Dictionary] = {}
var patterns: Array[String] = []
var looks: Dictionary[String, Dictionary] = {}
## The room the player has been in, "" = never inside.
var room_now := ""
## What the player has seen already (for the red dots): album = how many penguins and things there were, games = those that could be played.
var seen: Dictionary = {"album": Catalog.STARTERS.size(), "games": ["slide"]}


func _ready() -> void:
	load_game()


## A present for everybody who played when the game used to close under the ice and the coins of the ride were lost.
const SORRY := 500
## Coins of the belly slide going on now: they count when the game is closed in the middle of it.
var ride := 0
## Has the present been given?
var sorry := false


func add_coins(count: int) -> void:
	coins += count


## The secret word in the options (options.gd), for the author's tests: coins, and the whole album.
func open_everything() -> void:
	add_coins(9999)
	for species: String in Catalog.RARITY:
		if not species in penguins:
			penguins.append(species)
	for thing: String in Catalog.THINGS:
		if not thing in things:
			things.append(thing)
	for find: String in Catalog.FINDS:
		if not find in finds:
			finds.append(find)
	for id: String in Catalog.RACE_TRACKS:
		if not race_open(id):
			race.tracks.append(id)
	for id: String in Catalog.KART_TRACKS:
		if not kart_open(id):
			kart.tracks.append(id)
	for id: String in Catalog.KARTS:
		if not has_kart(id):
			kart.cars.append(id)
	kart.career.screws = 999
	KartLook.number = maxi(1, kart.career.gold)
	for kind in KartLook.KINDS:
		for id: String in Catalog.KART_LOOKS[kind]:
			if not has_look(kind, id):
				kart.trims.append(kind + "_" + id)
	for id: String in Catalog.GLIDERS:
		if not has_glider(id):
			floe.gliders.append(id)
	for id: String in Catalog.SITE_MACHINES:
		if not has_machine(id):
			site.machines.append(id)
	for id in trail_things():
		if not id in floe.won:
			floe.won.append(id)
	for id: String in Catalog.SHIPS:
		if not has_ship(id):
			sea.ships.append(id)
	for id: String in Catalog.SLIDE_GEAR:
		if not has_gear(id):
			slide.own.append(id)
	for name: String in HeroBook.FISH:
		if not name in hero.found:
			hero.found.append(name)
	for name: String in HeroBook.CRYSTALS:
		if not name in hero.gems:
			hero.gems.append(name)
	hero.helps = maxi(hero.helps, 20)
	save_game()


func add_love(species: String) -> void:
	love[species] = love.get(species, 0) + 1


## The first egg is a present.
func egg_price() -> int:
	return 0 if eggs == 0 or battle.gifts > 0 else Catalog.PRICE  # or a present from the season road


## Pays for an egg, draws the penguin and saves at once: nothing is lost when the game is closed during the show.
## Returns {thing, rarity} for a thing (Catalog.THINGS), otherwise {species, rarity, new, again, up} (up = it has just got a snow star) or an empty dictionary when there are too few coins.
func buy_egg() -> Dictionary:
	if coins < egg_price():
		return {}
	coins -= egg_price()
	if eggs > 0 and battle.gifts > 0:
		battle.gifts -= 1
	var thing := Catalog.roll_thing(things, plain, eggs)
	if thing != "":
		eggs += 1
		plain = 0
		things.append(thing)
		take_out(thing)
		save_game()
		return {"thing": thing, "rarity": int(Catalog.THINGS[thing].rarity)}
	plain += 1
	var species := Catalog.roll(penguins, dry, eggs, again)
	var rarity := Catalog.RARITY[species]
	eggs += 1
	for i in dry.size():
		dry[i] = 0 if rarity > i else dry[i] + 1
	var fresh := not species in penguins
	var before := snow(species)
	if fresh:
		penguins.append(species)
	else:
		again[species] = again.get(species, 0) + 1
	let_out(species)
	save_game()
	return {"species": species, "rarity": rarity, "new": fresh, "again": again.get(species, 0), "up": snow(species) > before}


## The player's things of a kind.
func owned(kind: String) -> Array[String]:
	return Catalog.things(kind).filter(func(id: String) -> bool: return id in things)


## How many things of this kind may be out in the bay.
func thing_room(kind: String) -> int:
	return Catalog.THING_ROOM[kind][mini(bay, 2)]


## The animals or decorations that are out now, the one that has been out longest first. Those that do not fit are put away.
func out_things(kind: String) -> Array[String]:
	var here := things.filter(func(id: String) -> bool: return Catalog.THINGS[id].kind == kind and not id in away_things)
	while here.size() > thing_room(kind):
		away_things.append(here.pop_front())
	return here


## Puts a thing out in the bay. Returns the one that had to make room for it, or "".
func take_out(id: String) -> String:
	var kind: String = Catalog.THINGS[id].kind
	if kind == "wear" or not id in things:
		return ""
	if not id in away_things:
		away_things.append(id)
	var before := out_things(kind)
	away_things.erase(id)
	things.erase(id)
	things.append(id)
	var after := out_things(kind)
	for other in before:
		if not other in after:
			return other
	return ""


## Between the bay and the shelf. Returns the one that had to make room, or "".
func toggle_thing(id: String) -> String:
	var gone := ""
	if id in out_things(Catalog.THINGS[id].kind):
		away_things.append(id)
	else:
		gone = take_out(id)
	save_game()
	return gone


## Clothes a penguin has on.
func worn(species: String) -> Array:
	return dress.get(species, [])


## Puts a thing on or takes it off; it replaces the one in the same slot.
func toggle_wear(species: String, id: String) -> void:
	var on := worn(species).duplicate()
	if id in on:
		on.erase(id)
	else:
		on = on.filter(func(other: String) -> bool: return Catalog.THINGS[other].slot != Catalog.THINGS[id].slot)
		on.append(id)
	dress[species] = on
	save_game()


## Snow stars of a penguin, 0..3.
func snow(species: String) -> int:
	return Catalog.snow(again.get(species, 0))


## Price of the next level of a power; 0 = it cannot get any better.
func power_price(what: String) -> int:
	var prices: Array = Catalog.POWERS[what].prices
	var level: int = powers.get(what, 0)
	return prices[level] if level < prices.size() else 0


func buy_power(what: String) -> bool:
	var price := power_price(what)
	if price == 0 or coins < price:
		return false
	add_coins(-price)
	powers[what] = powers.get(what, 0) + 1
	save_game()
	return true


## How long a power lasts; 0 = the player does not have it.
func power_seconds(what: String) -> float:
	var level: int = powers.get(what, 0)
	return Catalog.POWERS[what].seconds[level - 1] if level > 0 else 0.0


# --- the workshop of the belly slide ---

static func _known_slide(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"gear": "belly", "own": [], "parts": {}}
	var own: Variant = data.get("own")
	if own is Array:
		for id: Variant in own:
			if id is String and Catalog.SLIDE_GEAR.has(id) and not id in out_.own:
				out_.own.append(id)
	var gear: Variant = data.get("gear")
	if gear is String and gear in out_.own:
		out_.gear = gear
	var parts: Variant = data.get("parts")
	if parts is Dictionary:
		for what: String in Catalog.SLIDE_PARTS:
			var level := clampi(int(_number(parts.get(what))), 0, (Catalog.SLIDE_PARTS[what].prices as Array).size())
			if level > 0:
				out_.parts[what] = level
	return out_


func has_gear(id: String) -> bool:
	return Catalog.SLIDE_GEAR[id] == 0 or id in slide.own


## Buys the gear and takes it at once.
func buy_gear(id: String) -> bool:
	if has_gear(id) or coins < Catalog.SLIDE_GEAR[id]:
		return false
	add_coins(-Catalog.SLIDE_GEAR[id])
	slide.own.append(id)
	slide.gear = id
	save_game()
	return true


func take_gear(id: String) -> void:
	if has_gear(id) and slide.gear != id:
		slide.gear = id
		save_game()


## Price of the next level; 0 = it cannot get any better.
func slide_part_price(what: String) -> int:
	var prices: Array = Catalog.SLIDE_PARTS[what].prices
	var level: int = slide.parts.get(what, 0)
	return prices[level] if level < prices.size() else 0


func buy_slide_part(what: String) -> bool:
	var price := slide_part_price(what)
	if price == 0 or coins < price:
		return false
	add_coins(-price)
	slide.parts[what] = int(slide.parts.get(what, 0)) + 1
	save_game()
	return true


## What this part gives now, 0 = nothing yet.
func slide_part(what: String) -> float:
	var level: int = slide.parts.get(what, 0)
	return Catalog.SLIDE_PARTS[what].gives[level - 1] if level > 0 else 0.0


## More penguins than this do not fit in the bay.
func room() -> int:
	return Catalog.BAY_ROOM[mini(bay, 2)] + maxi(0, bay - 1) / 2  # one more in every second place of the big island


## The next piece of land; 0 = the bay cannot grow any more.
func bay_price() -> int:
	return Catalog.BAY_PRICE[bay] if bay < Catalog.BAY_PRICE.size() else 0


## The bay grows, and the penguins from the igloo come out as long as there is room.
func buy_bay() -> bool:
	var price := bay_price()
	if price == 0 or coins < price:
		return false
	bay += 1
	for species in penguins:
		if out.size() < room() and not species in out:
			out.append(species)
	for kind: String in Catalog.THING_ROOM:  # and the things
		for id: String in away_things.duplicate():
			if Catalog.THINGS[id].kind == kind and out_things(kind).size() < thing_room(kind):
				away_things.erase(id)
	add_coins(-price)
	save_game()
	return true


func buy_toy(toy: String) -> bool:
	var what: Dictionary = Catalog.TOYS[toy]
	if toy in toys or what.bay > bay or coins < what.price:
		return false
	toys.append(toy)
	add_coins(-int(what.price))
	save_game()
	return true


## Brings a penguin to the bay; when it is full, the one that has been there longest goes to sleep.
func let_out(species: String) -> void:
	if species in out:
		return
	while out.size() >= room():
		out.remove_at(1)
	out.append(species)


## Between the bay and the igloo (Kaniek always stays outside).
func toggle(species: String) -> void:
	if species in out:
		if species != Catalog.STARTERS[0]:
			out.erase(species)
	elif species in penguins:
		let_out(species)
	save_game()


func save_game() -> void:
	var file := FileAccess.open(path + ".new", FileAccess.WRITE)
	if file == null:
		push_warning("Cannot write the save")
		return
	file.store_string(JSON.stringify({"version": VERSION, "battle": battle, "race": race, "floe": floe, "football": football, "kart": kart, "sea": sea, "factory": factory, "flock": flock, "hugs": hugs, "hero": hero, "site": site, "coins": coins, "love": love,
		"penguins": penguins, "out": out, "again": again, "things": things, "away_things": away_things, "dress": dress, "plain": plain, "eggs": eggs, "dry": dry, "records": records, "bay": bay, "toys": toys, "powers": powers, "slide": slide, "finds": finds, "daily": daily, "ride": ride, "sorry": sorry, "seen": seen,
		"house": {"rooms": rooms, "furniture": furniture, "patterns": patterns, "looks": looks, "now": room_now}}))
	file.close()
	if FileAccess.file_exists(path) and not _read(path).is_empty():
		DirAccess.copy_absolute(path, path + ".copy")
	DirAccess.rename_absolute(path + ".new", path)


func load_game() -> void:
	var data := _read(path)
	if data.is_empty():
		data = _read(path + ".copy")
	coins = maxi(0, int(data.get("coins", 0))) + maxi(0, int(data.get("ride", 0)))
	ride = 0
	sorry = data.get("sorry", data.is_empty()) == true  # new players have lost nothing
	love.clear()
	var saved: Variant = data.get("love", {})
	if saved is Dictionary:
		for species: String in saved:
			love[species] = int(saved[species])
	again.clear()
	var friends: Variant = data.get("again", {})
	if friends is Dictionary:
		for species: String in friends:
			if Catalog.RARITY.has(species) and int(friends[species]) > 0:
				again[species] = int(friends[species])
	things.clear()
	var got: Variant = data.get("things", [])
	if got is Array:
		for thing: Variant in got:
			if thing is String and Catalog.THINGS.has(thing) and not thing in things:
				things.append(thing)
	away_things.clear()
	var shelf: Variant = data.get("away_things", [])
	if shelf is Array:
		for thing: Variant in shelf:
			if thing is String and thing in things and Catalog.THING_ROOM.has(Catalog.THINGS[thing].kind) and not thing in away_things:
				away_things.append(thing)
	dress.clear()
	var worn: Variant = data.get("dress", {})
	if worn is Dictionary:
		for species: String in worn:
			if Catalog.RARITY.has(species) and worn[species] is Array:
				dress[species] = (worn[species] as Array).filter(func(id: Variant) -> bool: return id is String and id in things and Catalog.THINGS[id].kind == "wear")
	records.clear()
	var best: Variant = data.get("records", {})
	if best is Dictionary:
		for what: String in best:
			records[what] = int(best[what])
	bay = clampi(int(data.get("bay", 0)), 0, Catalog.BAY_PRICE.size())
	toys.clear()
	var bought: Variant = data.get("toys", [])
	if bought is Array:
		for toy: Variant in bought:
			if toy is String and Catalog.TOYS.has(toy) and not toy in toys:
				toys.append(toy)
	powers.clear()
	var strong: Variant = data.get("powers", {})
	if strong is Dictionary:
		for what: String in strong:
			if Catalog.POWERS.has(what) and int(strong[what]) > 0:
				powers[what] = mini(int(strong[what]), (Catalog.POWERS[what].prices as Array).size())
	if not powers.has(Catalog.POWER_GIFT):
		powers[Catalog.POWER_GIFT] = 1
	slide = _known_slide(data.get("slide"))
	finds.clear()
	var found: Variant = data.get("finds", [])
	if found is Array:
		for thing: Variant in found:
			if thing is String and thing in Catalog.FINDS and not thing in finds:
				finds.append(thing)
	daily = _known_day(data.get("daily", {}))
	_load_house(data.get("house"))
	penguins = _known(data.get("penguins", []), Catalog.STARTERS)
	out = _known(data.get("out", Catalog.STARTERS), [Catalog.STARTERS[0]])
	out = out.filter(func(species: String) -> bool: return species in penguins).slice(0, room())
	_load_seen(data.get("seen"))
	eggs = maxi(0, int(data.get("eggs", 0)))
	plain = maxi(0, int(data.get("plain", 0)))
	var counts: Variant = data.get("dry", [])
	for i in dry.size():
		dry[i] = int(counts[i]) if counts is Array and i < (counts as Array).size() else 0
	battle = _known_battle(data.get("battle"))
	coins += int(battle.get("owed", 0))
	battle.erase("owed")
	race = _known_race(data.get("race"))
	floe = _known_floe(data.get("floe"))
	football = _known_football(data.get("football"))
	kart = _known_kart(data.get("kart"))
	KartLook.number = kart.career.gold
	sea = _known_sea(data.get("sea"))
	factory = _known_factory(data.get("factory"))
	flock = _known_flock(data.get("flock"))
	hugs = _known_hugs(data.get("hugs"))
	hero = _known_hero(data.get("hero"))
	site = _known_site(data.get("site"))
	coins_changed.emit(coins)


# --- the belly race ---

## race = {level: how good the opponents are, 0..1; races; wins; tracks: bought ones; best: {track: best place}; seen: the hand has shown the button}.
static func _known_race(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"level": clampf(_number(data.get("level", Catalog.RACE_START)), 0.0, 1.0), "races": maxi(0, int(_number(data.get("races")))),
		"wins": maxi(0, int(_number(data.get("wins")))), "tracks": [], "best": {}, "seen": data.get("seen") is bool and data.seen}
	var some: Variant = data.get("tracks")
	if some is Array:
		for id: Variant in some:
			if id is String and Catalog.RACE_TRACKS.has(id) and not id in out_.tracks:
				out_.tracks.append(id)
	var best: Variant = data.get("best")
	if best is Dictionary:
		for id: Variant in best:
			if id is String and Catalog.RACE_TRACKS.has(id) and int(_number(best[id])) in range(1, 7):
				out_.best[id] = int(_number(best[id]))
	return out_


func race_open(id: String) -> bool:
	return Catalog.RACE_TRACKS[id] == 0 or id in race.tracks


func buy_race_track(id: String) -> bool:
	if race_open(id) or coins < Catalog.RACE_TRACKS[id]:
		return false
	race.tracks.append(id)
	add_coins(-Catalog.RACE_TRACKS[id])
	save_game()
	return true


## A finished race: coins and the best place, saved at once. Returns {coins: all together, prize: for the place, best: a better place than ever}.
func race_over(id: String, place: int, found: int) -> Dictionary:
	var prize := Catalog.RACE_COINS[clampi(place, 1, Catalog.RACE_COINS.size()) - 1]
	var better: bool = place < int(race.best.get(id, 7))
	if better:
		race.best[id] = place
	race.races += 1
	race.wins += int(place == 1)
	race.level = clampf(float(race.level) + Catalog.RACE_LEVEL[clampi(place, 1, Catalog.RACE_LEVEL.size()) - 1], 0.0, 1.0)
	race.seen = true
	ride = 0
	add_coins(prize + found)
	progress("coins", found)
	save_game()
	return {"coins": prize + found, "prize": prize, "best": better}


# --- the last one on the floe ---

static func _known_floe(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var played := int(_number(data.get("rounds"))) > 0  # who has played already found it too easy
	return {"hard": clampi(int(_number(data.get("hard", 1 if played else 0))), 0, 2), "swapped": data.get("swapped") is bool and data.swapped, "rounds": maxi(0, int(_number(data.get("rounds")))), "wins": maxi(0, int(_number(data.get("wins")))),
		"best": clampi(int(_number(data.get("best"))), 0, 10), "pals": 3 if int(_number(data.get("pals"))) == 3 else 2, "rode": data.get("rode") is bool and data.rode, "slid": data.get("slid") is bool and data.slid,
		"friend_2": data.friend_2 if data.get("friend_2") is String and Catalog.RARITY.has(data.friend_2) else "", "friend": data.friend if data.get("friend") is String and Catalog.RARITY.has(data.friend) else "",
		"mode": data.mode if data.get("mode") in ["last", "team", "solo", "boss"] else "last"}.merged(_known_trail(data)).merged(_known_gliders(data))


static func _known_trail(data: Dictionary) -> Dictionary:
	var steps := clampi(int(_number(data.get("steps"))), 0, 1000000)
	var out_ := {"steps": steps, "seen": clampi(int(_number(data.get("seen"))), 0, steps), "won": [], "tasks": []}
	var won: Variant = data.get("won")
	if won is Array:
		for id: Variant in won:
			if id is String and trail_things().has(id) and not id in out_.won:
				out_.won.append(id)
	# chests one passed when there were only coins in them: their things are there now, the trail shows them (gifts)
	out_.gifts = []
	var gifts: Variant = data.get("gifts")
	for id in trail_things():
		if gifts is Array and id in gifts and id in out_.won:
			out_.gifts.append(id)
	var long := Catalog.TRAIL.size() * Catalog.TRAIL[0].size()
	for i in Catalog.TRAIL_MORE.size() * Catalog.TRAIL.size():
		var step: int = long + (i + 1) * Catalog.TRAIL[0].size() - 1
		var id: String = trail_prize(step).id
		if step < steps and not id in out_.won:
			out_.won.append(id)
			if step < int(out_.seen):
				out_.gifts.append(id)
	for slot in LOOKS:
		var now: Variant = data.get(slot)
		out_[slot] = now if now is String and now in out_.won and (now as String).begins_with(slot + "_") else ""
	var tasks: Variant = data.get("tasks")
	if tasks is Array:
		for one: Variant in tasks:
			if one is Dictionary and one.get("id") is String and Catalog.FLOE_TASKS.has(one.id) and out_.tasks.size() < 3:
				var goal := maxi(1, int(_number(one.get("goal"))))
				out_.tasks.append({"id": one.id, "goal": goal, "have": clampi(int(_number(one.get("have"))), 0, goal)})
	return out_


## What one wears on the trail's things: launcher, snowballs, podium, bubble over the head.
const LOOKS: Array[String] = ["gun", "smoke", "dance", "shout"]


## Everything the trail gives, in its order.
static func trail_things() -> Array[String]:
	var all: Array[String] = []
	for land: Array in Catalog.TRAIL:
		for prize: Variant in land:
			if prize is String:
				all.append(prize)
	for lap: Array in Catalog.TRAIL_MORE:
		all.append_array(lap)
	return all


## What waits at the stone one reaches with this step (from 0): {coins, id}, and gift = in a box. The trail begins again and again.
static func trail_prize(step: int) -> Dictionary:
	var long := Catalog.TRAIL.size() * Catalog.TRAIL[0].size()
	var one: Variant = Catalog.TRAIL[(step % long) / Catalog.TRAIL[0].size()][step % Catalog.TRAIL[0].size()]
	if step >= long:
		var lap := step / long - 1
		var stone := step % Catalog.TRAIL[0].size()
		if stone < Catalog.TRAIL[0].size() - 1:
			return {"coins": Catalog.TRAIL_GIFT, "id": "", "gift": true} if stone % 4 == 2 else {"coins": Catalog.TRAIL_AGAIN, "id": ""}
		if lap < Catalog.TRAIL_MORE.size():
			return {"coins": 0, "id": Catalog.TRAIL_MORE[lap][(step % long) / Catalog.TRAIL[0].size()]}
		return {"coins": Catalog.TRAIL_CHEST, "id": ""}
	return {"coins": 0, "id": one} if one is String else {"coins": int(one), "id": ""}


## Steps along the trail; everything on the way belongs to the player at once, the walk itself is shown later (Trail).
func trail_walk(count: int) -> void:
	for i in count:
		var prize := trail_prize(floe.steps)
		floe.steps += 1
		if prize.coins > 0:
			add_coins(prize.coins)
		elif (prize.id as String).begins_with("glider_"):
			if not prize.id in floe.gliders:
				floe.gliders.append(prize.id)
			if not prize.id in floe.won:
				floe.won.append(prize.id)
		elif not prize.id in floe.won:
			floe.won.append(prize.id)
	save_game()


## Puts on something from the trail; "" = back to the ordinary one of this slot.
func wear_look(slot: String, id: String) -> void:
	if slot == "glider":
		use_glider(id)
	elif id == "" or id in floe.won:
		floe[slot] = id
		save_game()


## Always three tasks: two that can be done everywhere and one for the big island.
func floe_tasks() -> Array:
	while floe.tasks.size() < 3:
		_new_task("")
	return floe.tasks


func _new_task(after: String) -> void:
	var there: Array = floe.tasks.map(func(one: Dictionary) -> String: return one.id)
	var anywhere := there.filter(func(id: String) -> bool: return not Catalog.FLOE_TASKS[id].island).size()
	var kinds := Catalog.FLOE_TASKS.keys().filter(func(id: String) -> bool:
		return not id in there and id != after and Catalog.FLOE_TASKS[id].island == (anywhere >= 2))
	var id: String = kinds.pick_random()
	floe.tasks.append({"id": id, "goal": (Catalog.FLOE_TASKS[id].goals as Array).pick_random(), "have": 0})


## Something for a task has been done. Returns the task when it has just moved on (or {}).
func floe_did(what: String, count := 1) -> Dictionary:
	for one: Dictionary in floe_tasks():
		if one.id == what and one.have < one.goal:
			one.have = mini(one.goal, one.have + count)
			return one
	return {}


## How many steps a round is worth: always one, one more for winning and for every finished task. New tasks take the
## place of the finished ones. Returns {steps, tasks: ids of the finished ones}.
func _trail_round(place: int) -> Dictionary:
	var done: Array[String] = []
	for one: Dictionary in floe_tasks():
		if one.have >= one.goal:
			done.append(one.id)
	floe.tasks = floe.tasks.filter(func(one: Dictionary) -> bool: return one.have < one.goal)
	for id in done:
		_new_task(id)
	var steps := 1 + int(place == 1) + done.size()
	trail_walk(steps)
	return {"steps": steps, "tasks": done}


static func _known_gliders(data: Dictionary) -> Dictionary:
	var mine: Array = []
	var saved: Variant = data.get("gliders")
	if saved is Array:
		for id: Variant in saved:
			if id is String and Catalog.GLIDERS.has(id) and not id in mine:  # -1: from the trail
				mine.append(id)
	for id: String in _known_trail(data).won:
		if id.begins_with("glider_") and not id in mine:
			mine.append(id)
	var now: Variant = data.get("glider")
	return {"gliders": mine, "glider": now if now is String and Catalog.GLIDERS.has(now) and (Catalog.GLIDERS[now] == 0 or now in mine) else "umbrella"}


func has_glider(id: String) -> bool:
	return Catalog.GLIDERS[id] == 0 or id in floe.gliders


func use_glider(id: String) -> void:
	if has_glider(id):
		floe.glider = id
		save_game()


## Bought and taken at once.
func buy_glider(id: String) -> bool:
	if has_glider(id) or Catalog.GLIDERS[id] < 0 or coins < Catalog.GLIDERS[id]:
		return false
	floe.gliders.append(id)
	floe.glider = id
	add_coins(-Catalog.GLIDERS[id])
	save_game()
	return true


## A finished round, saved at once. Returns {coins, best: a better place than ever, steps along the trail, tasks: the finished ones}.
## mode: last = the big island, team or solo = a small arena.
func floe_over(place: int, cubes: int, mode := "last") -> Dictionary:
	var prizes: Array = Catalog.FLOE_PRIZES[mode]
	place = clampi(place, 1, prizes.size())
	var better: bool = mode == "last" and (floe.best == 0 or place < int(floe.best))
	if better:
		floe.best = place
	floe.rounds += 1
	floe.wins += int(place == 1)
	var prize := roundi((int(prizes[place - 1]) + cubes * int(Catalog.FLOE_CUBE[mode])) * Catalog.FLOE_MORE[floe.hard])
	add_coins(prize)
	return {"coins": prize, "best": better}.merged(_trail_round(place))


# --- kart racing ---

static func _known_kart(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"level": clampf(_number(data.get("level", 0.0)), 0.0, 1.0), "races": maxi(0, int(_number(data.get("races")))), "wins": maxi(0, int(_number(data.get("wins")))),
		"tracks": [], "cars": [], "car": "red", "best": {}, "auto": data.get("auto") is bool and data.auto, "seen": data.get("seen") is bool and data.seen}
	for list: Array in [["tracks", Catalog.KART_TRACKS], ["cars", Catalog.KARTS]]:
		var some: Variant = data.get(list[0])
		if some is Array:
			for id: Variant in some:
				if id is String and (list[1] as Dictionary).has(id) and not id in out_[list[0]]:
					out_[list[0]].append(id)
	var car: Variant = data.get("car")
	if car is String and Catalog.KARTS.has(car) and (Catalog.KARTS[car] == 0 or car in out_.cars):
		out_.car = car
	var best: Variant = data.get("best")
	if best is Dictionary:
		for id: Variant in best:
			if id is String and Catalog.KART_TRACKS.has(id) and int(_number(best[id])) in range(1, 9):
				out_.best[id] = int(_number(best[id]))
	out_.career = _known_career(data.get("career"))
	out_.balloons = _known_balloons(data.get("balloons"))
	out_.trims = []
	out_.looks = {}
	out_.ghost = not (data.get("ghost") is bool) or data.ghost
	var trims: Variant = data.get("trims")
	for kind in KartLook.KINDS:
		for id: String in Catalog.KART_LOOKS[kind]:
			if trims is Array and kind + "_" + id in trims or kind + "_" + id in KartCareer.won(out_.career.gold):
				out_.trims.append(kind + "_" + id)
	var looks: Variant = data.get("looks")
	if looks is Dictionary:
		for id: Variant in looks:
			if id is String and Catalog.KARTS.has(id):
				var look := KartLook.known(looks[id])
				for kind: String in look.keys():
					if not kind + "_" + str(look[kind]) in out_.trims:
						look.erase(kind)
				out_.looks[id] = look
	return out_


## The balloon battle: arenas that were bought, the best places, how good the others are, two teams or everybody alone.
static func _known_balloons(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"arenas": [], "best": {}, "level": clampf(_number(data.get("level", 0.0)), 0.0, 1.0), "teams": data.get("teams") is bool and data.teams, "popped": maxi(0, int(_number(data.get("popped"))))}
	var some: Variant = data.get("arenas")
	var best: Variant = data.get("best")
	for id: String in Catalog.KART_ARENAS:
		if some is Array and id in some:
			out_.arenas.append(id)
		if best is Dictionary and int(_number(best.get(id))) in range(1, 9):
			out_.best[id] = int(_number(best[id]))
	return out_


func arena_open(id: String) -> bool:
	return Catalog.KART_ARENAS[id] == 0 or id in kart.balloons.arenas


func buy_arena(id: String) -> bool:
	return not arena_open(id) and _buy_for_kart(id, Catalog.KART_ARENAS[id], kart.balloons.arenas)


## A finished balloon battle. Returns the same as kart_over(); the place counts only when everybody is alone.
func balloons_over(id: String, place: int, teams: bool, popped: int, found: int) -> Dictionary:
	var its: Dictionary = kart.balloons
	var at := clampi(place, 1, 2 if teams else Catalog.KART_COINS.size()) - 1
	var prize := Catalog.BALLOON_TEAM_COINS[at] if teams else Catalog.KART_COINS[at]
	var better: bool = not teams and place < int(its.best.get(id, 9))
	if better:
		its.best[id] = place
	its.level = clampf(float(its.level) + (Catalog.BALLOON_TEAM_LEVEL[at] if teams else Catalog.KART_LEVEL[at]), 0.0, 1.0)
	its.popped += popped
	kart.races += 1
	kart.wins += int(place == 1)
	kart.seen = true
	ride = 0
	add_coins(prize + found)
	progress("coins", found)
	save_game()
	return {"coins": prize + found, "prize": prize, "best": better}


## What a kart wears (KartLook): {kind: id}.
func kart_look(car: String) -> Dictionary:
	return (kart.looks.get(car, {}) as Dictionary).duplicate()


func has_look(kind: String, id: String) -> bool:
	return id == "" or kind + "_" + id in kart.trims


func buy_look(kind: String, id: String) -> bool:
	return not has_look(kind, id) and Catalog.KART_LOOKS[kind][id] > 0 and _buy_for_kart(kind + "_" + id, Catalog.KART_LOOKS[kind][id], kart.trims)


## id "" = as the kart was made.
func dress_kart(car: String, kind: String, id: String) -> void:
	if not has_look(kind, id):
		return
	if not kart.looks.has(car):
		kart.looks[car] = {}
	if id == "":
		kart.looks[car].erase(kind)
	else:
		kart.looks[car][kind] = id
	save_game()


## stars: 0..3 for every stop of the map, screws, parts: steps of each, cups: lands whose champion was beaten, fails: lost races at the next stop,
## season: how often the map began again, gold: golden cups, told: of so many of them the map has already shown the prize. fails2, season2: the same for the
## second map (KartCareer), map: the one looked at last.
static func _known_career(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"stars": [], "screws": clampi(int(_number(data.get("screws"))), 0, 9999), "parts": {}, "cups": [], "fails": clampi(int(_number(data.get("fails"))), 0, 9),
		"season": clampi(int(_number(data.get("season", 1))), 1, 9999), "gold": maxi(0, int(_number(data.get("gold")))),
		"season2": clampi(int(_number(data.get("season2", 1))), 1, 9999), "fails2": clampi(int(_number(data.get("fails2"))), 0, 9), "map": clampi(int(_number(data.get("map"))), 0, 1)}
	out_.told = clampi(int(_number(data.get("told"))), 0, out_.gold)
	var stars: Variant = data.get("stars")
	for i in KartCareer.TRACKS.size():
		out_.stars.append(clampi(int(_number(stars[i])), 0, 3) if stars is Array and i < (stars as Array).size() else 0)
	var parts: Variant = data.get("parts")
	for part in KartCareer.PARTS:
		out_.parts[part] = clampi(int(_number(parts.get(part))), 0, KartCareer.PRICES.size()) if parts is Dictionary else 0
	var cups: Variant = data.get("cups")
	if cups is Array:
		for land in KartCareer.LANDS:
			if land in cups:
				out_.cups.append(land)
	return out_


## The first stop of a map (-1 = the one looked at last) that is not done yet; after the last one the arena.
func career_stop(map := -1) -> int:
	if map < 0:
		map = kart.career.map
	var next := (kart.career.stars as Array).find(0, KartCareer.FIRST[map])
	return next if next >= 0 and next < KartCareer.FINALS[map] else KartCareer.FINALS[map]


## What a map has for itself: "season" or "fails".
static func _of_map(what: String, map: int) -> String:
	return what + ("2" if map == 1 else "")


func career_season(map: int) -> int:
	return kart.career[_of_map("season", map)]


## The stop as it is in its season.
func career_at(stop: int) -> Dictionary:
	return KartCareer.at(stop, career_season(KartCareer.map_of(stop)))


## What the opponents of a stop depend on, for KartCareer.level() and extra(): the stop, its lost races, its season and all steps of the parts.
func career_hard(stop: int) -> Array:
	var map := KartCareer.map_of(stop)
	return [stop, int(kart.career[_of_map("fails", map)]), career_season(map), kart.career.parts.values().reduce(func(sum: int, one: int) -> int: return sum + one, 0)]


func look_at_map(map: int) -> void:
	kart.career.map = map
	save_game()


func part_price(part: String) -> int:
	var step: int = kart.career.parts[part]
	return KartCareer.PRICES[step] if step < KartCareer.PRICES.size() else -1


func can_buy_part() -> bool:
	return KartCareer.PARTS.any(func(part: String) -> bool: return part_price(part) > 0 and part_price(part) <= int(kart.career.screws))


func buy_part(part: String) -> bool:
	var price := part_price(part)
	if price < 0 or int(kart.career.screws) < price:
		return false
	kart.career.screws -= price
	kart.career.parts[part] += 1
	save_game()
	return true


## Every part is ready: screws become coins.
func sell_screws() -> bool:
	if KartCareer.PARTS.any(func(part: String) -> bool: return part_price(part) > 0) or int(kart.career.screws) < KartCareer.TRADE.x:
		return false
	kart.career.screws -= KartCareer.TRADE.x
	add_coins(KartCareer.TRADE.y)
	save_game()
	return true


## The prizes of the golden cups that nobody has seen yet; from now on they are known.
func new_prizes() -> Array[String]:
	var out: Array[String] = KartCareer.won(kart.career.gold).filter(func(one: String) -> bool: return not one in KartCareer.won(kart.career.told))
	if int(kart.career.told) != int(kart.career.gold):
		kart.career.told = kart.career.gold
		save_game()
	return out


## A finished race of the career, saved at once. champions: their places. Returns what kart_over() does and {passed, stars, screws, cup: "" or the land or
## "gold", car: "" or the new kart, first: passed for the first time}.
func career_over(stop: int, place: int, champions: Array[int], found: int, screws: int, popped := 0) -> Dictionary:
	var career: Dictionary = kart.career
	var at := career_at(stop)
	var fails := _of_map("fails", KartCareer.map_of(stop))
	career.map = KartCareer.map_of(stop)
	var track: String = at.track
	var level: float = kart.level
	var out_: Dictionary
	if at.balloons:
		level = kart.balloons.level
		out_ = balloons_over(track, place, false, popped, found)
		kart.balloons.level = level
	else:
		out_ = kart_over(track, place, found)
		kart.level = level  # the free races have their own opponents
	var good := KartCareer.passed(stop, place, champions)
	var prize := KartCareer.SCREWS[clampi(place, 1, KartCareer.SCREWS.size()) - 1] + screws
	var fresh: bool = good and int(career.stars[stop]) == 0
	out_.merge({"passed": good, "stars": KartCareer.stars(place) if good else 0, "cup": "", "car": "", "first": fresh})
	if good:
		career.stars[stop] = maxi(int(career.stars[stop]), KartCareer.stars(place))
		if not at.balloons and not kart_open(track):
			kart.tracks.append(track)
	if fresh:
		career[fails] = 0
		if KartCareer.is_final(stop):
			out_.cup = "gold"
			career.gold += 1
			KartLook.number = career.gold
			for thing in KartCareer.won(career.gold):
				if not thing in kart.trims:
					kart.trims.append(thing)
			if KartCareer.prize(career.gold) == "":
				out_.coins += KartCareer.SEASON_COINS
				add_coins(KartCareer.SEASON_COINS)
			prize += KartCareer.FINAL_SCREWS
		elif KartCareer.is_champion(stop):
			var land := KartCareer.land_of(stop)
			out_.cup = land
			prize += KartCareer.CUP_SCREWS
			if not land in career.cups:
				career.cups.append(land)
			var car := KartCareer.CARS[land]
			if not has_kart(car):
				kart.cars.append(car)
				out_.car = car
	elif not good and stop == career_stop():
		career[fails] = mini(int(career[fails]) + 1, 9)
	career.screws = mini(int(career.screws) + prize, 9999)
	out_.screws = prize
	save_game()
	return out_


## After the golden cup the map can begin again, with quicker opponents. Cups, karts, parts and the other map stay.
func new_season(map := 0) -> void:
	if int(kart.career.stars[KartCareer.FINALS[map]]) == 0:
		return
	for i in range(KartCareer.FIRST[map], KartCareer.FINALS[map] + 1):
		kart.career.stars[i] = 0
	kart.career[_of_map("season", map)] += 1
	kart.career[_of_map("fails", map)] = 0
	save_game()


# --- the penguin crowd ---

static func _known_flock(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	return {"best": clampi(int(_number(data.get("best"))), 0, 9999), "runs": maxi(0, int(_number(data.get("runs")))), "seen": data.get("seen") is bool and data.seen}


# --- the hug game ---

## best = most snowmen in one round, land = the chosen one, lands = bought ones, wins = giants beaten in each (every one makes it a little harder), fails = rounds
## lost there since the last win (each makes it a little easier), parts = made better for ever, friend = does somebody run along, buddy = who.
static func _known_hugs(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"best": clampi(int(_number(data.get("best"))), 0, 99999), "land": "meadow", "lands": ["meadow"], "wins": {}, "fails": {}, "parts": {},
		"friend": data.get("friend") is bool and data.friend, "buddy": data.buddy if data.get("buddy") is String and Catalog.RARITY.has(data.buddy) else "",
		"seen": data.get("seen") is bool and data.seen}
	if data.get("lands") is Array:
		for one: Variant in data.lands:
			if one is String and Catalog.HUGS_LANDS.has(one) and not one in out_.lands:
				out_.lands.append(one)
	if data.get("land") is String and data.land in out_.lands:
		out_.land = data.land
	for what: String in ["wins", "fails"]:
		if data.get(what) is Dictionary:
			for land: String in Catalog.HUGS_LANDS:
				if data[what].has(land):
					out_[what][land] = clampi(int(_number(data[what][land])), 0, 9999)
	if data.get("parts") is Dictionary:
		for what: String in Catalog.HUGS_PARTS:
			out_.parts[what] = clampi(int(_number(data.parts.get(what))), 0, Catalog.HUGS_PARTS[what].size())
	return out_


# --- the superheroes ---

## held = how often the power button has been held down (up to HELD in hero.gd it asks for it), fame = stars, medal = the last one that was shown, trail = the pictures behind the hero;
## found = names of the golden fish (HeroBook.FISH), gems = of the crystals (CRYSTALS), hero = the suit worn last, films = every robot comes with a film, crew = the friends chosen in the base, foes = how often each great foe was beaten, helps = good deeds, stars = course: best number of stars.
static func _known_hero(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"found": [], "hero": "captain", "stars": {}, "helps": 0, "gems": [], "robot": "", "calls": {}, "films": false, "foes": {}, "crew": [], "fame": clampi(int(_number(data.get("fame"))), 0, 999999), "medal": 1, "trail": "", "held": clampi(int(_number(data.get("held", 0))), 0, 9)}
	var rank_: int = _sea_rank(out_.fame).rank
	out_.medal = clampi(int(_number(data.get("medal", 1))), 1, rank_)
	if data.get("trail") is String and Catalog.HERO_TRAILS.has(data.trail) and Catalog.HERO_TRAILS[data.trail] <= rank_:
		out_.trail = data.trail
	if data.get("found") is Array:
		for one: Variant in data.found:
			if one is String and HeroBook.FISH.has(one) and not one in out_.found:
				out_.found.append(one)
	if data.get("gems") is Array:
		for one: Variant in data.gems:
			if one is String and HeroBook.CRYSTALS.has(one) and not one in out_.gems:
				out_.gems.append(one)
	if data.get("robot") is String and HeroBook.ROBOTS.has(data.robot):
		out_.robot = data.robot
	if data.get("calls") is Dictionary:  # how often each robot has come: now and then with a film
		for id in HeroBook.ROBOTS:
			if data.calls.has(id):
				out_.calls[id] = clampi(int(_number(data.calls[id])), 0, 999999)
	if data.get("foes") is Dictionary:  # how often each great foe has been beaten
		for id in HeroVillains.ORDER:
			if data.foes.has(id):
				out_.foes[id] = clampi(int(_number(data.foes[id])), 0, 999999)
	if data.get("crew") is Array:  # the four friends chosen in the base
		for one: Variant in data.crew:
			if one is String and Catalog.RARITY.has(one) and not one in out_.crew and out_.crew.size() < 4:
				out_.crew.append(one)
	out_.films = data.get("films") == true
	out_.helps = clampi(int(_number(data.get("helps", 0))), 0, 999999)
	if data.get("hero") is String and HeroBook.HEROES.has(data.hero) and HeroBook.open(data.hero, out_.found.size(), out_.helps):
		out_.hero = data.hero
	if data.get("stars") is Dictionary:
		for course in HeroBook.COURSES:
			if data.stars.has(course.id):
				out_.stars[course.id] = clampi(int(_number(data.stars[course.id])), 0, 3)
	return out_


func hero_rank() -> Dictionary:
	return _sea_rank(hero.get("fame", 0))


## Stars of fame for something a hero does. Medals wait in next_hero_medal().
func add_hero_fame(what: String) -> int:
	hero["fame"] = int(hero.get("fame", 0)) + Catalog.HERO_FAME[what]
	return Catalog.HERO_FAME[what]


## The next medal that was not shown yet and what it brings; empty = none.
func next_hero_medal() -> Dictionary:
	var last := int(hero.get("medal", 1))
	if last >= int(hero_rank().rank):
		return {}
	hero["medal"] = last + 1
	var gives := Catalog.hero_rank_gives(last + 1).duplicate()
	gives["rank"] = last + 1
	if gives.has("foam"):
		hero["trail"] = gives.foam
	save_game()
	return gives


func wear_hero_trail(id: String) -> void:
	if id == "" or Catalog.HERO_TRAILS.has(id) and Catalog.HERO_TRAILS[id] <= int(hero_rank().rank):
		hero["trail"] = id
		save_game()


## 0 = as good as it gets.
func hugs_price(what: String) -> int:
	var level: int = hugs.parts.get(what, 0)
	return Catalog.HUGS_PARTS[what][level] if level < Catalog.HUGS_PARTS[what].size() else 0


func buy_hugs_part(what: String) -> bool:
	var price := hugs_price(what)
	if price == 0 or coins < price:
		return false
	add_coins(-price)
	hugs.parts[what] = int(hugs.parts.get(what, 0)) + 1
	save_game()
	return true


func buy_hugs_land(land: String) -> bool:
	if land in hugs.lands or coins < Catalog.HUGS_LANDS[land]:
		return false
	add_coins(-Catalog.HUGS_LANDS[land])
	hugs.lands.append(land)
	hugs.land = land
	save_game()
	return true


## How hard this land is now: wins make it harder, lost rounds easier again.
func hugs_level(land: String) -> int:
	return maxi(-3, int(hugs.wins.get(land, 0)) - int(hugs.fails.get(land, 0)))


# --- the building site ---

## number = which site it is, down = houses knocked down so far, bones = of the dinosaurs, machines = bought ones, now = the one used last, mode = site, town or own,
## town = which town is to be flattened, paid = its coins so far.
static func _known_site(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"number": maxi(0, int(_number(data.get("number")))), "down": maxi(0, int(_number(data.get("down")))), "bones": maxi(0, int(_number(data.get("bones")))),
		"earned": maxi(0, int(_number(data.get("earned")))), "machines": [], "now": "excavator", "seen": data.get("seen") is bool and data.seen,
		"looked": data.get("looked") is bool and data.looked, "night": data.get("night") is bool and data.night, "leap": clampf(_number(data.get("leap")), 0.0, 60.0),
		"mode": data.mode if data.get("mode") is String and data.mode in ["town", "own"] else "site", "town": maxi(0, int(_number(data.get("town")))), "paid": maxi(0, int(_number(data.get("paid"))))}
	var some: Variant = data.get("machines")
	if some is Array:
		for one: Variant in some:
			if one is String and Catalog.SITE_MACHINES.has(one) and not one in out_.machines:
				out_.machines.append(one)
	var last: Variant = data.get("now")
	if last is String and Catalog.SITE_MACHINES.has(last) and (Catalog.SITE_MACHINES[last] == 0 or last in out_.machines):
		out_.now = last
	return out_


func has_machine(kind: String) -> bool:
	return Catalog.SITE_MACHINES[kind] == 0 or kind in site.machines


func buy_machine(kind: String) -> bool:
	if has_machine(kind) or coins < Catalog.SITE_MACHINES[kind]:
		return false
	coins -= Catalog.SITE_MACHINES[kind]
	site.machines.append(kind)
	save_game()
	return true


# --- the factory of inventions ---

static func _known_factory(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"hall": clampi(int(_number(data.get("hall"))), 0, FactoryBook.HALLS.size() - 1), "stars": maxi(0, int(_number(data.get("stars")))), "things": [], "orders": [],
		"store": {}, "made": {}, "rate": {}, "left": _number(data.get("left")), "seen": data.get("seen") is bool and data.seen}
	var some: Variant = data.get("things")
	if some is Array:
		for one: Variant in some:
			if one is Array and (one as Array).size() == 5 and one[0] is String and FactoryBook.KINDS.has(one[0]) and one[0] != "plate" and one[4] is String and (one[4] == "" or FactoryBook.INVENTIONS.has(one[4])):
				out_.things.append([one[0], int(_number(one[1])), int(_number(one[2])), posmod(int(_number(one[3])), 4), one[4]])
	var orders: Variant = data.get("orders")
	if orders is Array:
		for one: Variant in (orders as Array).slice(0, FactoryBook.PLACES):
			var good: bool = one is Dictionary and one.get("what") is String and FactoryBook.WORTH.has(one.what) and one.get("who") is String and Catalog.RARITY.has(one.who)
			out_.orders.append({"what": one.what, "need": clampi(int(_number(one.get("need"))), 1, 20), "have": clampi(int(_number(one.get("have"))), 0, 19), "coins": clampi(int(_number(one.get("coins"))), 0, 200),
				"who": one.who} if good else {})
			if good and int(out_.orders[-1].have) >= int(out_.orders[-1].need):
				out_.orders[-1] = {}
	for list: String in ["store", "made", "rate"]:
		var numbers: Variant = data.get(list)
		if numbers is Dictionary:
			for what: Variant in numbers:
				if what is String and FactoryBook.WORTH.has(what) and _number(numbers[what]) > 0.0:
					out_[list][what] = _number(numbers[what]) if list == "rate" else int(_number(numbers[what]))
	return out_


func kart_open(id: String) -> bool:
	return Catalog.KART_TRACKS[id] == 0 or id in kart.tracks


func has_kart(id: String) -> bool:
	return Catalog.KARTS[id] == 0 or id in kart.cars


func buy_kart_track(id: String) -> bool:
	return not kart_open(id) and _buy_for_kart(id, Catalog.KART_TRACKS[id], kart.tracks)


func buy_kart(id: String) -> bool:
	return not has_kart(id) and Catalog.KARTS[id] > 0 and _buy_for_kart(id, Catalog.KARTS[id], kart.cars)


func _buy_for_kart(id: String, price: int, list: Array) -> bool:
	if coins < price:
		return false
	list.append(id)
	add_coins(-price)
	save_game()
	return true


## A finished race: coins, saved at once. Returns {coins: all together, prize, best: a better place than ever}.
func kart_over(id: String, place: int, found: int) -> Dictionary:
	var at := clampi(place, 1, Catalog.KART_COINS.size()) - 1
	var prize := Catalog.KART_COINS[at]
	var better: bool = place < int(kart.best.get(id, 9))
	if better:
		kart.best[id] = place
	kart.races += 1
	kart.wins += int(place == 1)
	kart.level = clampf(float(kart.level) + Catalog.KART_LEVEL[at], 0.0, 1.0)
	kart.seen = true
	ride = 0
	add_coins(prize + found)
	progress("coins", found)
	save_game()
	return {"coins": prize + found, "prize": prize, "best": better}


# --- the open sea ---

static func _known_sea(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"ships": [], "ship": "boat", "crew": [], "voyage": {}, "wins": maxi(0, int(_number(data.get("wins")))), "seen": data.get("seen") is bool and data.seen, "stars": {}, "flags": [], "ammo": "ball", "parts": {}, "looks": [], "wear": {}, "kraken": clampi(int(_number(data.get("kraken"))), 0, 9999), "fame": clampi(int(_number(data.get("fame"))), 0, 999999), "medal": 1, "foam": ""}
	out_.medal = clampi(int(_number(data.get("medal", 1))), 1, int(_sea_rank(out_.fame).rank))
	if data.get("foam") is String and Catalog.SEA_FOAMS.has(data.foam) and Catalog.SEA_FOAMS[data.foam] <= int(_sea_rank(out_.fame).rank):
		out_.foam = data.foam
	var stars_: Variant = data.get("stars")
	if stars_ is Dictionary:
		for id: Variant in stars_:
			if _is_island(id):
				out_.stars[id] = clampi(int(_number(stars_[id])), 0, 7)
	for list: Array in [["ships", Catalog.SHIPS], ["crew", Catalog.RARITY]]:
		var some: Variant = data.get(list[0])
		if some is Array:
			for id: Variant in some:
				if id is String and (list[1] as Dictionary).has(id) and not id in out_[list[0]]:
					out_[list[0]].append(id)
	if data.get("flags") is Array:  # of ships that were boarded
		for id: Variant in data.flags:
			if id is String and SeaShip.RIVALS.has(id) and not id in out_.flags:
				out_.flags.append(id)
	var parts_: Variant = data.get("parts")
	if parts_ is Dictionary:
		for what: String in Catalog.SEA_PARTS:
			out_.parts[what] = clampi(int(_number(parts_.get(what))), 0, (Catalog.SEA_PARTS[what].prices as Array).size())
	if data.get("looks") is Array:  # kind_id
		for id: Variant in data.looks:
			if id is String and _is_sea_look(id.get_slice("_", 0), id.get_slice("_", 1)) and not id in out_.looks:
				out_.looks.append(id)
	if data.get("wear") is Dictionary:
		for one: Variant in data.wear:
			if Catalog.SHIPS.has(one) and data.wear[one] is Dictionary:
				var on := {}
				for kind: String in Catalog.SEA_LOOKS:
					var id: Variant = data.wear[one].get(kind)
					if id is String and "%s_%s" % [kind, id] in out_.looks:
						on[kind] = id
				out_.wear[one] = on
	if data.get("ammo") is String and SeaAmmo.KINDS.has(data.ammo):
		out_.ammo = data.ammo
	var ship: Variant = data.get("ship")
	if ship is String and Catalog.SHIPS.has(ship) and (Catalog.SHIPS[ship] == 0 or ship in out_.ships):
		out_.ship = ship
	var trip: Variant = data.get("voyage")
	if trip is Dictionary:
		var keep: Dictionary = out_.voyage
		var at: Variant = trip.get("at")
		if at is Array and at.size() == 3:
			keep.at = at.map(func(one: Variant) -> float: return _number(one))
		keep.level = clampf(_number(trip.get("level")), 0.0, 1.0)
		for what: String in ["found", "jobs"]:
			keep[what] = maxi(0, int(_number(trip.get(what))))
		keep.rich = clampi(int(_number(trip.get("rich", -1))), -1, 19)
		keep.crosses = []
		if trip.get("crosses") is Array:
			for one: Variant in trip.crosses:
				if int(_number(one)) in range(20) and not int(_number(one)) in keep.crosses:
					keep.crosses.append(int(_number(one)))
		if keep.rich >= 0 and not keep.rich in keep.crosses:
			keep.rich = -1
		keep.quests = []
		if trip.get("quests") is Array:
			for one: Variant in trip.quests:
				if one is Dictionary and keep.quests.size() < 2 and one.get("kind") in ["rescue", "parcel"] and one.get("to") is String and SeaChart.PLACES.has(one.to):
					keep.quests.append({"kind": one.kind, "from": int(_number(one.get("from"))) if one.kind == "rescue" else SeaChart.HOME, "to": one.to,
						"have": one.get("have") is bool and one.have, "who": int(_number(one.get("who")))})
		keep.buried = []
		if trip.get("buried") is Array:
			for one: Variant in trip.buried:
				if one is Dictionary and keep.buried.size() < SeaVoyage.BURIED and _is_island(one.get("island")):
					keep.buried.append({"island": one.island, "spot": clampi(int(_number(one.get("spot"))), 0, 4)})
		keep.help = {}
		var asks: Variant = trip.get("help")
		if asks is Dictionary and _is_island(asks.get("island")) and asks.get("kind") in SeaLand.LOST:
			keep.help = {"island": asks.island, "kind": asks.kind}
	return out_


static func _is_sea_look(kind: String, id: String) -> bool:
	return Catalog.SEA_LOOKS.has(kind) and (Catalog.SEA_LOOKS[kind] as Dictionary).has(id)


static func _sea_rank(stars_: int) -> Dictionary:
	var rank := 1
	while stars_ >= Catalog.sea_rank_need(rank):
		stars_ -= Catalog.sea_rank_need(rank)
		rank += 1
	return {"rank": rank, "have": stars_, "need": Catalog.sea_rank_need(rank)}


## {rank, have, need}: the medal of pirate fame and the way to the next one.
func sea_rank() -> Dictionary:
	return _sea_rank(sea.fame)


## Stars of fame for something nice at sea. Medals wait in next_medal().
func add_sea_fame(what: String) -> int:
	sea.fame += Catalog.SEA_FAME[what]
	return Catalog.SEA_FAME[what]


## The next medal that was not shown yet, with its coins; empty = none.
func next_medal() -> Dictionary:
	if int(sea.medal) >= int(sea_rank().rank):
		return {}
	sea.medal += 1
	var gives := Catalog.sea_rank_gives(sea.medal).duplicate()
	gives["rank"] = sea.medal
	if gives.has("foam"):
		sea.foam = gives.foam
	save_game()
	return gives


## What bubbles up behind the ship, "" = nothing.
func sea_foam() -> String:
	return sea.foam


func wear_sea_foam(id: String) -> void:
	if id == "" or Catalog.SEA_FOAMS.has(id) and Catalog.SEA_FOAMS[id] <= int(sea_rank().rank):
		sea.foam = id
		save_game()


## Price of the next level of a part of the ships; 0 = it cannot get any better.
func sea_part_price(what: String) -> int:
	var prices: Array = Catalog.SEA_PARTS[what].prices
	var level_: int = sea.parts.get(what, 0)
	return prices[level_] if level_ < prices.size() else 0


func buy_sea_part(what: String) -> bool:
	var price := sea_part_price(what)
	if price == 0 or coins < price:
		return false
	add_coins(-price)
	sea.parts[what] = int(sea.parts.get(what, 0)) + 1
	save_game()
	return true


## What all parts give now (SeaShip.parts).
func sea_parts() -> Dictionary:
	var out_ := {}
	for what: String in Catalog.SEA_PARTS:
		var level_: int = sea.parts.get(what, 0)
		if level_ > 0:
			out_[what] = float(Catalog.SEA_PARTS[what].gives[level_ - 1])
	return out_


func has_sea_look(kind: String, id: String) -> bool:
	return id == "" or "%s_%s" % [kind, id] in sea.looks


## Bought and put on this ship at once.
func buy_sea_look(ship: String, kind: String, id: String) -> bool:
	if has_sea_look(kind, id) or int(Catalog.SEA_LOOKS[kind][id]) < 0 or coins < int(Catalog.SEA_LOOKS[kind][id]):
		return false
	add_coins(-int(Catalog.SEA_LOOKS[kind][id]))
	sea.looks.append("%s_%s" % [kind, id])
	wear_sea_look(ship, kind, id)
	return true


## "" = as the ship was built.
func wear_sea_look(ship: String, kind: String, id: String) -> void:
	if not has_sea_look(kind, id):
		return
	if not sea.wear.has(ship):
		sea.wear[ship] = {}
	sea.wear[ship][kind] = id
	save_game()


static func _is_island(id: Variant) -> bool:
	return id is String and SeaChart.PLACES.has(id) and SeaChart.PLACES[id].has("walk")


func has_ship(id: String) -> bool:
	return Catalog.SHIPS[id] == 0 or id in sea.ships


func buy_ship(id: String) -> bool:
	if has_ship(id) or coins < Catalog.SHIPS[id]:
		return false
	sea.ships.append(id)
	sea.ship = id
	add_coins(-Catalog.SHIPS[id])
	save_game()
	return true


# --- football ---

static func _known_football(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"level": clampf(_number(data.get("level", 0.0)), 0.0, 1.0), "cup": clampi(int(_number(data.get("cup"))), 0, Catalog.FOOTBALL_CUP - 1),
		"fields": [], "mates": [], "seen": data.get("seen") is bool and data.seen}
	for what: String in ["matches", "wins", "goals", "cups"]:
		out_[what] = maxi(0, int(_number(data.get(what))))
	for list: Array in [["fields", Catalog.FOOTBALL_FIELDS], ["mates", Catalog.RARITY]]:
		var some: Variant = data.get(list[0])
		if some is Array:
			for id: Variant in some:
				if id is String and (list[1] as Dictionary).has(id) and not id in out_[list[0]]:
					out_[list[0]].append(id)
	return out_


func football_open(id: String) -> bool:
	return Catalog.FOOTBALL_FIELDS[id] == 0 or id in football.fields


func buy_football_field(id: String) -> bool:
	if football_open(id) or coins < Catalog.FOOTBALL_FIELDS[id]:
		return false
	football.fields.append(id)
	add_coins(-Catalog.FOOTBALL_FIELDS[id])
	save_game()
	return true


## A finished match, saved at once. Returns {coins: all together, cup: a cup has been won}.
func football_over(won: bool, goals: int) -> Dictionary:
	var prize := Catalog.FOOTBALL_COINS[int(not won)] + mini(goals, Catalog.FOOTBALL_GOALS) * Catalog.FOOTBALL_GOAL
	football.matches += 1
	football.goals += goals
	football.level = clampf(float(football.level) + Catalog.FOOTBALL_LEVEL[int(not won)], 0.0, 1.0)
	football.seen = true
	var cup := false
	if won:
		football.wins += 1
		football.cup += 1
		if football.cup >= Catalog.FOOTBALL_CUP:
			football.cup = 0
			football.cups += 1
			cup = true
			prize += Catalog.FOOTBALL_CUP_COINS
	add_coins(prize)
	save_game()
	return {"coins": prize, "cup": cup}


# --- the snowball battle ---

## battle = {season: which one, from 1; steps: walked on its road; taken: stops whose reward has been taken; looks, frames, arenas: won for ever; look, frame: worn now, "" = none;
## cups: won rounds, never taken away; rounds; level: how good opponents are; seen: the hand has shown how to play; pressed: the green button is known, too; gold: star shows since
## the last golden one; gifts: free eggs; penguins: {species: [rounds, wins, bought level]}; wear: {species: {spark, dance: what it shows, seen: level at which the player looked last}}; day: {day, who, left};
## mode: the way to play chosen last (Catalog.BATTLE_MODES); land: the big map, "" = another one every time; hunt: how good opponents are there;
## yeti: how strong the big yeti is; naps: how often he was put to bed}.
static func _known_battle(saved: Variant) -> Dictionary:
	var data: Dictionary = saved if saved is Dictionary else {}
	var out_ := {"level": clampf(_number(data.get("level", Catalog.BATTLE_START)), 0.0, Catalog.BATTLE_LEVELS), "seen": data.get("seen") is bool and data.seen, "pressed": data.get("pressed") is bool and data.pressed,
		"gold": clampi(int(_number(data.get("gold"))), 0, BattleFighter.GOLD), "look": "", "penguins": {}, "day": {},
		"mode": data.mode if data.get("mode") is String and Catalog.BATTLE_MODES.has(data.mode) else "fish", "land": data.land if data.get("land") is String and data.land in BattleArena.LANDS else "",
		"hunt": clampf(_number(data.get("hunt", Catalog.BATTLE_HUNT)), 0.0, Catalog.BATTLE_LEVELS),
		"yeti": clampf(_number(data.get("yeti", Catalog.BATTLE_HUNT)), 0.0, Catalog.BATTLE_LEVELS)}
	for what: String in ["cups", "rounds", "gifts", "naps", "steps"]:
		out_[what] = maxi(0, int(_number(data.get(what))))
	var some: Variant = data.get("penguins")
	if some is Dictionary:
		for species: Variant in some:
			var one: Variant = some[species]
			if species is String and Catalog.THROWS.has(species) and one is Array and (one as Array).size() == 3:
				out_.penguins[species] = [maxi(0, int(_number(one[0]))), maxi(0, int(_number(one[1]))), clampi(int(_number(one[2])), 1, Catalog.BATTLE_UPGRADES.size() + 1)]
	out_["season"] = maxi(1, int(_number(data.get("season", 1))))
	out_["taken"] = _list(data.get("taken")).map(func(stop: Variant) -> int: return int(_number(stop))).filter(func(stop: int) -> bool: return stop >= 0 and stop < Catalog.BATTLE_STOPS.size() - 1 and Catalog.battle_far(stop) <= int(out_.steps))
	out_["looks"] = _list(data.get("looks")).filter(func(look: Variant) -> bool: return look is String and Catalog.BATTLE_LOOKS.has(look))
	out_["frames"] = _list(data.get("frames")).filter(func(frame: Variant) -> bool: return frame is String and frame in Catalog.BATTLE_FRAMES)
	out_["arenas"] = _list(data.get("arenas")).map(func(arena: Variant) -> int: return int(_number(arena))).filter(func(arena: int) -> bool: return arena in [2, 3])
	if data.has("road"):
		_old_road(out_, maxi(0, int(_number(data.road))))
	for what: String in ["look", "frame"]:  # the old road put its snowballs on by itself, now they are chosen
		out_[what] = data[what] if not data.has("road") and data.get(what) is String and data[what] in out_[what + "s"] else ""
	out_["wear"] = {}
	var wear: Variant = data.get("wear")
	if wear is Dictionary:
		for species: Variant in wear:
			if species is String and Catalog.THROWS.has(species) and wear[species] is Dictionary:
				var own: Dictionary = wear[species]
				out_.wear[species] = {"seen": maxi(1, int(_number(own.get("seen", 1))))}
				for kind: String in ["spark", "dance"]:
					if own.get(kind) is String:
						out_.wear[species][kind] = own[kind]
	var day: Variant = data.get("day")
	if day is Dictionary and day.get("day") is String and day.get("who") is String and Catalog.THROWS.has(day.who):
		out_.day = {"day": day.day, "who": day.who, "left": clampi(int(_number(day.get("left"))), 0, Catalog.BATTLE_DAY)}
	return out_


## An old save: everything the cup road had given stays, what was waiting to be taken comes, too, and the cups after that are steps on the first season road.
static func _old_road(own: Dictionary, road: int) -> void:
	var last := 0
	var owed := 0
	for i in Catalog.BATTLE_OLD_ROAD.size():
		var step: Array = Catalog.BATTLE_OLD_ROAD[i]
		if int(own.cups) < int(step[0]):
			break
		last = step[0]
		match step[1]:
			"look":
				own.looks.append(step[2])
			"arena":
				own.arenas.append(step[2])
			"egg":
				own.gifts += int(i >= road)
			"coins":
				owed += int(step[2]) if i >= road else 0
	while last >= 105 and int(own.cups) >= last + 15:  # it went on: 60 coins for every 15 cups
		last += 15
		owed += 60 if Catalog.BATTLE_OLD_ROAD.size() + (last - 105) / 15 > road else 0
	if owed > 0:
		own["owed"] = owed
	own.steps = mini((int(own.cups) - last) * Catalog.BATTLE_STEPS[0], Catalog.battle_far(4))


static func _list(value: Variant) -> Array:
	return value if value is Array else []


static func _number(value: Variant) -> float:
	return float(value) if (value is float or value is int) and is_finite(value) else 0.0


## Opponents a bit better or easier next time.
static func next_level(level: float, won: bool) -> float:
	return clampf(level + (0.5 if won else -1.5), 0.0, Catalog.BATTLE_LEVELS)


## [rounds, wins, level] of a penguin.
func battle_of(species: String) -> Array:
	return battle.penguins.get(species, [0, 0, 1])


## The endless level of a penguin: {rank, have, need}. It comes from the rounds and wins, so nothing can ever get lost.
func battle_rank(species: String) -> Dictionary:
	return Catalog.battle_rank(int(battle_of(species)[0]) + int(battle_of(species)[1]))


## Sparks or dances (kind = spark or dance) a penguin has won, in the order they came.
func battle_things(species: String, kind: String, until := 0) -> Array[String]:
	var out_: Array[String] = []
	for rank in range(2, (until if until > 0 else int(battle_rank(species).rank)) + 1):
		var gives := Catalog.battle_rank_gives(species, rank)
		if gives.has(kind):
			out_.append(gives[kind])
	return out_


## The sparks or the dance a penguin shows, "" = none.
func battle_worn(species: String, kind: String) -> String:
	var id: String = battle.wear.get(species, {}).get(kind, "")
	return id if id in battle_things(species, kind) else ""


func battle_put_on(species: String, kind: String, id: String) -> void:
	if id == "" or id in battle_things(species, kind):
		_battle_wear(species)[kind] = id
		save_game()


## Has it won something the player has not looked at yet?
func battle_news(species: String) -> bool:
	var seen: int = battle.wear.get(species, {}).get("seen", 1)
	for kind: String in ["spark", "dance"]:
		if battle_things(species, kind).size() > battle_things(species, kind, seen).size():
			return true
	return false


func battle_looked(species: String) -> void:
	if battle_news(species):
		_battle_wear(species)["seen"] = int(battle_rank(species).rank)
		save_game()


func _battle_wear(species: String) -> Dictionary:
	if not battle.wear.has(species):
		battle.wear[species] = {}
	return battle.wear[species]


## Penguins that have finished a round.
func battle_tried() -> int:
	return battle.penguins.keys().filter(func(species: String) -> bool: return int(battle.penguins[species][0]) > 0).size()


## Price of the next battle level; 0 = it has all of them.
func battle_price(species: String) -> int:
	var level: int = battle_of(species)[2]
	return Catalog.BATTLE_UPGRADES[level - 1] if level <= Catalog.BATTLE_UPGRADES.size() else 0


func buy_battle_level(species: String) -> bool:
	var price := battle_price(species)
	if price == 0 or coins < price or not species in penguins:
		return false
	var one := battle_of(species).duplicate()
	one[2] = int(one[2]) + 1
	battle.penguins[species] = one
	add_coins(-price)
	save_game()
	return true


## Who is the penguin of the day, and how many double rounds are left: {day, who, left}.
func battle_day(day := date()) -> Dictionary:
	if battle.day.get("day", "") != day or not battle.day.who in penguins:
		var choice := penguins.filter(func(species: String) -> bool: return species != battle.day.get("who", ""))
		battle.day = {"day": day, "who": choice.pick_random(), "left": Catalog.BATTLE_DAY}
	return battle.day


## A finished round: coins, a cup, the level; saved at once. fish = caught by the player, cracks = its hits on the other safe.
## Returns {coins: all, fish, first: for a new penguin, double, rank: a new level (0 = none), gives: what it brought (its coins are in coins), points: for the level, cup, steps}.
func battle_over(species: String, won: bool, fish: int, cracks := 0) -> Dictionary:
	battle.level = next_level(battle.level, won)
	return _battle_paid(species, won, Catalog.BATTLE_COINS[0 if won else 1] + Catalog.battle_fish(fish) + mini(cracks, Catalog.BATTLE_CRACKS), fish)


## The same for the big yeti: he is stronger next time when the penguins have put him to bed; stage = how far they came.
func yeti_over(species: String, beaten: bool, fish: int, cracks: int, stage: int) -> Dictionary:
	battle.yeti = next_level(battle.yeti, beaten)
	battle.naps = int(battle.naps) + int(beaten)
	return _battle_paid(species, beaten, (Catalog.BATTLE_YETI[3] if beaten else Catalog.BATTLE_YETI[clampi(stage, 0, 2)]) + Catalog.battle_fish(fish) + mini(cracks, Catalog.BATTLE_CRACKS), fish)


## The same for a round on a big map: place = 0 for the best team, points = snowmen made by the player.
func hunt_over(species: String, mode: String, place: int, points: int, fish: int) -> Dictionary:
	var how: Dictionary = Catalog.BATTLE_MODES[mode]
	battle.hunt = next_hunt(battle.hunt, place, how.teams)
	var got := _battle_paid(species, place < Catalog.battle_podium(mode), int(how.coins[mini(place, how.coins.size() - 1)]) + Catalog.battle_hunted(points, fish), fish)
	got["place"] = place
	return got


static func next_hunt(level: float, place: int, teams: int) -> float:
	return clampf(level + (0.6 if place == 0 else 0.0 if place * 2 < teams else -0.9), 0.0, Catalog.BATTLE_LEVELS)


func _battle_paid(species: String, won: bool, count: int, fish: int) -> Dictionary:
	var day := battle_day()
	var rank: int = battle_rank(species).rank
	var one := battle_of(species).duplicate()
	var first := int(one[0]) == 0
	one[0] = int(one[0]) + 1
	one[1] = int(one[1]) + int(won)
	battle.penguins[species] = one
	battle.rounds += 1
	battle.cups += int(won)
	battle.steps += Catalog.BATTLE_STEPS[0 if won else 1]
	var double: bool = day.who == species and int(day.left) > 0
	if double:
		day.left = int(day.left) - 1
		count *= 2
	if first:
		count += Catalog.BATTLE_FIRST
	var gives := {}
	if int(battle_rank(species).rank) > rank:
		gives = Catalog.battle_rank_gives(species, rank + 1)
		count += int(gives.get("coins", 0))
	ride = 0
	add_coins(count)
	save_game()
	return {"coins": count, "fish": fish, "first": first, "double": double, "rank": rank + 1 if not gives.is_empty() else 0, "gives": gives, "points": int(won) + 1, "cup": won, "steps": Catalog.BATTLE_STEPS[0 if won else 1]}


## What a stop of this season gives: a thing the player has already becomes coins.
func season_stop(stop: int) -> Dictionary:
	var gives := Catalog.battle_stop(battle.season, stop)
	if not stop in battle.taken:
		for what: String in ["look", "frame", "arena"]:
			if gives.has(what) and (gives[what] in battle[what + "s"] or what == "arena" and not int(gives.arena) in BattleArena.numbers()):
				return {"coins": Catalog.BATTLE_INSTEAD}
	return gives


## Reached, but its reward has not been taken.
func season_ready(stop: int) -> bool:
	return not stop in battle.taken and int(battle.steps) >= Catalog.battle_far(stop)


## The first stop whose reward waits or is still to be reached; the last one is the chest.
func season_next() -> int:
	for stop in Catalog.BATTLE_STOPS.size():
		if not stop in battle.taken:
			return stop
	return Catalog.BATTLE_STOPS.size() - 1


## Takes the reward of a stop when it is ready; saved at once. Returns what came, empty = not yet.
func season_take(stop: int) -> Dictionary:
	if stop < 0 or stop >= Catalog.BATTLE_STOPS.size() - 1 or not season_ready(stop):
		return {}
	var gives := season_stop(stop)
	battle.taken.append(stop)
	if gives.has("egg"):
		battle.gifts += 1
	for what: String in ["look", "frame", "arena"]:
		if gives.has(what):
			battle[what + "s"].append(gives[what])
	if gives.has("coins"):
		add_coins(gives.coins)
	save_game()
	return gives


## The chest at the end: what was still waiting on the road comes, too, and the next season begins; steps that are left go along.
## Returns {coins: all, egg, land: whose medal, things: [{look}, {frame}, ...] nobody had taken}. Empty = not yet.
func season_over() -> Dictionary:
	var last := Catalog.BATTLE_STOPS.size() - 1
	if not season_ready(last):
		return {}
	var out_ := {"coins": int(Catalog.BATTLE_SEASON[last].chest), "egg": 1, "land": Catalog.battle_land(battle.season), "things": []}
	for stop in last:
		var gives := season_take(stop)
		out_.coins += int(gives.get("coins", 0))
		out_.egg += int(gives.get("egg", 0))
		if gives.has("look") or gives.has("frame"):
			out_.things.append(gives)
	battle.gifts += 1
	add_coins(Catalog.BATTLE_SEASON[last].chest)
	battle.steps = int(battle.steps) - Catalog.battle_far(last)
	battle.season += 1
	battle.taken = []
	save_game()
	return out_


## Medals of finished seasons: how many of a land.
func season_medals(land: String) -> int:
	var number := Catalog.BATTLE_LANDS.find(land)
	return maxi(0, ceili((int(battle.season) - 1 - number) / float(Catalog.BATTLE_LANDS.size())))


## Puts on a snowball or a frame ("" = none); kind = look or frame.
func season_wear(kind: String, what: String) -> void:
	if what == "" or what in battle[kind + "s"]:
		battle[kind] = what
		save_game()


## Small arenas for the rounds, only those whose model is in the game.
func battle_arenas() -> Array[int]:
	var out_: Array[int] = [1]
	for number: int in battle.arenas:
		if number in BattleArena.numbers():
			out_.append(number)
	out_.sort()
	return out_


# --- every day something new ---

## Tests live on a day of their own: the place of the treasure depends on the day, and so does everybody's way through the bay.
static var pretended := ""


static func date() -> String:
	return Time.get_date_string_from_system() if pretended == "" else pretended


## Gives new tasks and a new treasure when a new day has come. True = it has.
func new_day(day := date()) -> bool:
	if daily.get("day", "") == day:
		return false
	var care: Array[String] = ["hand", "sponge", "brush", "fish"]
	care.shuffle()
	var tasks: Array = []
	for kind: String in [care[0], care[1], ["metres", "coins"].pick_random()]:
		tasks.append({"kind": kind, "goal": (Catalog.TASKS[kind].goals as Array).pick_random(), "done": 0, "taken": false})
	daily = {"day": day, "tasks": tasks, "bonus": false, "treasure": false}
	return true


## Something has been done that may be a task of the day.
func progress(kind: String, amount := 1) -> void:
	for task: Dictionary in daily.get("tasks", []):
		if task.kind != kind or int(task.done) >= int(task.goal):
			continue
		task.done = maxi(task.done, amount) if kind == "metres" else int(task.done) + amount
		if int(task.done) >= int(task.goal):
			task.done = task.goal
			task_done.emit(kind)


static func task_ready(task: Dictionary) -> bool:
	return int(task.done) >= int(task.goal) and not task.taken


func bonus_ready() -> bool:
	return not daily.is_empty() and not daily.bonus and (daily.tasks as Array).all(func(task: Dictionary) -> bool: return task.taken)


## How many rewards wait.
func rewards() -> int:
	return (daily.get("tasks", []) as Array).filter(task_ready).size() + int(bonus_ready())


## The coins for a task (its number) or for all of them (-1); 0 = nothing yet.
func take_reward(number: int) -> int:
	var count := 0
	if number < 0:
		if bonus_ready():
			daily.bonus = true
			count = Catalog.DAY_BONUS
	elif task_ready(daily.tasks[number]):
		daily.tasks[number].taken = true
		count = Catalog.TASKS[daily.tasks[number].kind].coins
	if count > 0:
		add_coins(count)
		save_game()
	return count


## Saved at once, before the chest opens. Returns {find, new, coins}: something new as long as there is anything.
func dig_treasure() -> Dictionary:
	daily.treasure = true
	var left := Catalog.FINDS.filter(func(thing: String) -> bool: return not thing in finds)
	var fresh := not left.is_empty()
	var thing: String = left.pick_random() if fresh else finds.pick_random()
	var count := randi_range(25, 45) if fresh else randi_range(60, 100)
	if fresh:
		finds.append(thing)
	add_coins(count)
	save_game()
	return {"find": thing, "new": fresh, "coins": count}


## The day from the save; nothing when something is wrong with it (then a new one is made).
static func _known_day(saved: Variant) -> Dictionary:
	if not saved is Dictionary or not (saved as Dictionary).get("tasks") is Array or not (saved as Dictionary).get("day") is String:
		return {}
	var tasks: Array = []
	for task: Variant in saved.tasks:
		if not task is Dictionary or not Catalog.TASKS.has((task as Dictionary).get("kind", "")):
			return {}
		tasks.append({"kind": task.kind, "goal": maxi(1, int(task.get("goal", 1))), "done": int(task.get("done", 0)), "taken": bool(task.get("taken", false))})
	return {"day": saved.day, "tasks": tasks, "bonus": bool(saved.get("bonus", false)), "treasure": bool(saved.get("treasure", false))}


## A list of penguins from the save without doubles and unknown ones; it always begins with the given ones.
static func _known(list: Variant, first: Array[String]) -> Array[String]:
	var found := first.duplicate()
	if list is Array:
		for species: Variant in list:
			if species is String and Catalog.RARITY.has(species) and not species in found:
				found.append(species)
	return found


## The contents of a save file, or an empty dictionary when it is missing or broken.
static func _read(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(file)) != OK or not parser.data is Dictionary:
		return {}
	return parser.data if (parser.data as Dictionary).has("version") else {}


# --- something new: the red dots on the buttons ---

func _album_size() -> int:
	return penguins.size() + things.size() + finds.size()


func album_news() -> bool:
	return _album_size() > int(seen.album)


func see_album() -> void:
	if int(seen.album) != _album_size():
		seen.album = _album_size()
		save_game()


## Nobody has been in the ice house yet.
func house_news() -> bool:
	return room_now == ""


func games_news() -> bool:
	return Catalog.GAMES.keys().any(func(id: String) -> bool: return Catalog.game_open(id) and not id in seen.games)


func see_games() -> void:
	if games_news():
		seen.games = Catalog.GAMES.keys().filter(func(id: String) -> bool: return Catalog.game_open(id) or id in seen.games)
		save_game()


## The number under the picture of a game: metres of the slide, cups of the battle.
func game_score(id: String) -> int:
	if id == "battle":
		var battle: Variant = get("battle")
		return int((battle as Dictionary).get("cups", 0)) if battle is Dictionary else 0
	if id == "race":
		return int(race.wins)
	if id == "floe":
		return int(floe.wins)
	if id == "football":
		return int(football.cups)
	if id == "kart":
		return int(kart.wins)
	if id == "sea":
		return int(sea.voyage.get("found", 0))
	if id == "factory":
		return int(factory.stars)
	if id == "flock":
		return int(flock.best)
	if id == "hugs":
		return int(hugs.best)
	if id == "hero":
		return hero.found.size()
	if id == "site":
		return int(site.down)
	return int(records.get(id, 0))


## A save from before the dots: everything the player has is known already. Read after the penguins and things.
func _load_seen(saved: Variant) -> void:
	var data: Dictionary = saved if saved is Dictionary else {}
	var album: Variant = data.get("album")
	seen = {"album": clampi(int(album), 0, _album_size()) if album is float or album is int else _album_size(), "games": ["slide"]}
	var games: Variant = data.get("games")
	if games is Array:
		for id: Variant in games:
			if id is String and Catalog.GAMES.has(id) and not id in seen.games:
				seen.games.append(id)


# --- the ice house ---

## What a room looks like: {wall, floor}.
func look_of(room_id: String) -> Dictionary:
	return looks.get(room_id, {"wall": Catalog.ROOMS[room_id].wall, "floor": Catalog.ROOMS[room_id].floor})


## Pieces standing in a room; "" = in the box.
func pieces_in(room_id: String) -> Array[String]:
	var out_: Array[String] = []
	out_.assign(furniture.keys().filter(func(id: String) -> bool: return furniture[id].room == room_id))
	return out_


## A room comes with the floor it is shown with.
func buy_room(room_id: String) -> bool:
	if room_id in rooms or coins < int(Catalog.ROOMS[room_id].price):
		return false
	rooms.append(room_id)
	for pattern: String in ["wall_" + str(Catalog.ROOMS[room_id].wall), "floor_" + str(Catalog.ROOMS[room_id].floor)]:
		if not pattern in patterns:
			patterns.append(pattern)
	add_coins(-int(Catalog.ROOMS[room_id].price))
	save_game()
	return true


## place = {room, x, z, turn}.
func buy_furniture(id: String, place: Dictionary) -> bool:
	if furniture.has(id) or coins < int(Catalog.FURNITURE[id].price):
		return false
	furniture[id] = place.duplicate()
	add_coins(-int(Catalog.FURNITURE[id].price))
	save_game()
	return true


func place_furniture(id: String, place: Dictionary) -> void:
	if furniture.has(id):
		furniture[id] = place.duplicate()
		save_game()


func buy_pattern(pattern: String) -> bool:
	if pattern in patterns or coins < Catalog.PATTERN_PRICE:
		return false
	patterns.append(pattern)
	add_coins(-Catalog.PATTERN_PRICE)
	save_game()
	return true


## Puts a pattern the player has on the walls or the floor of a room ("wall_fish").
func use_pattern(room_id: String, pattern: String) -> void:
	if pattern in patterns:
		var look := look_of(room_id).duplicate()
		look[pattern.get_slice("_", 0)] = pattern.get_slice("_", 1)
		looks[room_id] = look
		save_game()


## Whatever is wrong in the save is left out, nothing the player has is lost: a piece without a good place goes to the box.
func _load_house(saved: Variant) -> void:
	var data: Dictionary = saved if saved is Dictionary else {}
	rooms.assign(["living"])
	var bought: Variant = data.get("rooms")
	if bought is Array:
		for id: Variant in bought:
			if id is String and Catalog.ROOMS.has(id) and not id in rooms:
				rooms.append(id)
	furniture.clear()
	var have: Variant = data.get("furniture")
	if have is Dictionary:
		for id: Variant in have:
			if not id is String or not Catalog.FURNITURE.has(id):
				continue
			var at: Dictionary = have[id] if have[id] is Dictionary else {}
			var numbers := ["x", "z", "turn"].all(func(key: String) -> bool: return at.get(key) is float or at.get(key) is int)
			var where: Variant = at.get("room", "")
			var known: bool = numbers and where is String and where in rooms
			furniture[id] = {"room": where if known else "", "x": float(at.x) if numbers else 0.0, "z": float(at.z) if numbers else 0.0, "turn": posmod(int(at.turn), 8) if numbers else 0}
	for id: String in Catalog.FIRST_FURNITURE:
		if not furniture.has(id):
			furniture[id] = Catalog.FIRST_FURNITURE[id].duplicate()
	patterns.assign(["wall_" + Catalog.WALLS[0], "floor_" + Catalog.FLOORS[0]])
	var papers: Variant = data.get("patterns")
	if papers is Array:
		for pattern: Variant in papers:
			if pattern is String and _is_pattern(pattern) and not pattern in patterns:
				patterns.append(pattern)
	looks.clear()
	var chosen: Variant = data.get("looks")
	if chosen is Dictionary:
		for id: String in rooms:
			var look: Variant = (chosen as Dictionary).get(id)
			if look is Dictionary and look.get("wall") in Catalog.WALLS and look.get("floor") in Catalog.FLOORS:
				looks[id] = {"wall": look.wall, "floor": look.floor}
	var now: Variant = data.get("now", "")
	room_now = now if now is String and now in rooms else ""


static func _is_pattern(pattern: String) -> bool:
	return pattern.begins_with("wall_") and pattern.trim_prefix("wall_") in Catalog.WALLS or pattern.begins_with("floor_") and pattern.trim_prefix("floor_") in Catalog.FLOORS
