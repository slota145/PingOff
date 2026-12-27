class_name FlockRoad
extends RefCounted
## Plans the road of one run: four lands, gates, obstacles, coins, lonely penguins and eggs. The first land is another one every time.

const LANDS: Array[String] = ["ice", "candy", "beach", "night"]
const PIECE := 40.0
## Whole pieces only. Four of them take about a minute and a half (the first version was twice as long: too long for a child).
const LAND := 200.0
const HALF := 5.2
## The first row, and metres between the rows.
const FIRST := 34.0
const ROW := 21.0
const OBSTACLES: Array[String] = ["snowball", "broom", "glove", "hole", "pendulum", "block", "walrus", "fan", "springman", "ring", "ring_blue"]
## What stands where most of all; later lands borrow from the earlier ones.
const HOME: Dictionary[String, Array] = {
	"ice": ["snowball", "block", "hole", "springman"],
	"candy": ["ring", "glove", "springman", "ring_blue"],
	"beach": ["walrus", "pendulum", "ring", "hole"],
	"night": ["fan", "broom", "glove", "snowball"],
}
## Numbers on the gates grow along the way.
const PLUS: Array[int] = [3, 4, 6, 8, 10, 12, 15, 18, 20]
const MINUS: Array[int] = [2, 3, 5, 5, 8, 10]
const TWICE := 20

var lands: Array[String] = []
var items: Array[FlockItem] = []
var length := LAND * 4
## Other kinds of penguins that join on the way.
var guests: Array[String] = []
var rng := RandomNumberGenerator.new()


func _init(seed_ := 0, first := 0, who: Array = [], many := 4) -> void:
	rng.seed = seed_
	for i in many:
		lands.append(LANDS[(first + i) % LANDS.size()])
	length = LAND * many
	var all: Array = who.duplicate()
	for i in range(all.size() - 1, 0, -1):
		var k := rng.randi_range(0, i)
		var one: Variant = all[i]
		all[i] = all[k]
		all[k] = one
	guests.assign(all.slice(0, 6))
	if guests.is_empty():
		guests.append("kaniek")
	_plan()


func land_at(s: float) -> int:
	return clampi(int(s / LAND), 0, lands.size() - 1)


func _plan() -> void:
	var beat := 0
	var s := FIRST
	var gate := 0
	var last := ""
	var powers := 0
	while s < length - 34.0:
		var edge := fposmod(s, LAND)
		if edge < 9.0 or edge > LAND - 9.0:  # the way under the rainbow is free
			s += 9.0
			continue
		var land := land_at(s)
		var way := s / length
		match "GOGCOGNO"[beat % 8] if s > FIRST + ROW else "G":
			"G":
				var row := _add("gates", s)
				row.phase = gate
				gate += 1
				if rng.randf() < 0.45:
					_coins(s - 9.0, rng.randf_range(-3.5, 3.5))
			"O":
				var options: Array = HOME[lands[land]].duplicate()
				if land > 0:
					options.append(HOME[lands[land - 1]][rng.randi_range(0, 3)])
				options.erase(last)
				last = options[rng.randi_range(0, options.size() - 1)]
				_obstacle(last, s, way)
			"C":
				powers += 1
				if powers % 2 == 0:
					_add("magnet" if powers % 4 == 0 else "shield", s, rng.randf_range(-3.0, 3.0))
				else:
					_nest(s)
				if powers % 2 == 0:
					_coins(s + 7.5, rng.randf_range(-3.5, 3.5))
			"N":
				for i in 3:
					var one := _add("loner", s - 6.0 + 5.0 * i, rng.randf_range(-4.0, 4.0))
					one.who = guests[rng.randi_range(0, guests.size() - 1)]
				_coins(s + 7.0, rng.randf_range(-3.5, 3.5))
		beat += 1
		s += ROW
	items.sort_custom(func(a: FlockItem, b: FlockItem) -> bool: return a.s < b.s)


func _add(kind: String, s: float, x := 0.0) -> FlockItem:
	var item := FlockItem.new(kind, s, x)
	item.side = 1 if rng.randf() < 0.5 else -1
	item.phase = rng.randf_range(0.0, TAU)
	items.append(item)
	return item


func _nest(s: float) -> void:
	var nest := _add("nest", s, rng.randf_range(-3.6, 3.6))
	nest.who = guests[rng.randi_range(0, guests.size() - 1)]


## Coins in a triangle, a line or a wave.
func _coins(s: float, x: float) -> void:
	match rng.randi_range(0, 2):
		0:
			for row in 3:
				for k in row + 1:
					_add("coin", s + 1.5 - 1.3 * row, clampf(x + (k - row / 2.0) * 1.3, -4.7, 4.7))
		1:
			for k in 6:
				_add("coin", s - 3.6 + 1.4 * k, clampf(x, -4.4, 4.4))
		2:
			for k in 7:
				_add("coin", s - 4.2 + 1.4 * k, clampf(x + 1.6 * sin(k * 0.9), -4.7, 4.7))


## way: 0 at the start, 1 at the finish: later it is quicker and there may be two.
func _obstacle(kind: String, s: float, way: float) -> void:
	var item := _add(kind, s)
	item.pace = lerpf(0.75, 1.15, way)
	var two := way > 0.45 and rng.randf() < 0.55
	match kind:
		"glove":
			item.x = item.side * 4.75
			item.phase = rng.randf()
			if two:
				var other := _add(kind, s + 6.5, -item.side * 4.75)
				other.side = -item.side
				other.pace = item.pace
				other.phase = item.phase + 0.5
		"fan":
			item.x = item.side * 4.7
			var hole := _add("hole", s + 5.0, -item.side * 3.6)
			hole.pace = item.pace
		"broom":
			item.x = item.side * 2.3
		"hole":
			item.x = item.side * rng.randf_range(0.0, 3.4)
			if two:
				_add("hole", s + 5.5, -item.side * 2.4)
		"block":
			item.x = item.side * (2.7 if two else 1.6)
			if two:
				var other := _add(kind, s, -item.x)
				other.side = -item.side
				other.pace = item.pace
				other.phase = item.phase
		"walrus":
			item.x = item.side * 2.7
		"springman":
			item.x = item.side * (2.6 if two else 1.2)
			if two:
				var other := _add(kind, s + 6.0, -item.x)
				other.pace = item.pace
		"snowball":
			item.x = item.side * rng.randf_range(0.4, 2.6)
		"ring", "ring_blue":
			item.x = item.side * (1.0 if not two else 2.0)


## Writes the numbers when the crowd (count penguins) comes near, so that they always make sense.
func open_gates(row: FlockItem, count: int) -> void:
	var way := row.s / length
	var good := {"kind": "plus", "n": PLUS[clampi(int(way * 7.5) + rng.randi_range(0, 1), 0, PLUS.size() - 1)], "who": ""}
	if count >= 6 and count <= TWICE and rng.randf() < 0.35:
		good = {"kind": "twice", "n": 2, "who": ""}
	var other := {"kind": "minus", "n": MINUS[clampi(int(way * 4.0) + rng.randi_range(0, 1), 0, MINUS.size() - 1)], "who": ""}
	var turn := int(row.phase)
	if turn > 0:
		match turn % 5:
			2:
				other = {"kind": "gold", "n": 5 + int(way * 5.0), "who": ""}
			3:
				other = {"kind": "rainbow", "n": 0, "who": guests[rng.randi_range(0, guests.size() - 1)]}
			4:
				good.kind = "plus"
				good.n = maxi(int(good.n), 4)
				other = {"kind": "more", "n": PLUS[PLUS.find(int(good.n)) - rng.randi_range(1, 2)], "who": ""}
	row.gates.assign([good, other] if row.side > 0 else [other, good])
