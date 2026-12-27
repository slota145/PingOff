class_name FactoryThing
extends RefCounted
## One thing standing in the factory. Without graphics; the view keeps its own nodes.

var kind := ""
var role := ""
var at := Vector2i.ZERO
var size := 1
## Belts and arms: which way (FactoryBook.WAYS).
var way := 0
## What a machine makes.
var gives := ""
## What it has inside, and how many are ready.
var store: Dictionary[String, int] = {}
var ready := 0
## Seconds until the next piece is ready; < 0 = it does not work.
var left := -1.0
var time := 1.0
## Without work for so many seconds.
var idle := 0.0
## Belts, forks and bridges: what lies here, the first one in front: [what, how far 0..1, the way it came, the way it goes (forks), number].
var load: Array[Array] = []
## Arms: what it holds, 0 = over the place it takes from .. 1 = over the place it puts down.
var holds := ""
var swing := 0.0
var reach := 1
var turn := 0  # forks: the way used last


func _init(kind_: String, at_: Vector2i, way_ := 0, gives_ := "") -> void:
	var what: Dictionary = FactoryBook.KINDS[kind_]
	kind = kind_
	role = what.role
	at = at_
	size = what.size
	way = way_
	reach = what.get("reach", 1)
	time = what.get("time", 1.0)
	gives = what.get("gives", gives_)


func cells() -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for y in size:
		for x in size:
			out.append(at + Vector2i(x, y))
	return out


## Its middle on the floor, in tiles.
func middle() -> Vector2:
	return Vector2(at) + Vector2.ONE * size * 0.5


func makes() -> bool:
	return role == "maker" or role == "lab"


func needs() -> Dictionary:
	return FactoryBook.RECIPES.get(gives, {}) if makes() else {}


func working() -> bool:
	return left >= 0.0


## Could it use one more of this now?
func wants(what: String) -> bool:
	match role:
		"maker", "lab":
			var need := int(needs().get(what, 0))
			return need > 0 and store.get(what, 0) < need * 2 + 1
		"chest":
			return count() < 40
		"plate":
			return true
	return false


func count() -> int:
	var sum := 0
	for what in store:
		sum += store[what]
	return sum


## The first thing it lacks, "" = it has everything.
func lacks() -> String:
	var need := needs()
	for what: String in need:
		if store.get(what, 0) < int(need[what]):
			return what
	return ""


func written() -> Array:
	return [kind, at.x, at.y, way, gives if role == "lab" else ""]
