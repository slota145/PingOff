class_name SeaLand
extends RefCounted
## Ashore, the rules without any picture: walking on an island, digging, coins on the way, somebody who needs help and what there is to play with.
## All places are metres of the island's own model. Nothing can be lost and nothing hurries.

signal picked(at: Vector2)
## One push of the shovel; left = how many are still needed.
signal dug(spot: Dictionary, left: int)
## what: chest, find
signal opened(spot: Dictionary)
## what: ask, item, done
signal helped(what: String, at: Vector2)

const SPEED := 5.2
const HITS := 3
const MOUNDS := 2
const FIND_COINS := 8
const HELP_COINS := 40
const PLAY_COINS := 10
const ALL_COINS := 100
## Bits of Save.sea.stars.
const TREASURE := 1
const HELP := 2
const PLAY := 4
const REACH := 2.1
const ITEMS := 3
## What somebody may have lost.
const LOST: Array[String] = ["chicks", "fish", "shell", "gem", "teddy"]

## What to do at a place written in islands.json (stops). at = where to stand if not there, near = where it is, top = up there, water = how high it stands.
const PLAYS: Dictionary[String, Dictionary] = {
	"harbor": {"market": {"kind": "snack"}, "lighthouse": {"kind": "look", "top": Vector3(20, 28.5, -14.5)}, "house": {"kind": "dance"}, "shipyard": {"kind": "ships"}},
	"palm_a": {"top": {"kind": "look"}, "palms": {"kind": "coconut", "near": Vector3(-12, 8.4, 4)}},
	"palm_b": {"hut": {"kind": "snack"}, "fire": {"kind": "dance", "near": Vector3(-10, 5, -6)}, "beach": {"kind": "coconut", "near": Vector3(-20, 9, 10)}},
	"palm_c": {"wreck": {"kind": "bell", "near": Vector3(-21, 5, 5)}, "palms": {"kind": "coconut", "near": Vector3(23, 9.6, -4)}, "bay": {"kind": "dance"}},
	"igloo": {"cave": {"kind": "chime", "near": Vector3(3, 6, -19)}, "igloo": {"kind": "snack"}, "igloo_2": {"kind": "snack"}, "pond": {"kind": "skate"}},
	"temple": {"fish": {"kind": "fountain", "near": Vector3(9.5, 7.2, -12.0), "at": Vector2(9.5, -6.5)}, "bridge": {"kind": "dance"}, "lookout": {"kind": "look"}},
	"volcano": {"spring": {"kind": "bath", "near": Vector3(-19, 4.8, 3.5)}, "spring_2": {"kind": "bath", "near": Vector3(22.5, 4.8, 4.0)}, "crater": {"kind": "fountain", "near": Vector3(1.5, 26.5, -16.5)},
		"beach": {"kind": "dance"}},
	"mushroom": {"giant": {"kind": "look", "top": Vector3(3.5, 25.7, -14)}, "mushrooms": {"kind": "bounce"}, "crystals": {"kind": "chime", "near": Vector3(22, 5, 6.2)}},
	"night": {"pond": {"kind": "bath", "near": Vector3(3.5, 3.9, -6)}, "mountain": {"kind": "look"}, "crystals": {"kind": "chime", "near": Vector3(17.5, 5, -5.8)}, "palms": {"kind": "coconut", "near": Vector3(-12.5, 11.4, 7.5)}},
}
## How long each play takes, in seconds.
const LONG: Dictionary[String, float] = {"snack": 4.0, "look": 7.0, "dance": 5.0, "coconut": 4.0, "bell": 4.0, "chime": 4.6, "skate": 5.0, "fountain": 5.0, "bath": 6.5, "bounce": 5.0}

var id := ""
var model := ""
var deck: SeaDeck
var at := Vector2.ZERO
var yaw := PI
var walked := 0.0
## Where the captain has walked: the others come behind.
var trail := PackedVector2Array()
var pier := Vector2.ZERO
var coins: Array[Vector2] = []
## [{at, kind: chest or find, hits, open}]
var spots: Array[Dictionary] = []
## {} or {kind, at, asked, items: [{at, have}], done}
var help: Dictionary = {}
var stops: Dictionary = {}
var random := RandomNumberGenerator.new()
## The way home (or anywhere) by itself.
var path := PackedVector2Array()


## dig = number of the place with the cross or -1; want = what somebody has lost or "".
func _init(place: String, dig := -1, want := "", fresh := true, seed_ := 0) -> void:
	id = place
	model = SeaChart.PLACES[id].model
	random.seed = seed_ if seed_ != 0 else randi()
	var shape := SeaChart.shape(model)
	deck = SeaDeck.new(shape.walk)
	var top: Array = shape.pier_top
	pier = deck.nearest(Vector2(top[0], top[2]))
	at = deck.nearest(pier + Vector2(0, -4.5))  # already on the way, the ship stands behind
	trail.append(pier)
	trail.append(at)
	for stop: String in PLAYS.get(model, {}):
		var one: Array = shape.stops[stop]
		stops[stop] = {"at": deck.nearest(PLAYS[model][stop].get("at", Vector2(one[0], one[2]))), "kind": PLAYS[model][stop].kind, "done": false}
	var digs: Array = shape.dig
	if dig >= 0:
		_spot(digs[dig % digs.size()], "chest")
	if fresh:
		var order := range(digs.size())
		for i in digs.size():
			var other: int = order.pop_at(random.randi() % order.size())
			if other != dig % digs.size() and spots.size() < MOUNDS + int(dig >= 0):
				_spot(digs[other], "find")
	if want != "":
		var there := _free_place(14.0, 5.0)
		help = {"kind": want, "at": there, "asked": false, "items": [], "done": false}
	if fresh:
		_lay_coins()


func _spot(one: Array, kind: String) -> void:
	spots.append({"at": deck.nearest(Vector2(one[0], one[2])), "kind": kind, "hits": 0, "open": false})


## Somewhere with room round it, not at the pier and not on something else.
func _free_place(from_pier: float, apart: float) -> Vector2:
	var best := Vector2.INF
	var far_best := -1.0
	for i in 500:
		var one := deck.place(Vector2i(random.randi() % deck.size.x, random.randi() % deck.size.y))
		var h := deck.height(one)
		if h < 0.7:
			continue
		var room := true
		for k in 8:
			room = room and absf(deck.height(one + Vector2.from_angle(TAU * k / 8.0) * 1.3) - h) < 0.45
		if not room or one.distance_to(pier) < from_pier:
			continue
		var far := 99.0
		for spot in spots:
			far = minf(far, one.distance_to(spot.at))
		for stop: Dictionary in stops.values():
			far = minf(far, one.distance_to(stop.at) + 1.5)
		if not help.is_empty():
			far = minf(far, one.distance_to(help.at))
			for item: Dictionary in help.items:
				far = minf(far, one.distance_to(item.at) * 0.8)
		if far >= apart:
			return one
		if far > far_best:
			far_best = far
			best = one
	return best if best != Vector2.INF else pier


## Coins show the way: from the pier to the first thing worth it, some more round the other places.
func _lay_coins() -> void:
	var goal := first_goal()
	var way := deck.way(pier, goal)
	var last := pier
	for one in way:
		if one.distance_to(last) >= 2.6 and one.distance_to(pier) > 4.0 and one.distance_to(goal) > 2.4 and coins.size() < 12:
			coins.append(one)
			last = one
	for stop: Dictionary in stops.values():
		if stop.at.distance_to(goal) < 5.0:
			continue
		for k in 4:
			var one: Vector2 = stop.at + Vector2.from_angle(TAU * k / 4.0 + 0.4) * 2.6
			if absf(deck.height(one) - deck.height(stop.at)) < 0.5 and coins.size() < 22:
				coins.append(one)


func first_goal() -> Vector2:
	for spot in spots:
		if spot.kind == "chest":
			return spot.at
	if not help.is_empty():
		return help.at
	return spots[0].at if not spots.is_empty() else stops.values()[0].at


## Where to go next: {at, kind, item} or {}.
func goal() -> Dictionary:
	if not help.is_empty() and help.asked and not help.done:
		var near := {}
		for item: Dictionary in help.items:
			if not item.have and (near.is_empty() or at.distance_to(item.at) < at.distance_to(near.at)):
				near = item
		return {"at": near.at, "kind": "item"} if not near.is_empty() else {"at": help.at, "kind": "help"}
	for spot in spots:
		if spot.kind == "chest" and not spot.open:
			return {"at": spot.at, "kind": "chest"}
	if not help.is_empty() and not help.asked:
		return {"at": help.at, "kind": "help"}
	var best := {}
	for spot in spots:
		if not spot.open and (best.is_empty() or at.distance_to(spot.at) < at.distance_to(best.at)):
			best = {"at": spot.at, "kind": "find"}
	return best


func found() -> int:
	return help.items.filter(func(one: Dictionary) -> bool: return one.have).size() if not help.is_empty() else 0


# --- a moment ---

## way: where the thumb points, on the ground, 0..1 long. True if somebody walked.
func step(delta: float, way: Vector2) -> bool:
	var before := at
	if way != Vector2.ZERO:
		path.clear()
		at = _walk(at, way.limit_length(1.0) * SPEED * delta)
		if not help.is_empty() and at.distance_to(help.at) < 1.3 and at != help.at:  # not right through somebody
			at = _walk(at, (at - help.at).normalized() * (1.3 - at.distance_to(help.at)))
		yaw = atan2(way.x, way.y)
	elif not path.is_empty():
		var left := SPEED * 1.7 * delta
		while left > 0.0 and not path.is_empty():
			var to := path[0] - at
			if to.length() <= left:
				left -= to.length()
				at = path[0]
				path.remove_at(0)
			else:
				at += to.normalized() * left
				left = 0.0
			if to.length() > 0.01:
				yaw = atan2(to.x, to.y)
	var far := before.distance_to(at)
	walked += far
	if trail.is_empty() or trail[-1].distance_to(at) > 0.15:
		trail.append(at)
		if trail.size() > 90:
			trail = trail.slice(30)
	_meet()
	return far > 0.002


## Slides along whatever stands in the way.
func _walk(from: Vector2, by: Vector2) -> Vector2:
	var here := deck.height(from)
	for turn: float in [0.0, 0.5, -0.5, 0.95, -0.95, 1.35, -1.35]:
		var next := from + by.rotated(turn) * cos(turn)
		var h := deck.height(next)
		if h > SeaDeck.NO and absf(h - here) < 0.55:
			return next
	return from


## The place so many metres behind the captain, on the same path.
func behind(far: float) -> Vector2:
	var here := at
	for i in range(trail.size() - 1, -1, -1):
		var piece := here.distance_to(trail[i])
		if piece >= far and piece > 0.0001:
			return here.lerp(trail[i], far / piece)
		far -= piece
		here = trail[i]
	return here


func _meet() -> void:
	for coin in coins.duplicate():
		if at.distance_to(coin) < 1.25:
			coins.erase(coin)
			picked.emit(coin)
	if help.is_empty() or help.done:
		return
	if not help.asked:
		if at.distance_to(help.at) < 3.0:
			help.asked = true
			for i in ITEMS:
				help.items.append({"at": _free_place(7.0, 7.0), "have": false})
			helped.emit("ask", help.at)
		return
	for item: Dictionary in help.items:
		if not item.have and at.distance_to(item.at) < 1.6:
			item.have = true
			helped.emit("item", item.at)
	if found() == ITEMS and at.distance_to(help.at) < 3.2:
		help.done = true
		helped.emit("done", help.at)


## Everything that lies round here is taken before somebody plays.
func gather(wide: float) -> void:
	for coin in coins.duplicate():
		if at.distance_to(coin) < wide:
			coins.erase(coin)
			picked.emit(coin)


## What the big button does here: shovel, star (something to play with), ships, ship (back on board) or nothing.
func near() -> String:
	var spot := spot_here()
	if not spot.is_empty():
		return "shovel"
	var stop := stop_here()
	if stop != "":
		return "ships" if stops[stop].kind == "ships" else "star"
	return "ship" if at.distance_to(pier) < 3.5 else ""


func spot_here() -> Dictionary:
	for spot in spots:
		if not spot.open and at.distance_to(spot.at) < REACH:
			return spot
	return {}


func stop_here() -> String:
	var best := ""
	var least := 2.6
	for stop: String in stops:
		var far := at.distance_to(stops[stop].at)
		if far < least:
			least = far
			best = stop
	return best


## side: where the digger steps, so that the hole can be seen.
func dig(side := Vector2.ZERO) -> bool:
	var spot := spot_here()
	if spot.is_empty():
		return false
	spot.hits += 1
	for turn: float in [0.0, PI, 0.6, -0.6, PI / 2.0, -PI / 2.0]:
		var there: Vector2 = spot.at + side.rotated(turn) * 1.7
		if side != Vector2.ZERO and absf(deck.height(there) - deck.height(spot.at)) < 0.5:
			at = there
			break
	var to: Vector2 = spot.at - at
	if to.length() > 0.05:
		yaw = atan2(to.x, to.y)
	dug.emit(spot, HITS - int(spot.hits))
	if spot.hits >= HITS:
		spot.open = true
		opened.emit(spot)
	return true


func go_to(where: Vector2) -> void:
	path = deck.way(at, where)
	if path.is_empty():
		at = where
