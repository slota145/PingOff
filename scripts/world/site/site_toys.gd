class_name SiteToys
extends RefCounted
## Things the player puts anywhere on the building site: firework barrels that set each other off, a rocket, a box of fireworks, the golden button that starts them all,
## ramps, a trampoline, a landing cushion, a giant bowling ball, dominoes. No graphics here (site_toys_view.gd draws them). Everything is free and may be taken away again.

signal added(toy: Toy)
signal removed(toy: Toy)
## A fuse burns / it goes off / the box throws a star / the golden button goes down.
signal lit(toy: Toy)
signal boomed(toy: Toy, at: Vector3)
signal starred(at: Vector3)
signal pushed(toy: Toy)
## The ball or a domino has hit something (how hard, 0..1).
signal knocked(toy: Toy, how: float)
## A tree, a bench... has been hit and flies away.
signal tossed(toy: Toy)
## Water has put out a fuse or a fire / makes a plant grow / the duck has been squeezed.
signal doused(toy: Toy)
signal grew(toy: Toy)
signal squeaked(toy: Toy)

## far = half its size for bumping and for free places, most = so many at once (then the oldest goes), gap = between two while the button is held.
## A ramp has long, wide, high; top = how high a machine stands on it.
const KINDS: Dictionary[String, Dictionary] = {
	"barrel": {"far": 0.7, "most": 30, "gap": 2.0},
	"rocket": {"far": 1.2, "most": 8, "gap": 3.0},
	"box": {"far": 0.95, "most": 8, "gap": 2.6},
	"button": {"far": 1.35, "most": 3, "gap": 4.0},
	"ramp": {"far": 2.6, "most": 8, "gap": 6.0, "long": 5.0, "wide": 4.2, "high": 1.5},
	"jump": {"far": 2.9, "most": 6, "gap": 7.0, "long": 5.6, "wide": 4.2, "high": 2.8},
	"trampoline": {"far": 2.4, "most": 6, "gap": 5.5},
	"cushion": {"far": 3.0, "most": 4, "gap": 7.0},
	"ball": {"far": 1.3, "most": 5, "gap": 3.4},
	"domino": {"far": 0.8, "most": 60, "gap": 1.9},
	"pump": {"far": 1.2, "most": 5, "gap": 4.5},
	"fire": {"far": 1.0, "most": 10, "gap": 3.6},
	"duck": {"far": 1.15, "most": 6, "gap": 3.6},
	"tree": {"far": 0.8, "most": 20, "gap": 3.4, "decor": "d_tree"},
	"pine": {"far": 0.8, "most": 20, "gap": 3.2, "decor": "pine"},
	"flowers": {"far": 1.1, "most": 20, "gap": 2.6, "decor": "d_flowers"},
	"fence": {"far": 1.2, "most": 60, "gap": 2.4, "decor": "d_fence", "turn": PI / 2.0},
	"lamp": {"far": 0.5, "most": 20, "gap": 5.0, "decor": "d_lamp"},
	"bench": {"far": 1.0, "most": 12, "gap": 3.2, "decor": "d_bench"},
	"snowman": {"far": 0.95, "most": 12, "gap": 2.8, "decor": "d_snowman"},
	"flag": {"far": 0.5, "most": 16, "gap": 3.2, "decor": "d_flag"},
	"fountain": {"far": 1.5, "most": 6, "gap": 4.2, "decor": "d_fountain"},
	"letters": {"far": 0.6, "most": 8, "gap": 3.0, "decor": "d_letters", "turn": PI / 2.0},
	"gate": {"far": 2.1, "most": 5, "gap": 5.2, "decor": "d_gate"},
	"bridge": {"far": 1.7, "most": 5, "gap": 4.8, "decor": "d_bridge"},
}
const FIRE: Array[String] = ["barrel", "rocket", "box"]
const PUSH: Array[String] = ["barrel", "box", "ball", "duck"]
## What swims, and how deep it lies in the water. What grows when it is watered. What the magnet leaves alone.
const SWIMS: Dictionary[String, float] = {"barrel": 0.55, "box": 0.45, "ball": 0.95, "duck": 0.5}
const GROWS: Array[String] = ["tree", "pine", "flowers", "snowman"]
const HEAVY: Array[String] = ["ramp", "jump", "trampoline", "cushion", "fire", "bridge"]
## A pump finds a hole so far away, and gives so much (m3/s).
const HOSE := 6.0
const PUMPS := 2.2
const COLD := 14.0
## How tall they are when they hang on the magnet.
const TALLS: Dictionary[String, float] = {"barrel": 1.9, "box": 1.7, "button": 0.8, "domino": 3.0, "pump": 2.7, "duck": 2.4, "tree": 4.5, "pine": 5.0, "flowers": 1.2, "fence": 1.3, "lamp": 4.0,
	"bench": 1.4, "snowman": 3.0, "flag": 4.1, "fountain": 2.5, "letters": 2.5, "gate": 4.1}
const RADIUS := 1.3
const TALL := 3.0


class Toy:
	extends RefCounted
	var number := 0
	var kind := ""
	var at := Vector2.ZERO
	var high := 0.0
	var yaw := 0.0
	var move := Vector2.ZERO
	var spin := Basis.IDENTITY
	## Seconds until it goes off, INF = nobody has lit it.
	var fuse := INF
	## rocket: it flies (its place in the air, its way). box: so many stars are left.
	var flies := false
	var air := Vector3.ZERO
	var stars := 0
	## domino: how far it leans (radians, + = forwards), how fast; button: 1 = pressed.
	var lean := 0.0
	var fall := 0.0
	var down := 0.0
	var calm := 0.0
	var hit := false
	var age := 0.0
	## A thing for the town that flies off (its place is air): how fast, how it turns.
	var loose := false
	var throw := Vector3.ZERO
	var tumble := Vector3.ZERO
	## The magnet has it (its place is air).
	var held := false
	## How much it has grown, 0..1. pump: where its water goes (INF = no hole), whether some comes just now.
	var grown := 0.0
	var goal := Vector2.INF
	var flows := false
	var wet := false

	func place() -> Vector3:
		return Vector3(at.x, high, at.y)


var all: Array[Toy] = []
var ground: SiteGround
var blocks: SiteBlocks
var machine: SiteMachine
## SiteGame sets it.
var water: SiteWater
var _next := 0


func _init(ground_: SiteGround, blocks_: SiteBlocks, machine_: SiteMachine) -> void:
	ground = ground_
	blocks = blocks_
	machine = machine_
	machine.toys = self
	machine.burst.connect(func(at: Vector3) -> void: blow(at, 3.6))
	machine.smashed.connect(func(at: Vector3, how: float) -> void: touch(at, 1.4, how))
	machine.scooped.connect(func(at: Vector2, _much: float) -> void: touch(Vector3(at.x, ground.height(at) + 0.6, at.y), 1.2, 0.5))
	blocks.landed.connect(func(block: SiteBlocks.Block, how: float) -> void:
		if how > 4.5:
			touch(block.at, 0.9, 0.4))


static func model_of(kind: String) -> String:
	return KINDS[kind].get("decor", "f_" + kind)


static func is_decor(kind: String) -> bool:
	return KINDS[kind].has("decor")


# --- putting and taking ---

func add(kind: String, at: Vector2, yaw: float) -> Toy:
	var toy := Toy.new()
	toy.number = _next
	_next += 1
	toy.kind = kind
	toy.at = at
	toy.yaw = yaw
	toy.high = ground.height(at)
	if kind == "box":
		toy.stars = 9
	var same := all.filter(func(one: Toy) -> bool: return one.kind == kind)
	if same.size() >= int(KINDS[kind].most):
		remove(same[0])
	all.append(toy)
	added.emit(toy)
	return toy


func remove(toy: Toy) -> void:
	if toy in all:
		all.erase(toy)
		removed.emit(toy)


## A new house needs this place.
func clear_area(area: Rect2) -> void:
	for toy: Toy in all.duplicate():
		if area.grow(float(KINDS[toy.kind].far) * 0.6).has_point(toy.at):
			remove(toy)


## decor = only the things for the town / only the toys.
func clear(decor := false) -> void:
	for toy: Toy in all.duplicate():
		if is_decor(toy.kind) == decor:
			remove(toy)


## May this thing stand here?
func fits(kind: String, at: Vector2) -> bool:
	var far := float(KINDS[kind].far)
	if absf(at.x) > SiteGround.HALF.x - far * 0.7 - 0.4 or absf(at.y) > SiteGround.HALF.y - far * 0.7 - 0.4:
		return false
	for wall in machine.walls:
		if wall.grow(far * 0.8).has_point(at):
			return false
	for toy in all:
		var room := (far + float(KINDS[toy.kind].far)) * 0.8
		if kind == toy.kind and kind in ["domino", "fence"]:  # they stand in rows
			room = float(KINDS[kind].gap) * 0.75
		if toy.at.distance_to(at) < room:
			return false
	for block in blocks.all:
		if block.state == SiteBlocks.STAND and block.at.y < 3.0 and Vector2(block.at.x, block.at.z).distance_squared_to(at) < (far * 0.85 + 0.7) * (far * 0.85 + 0.7):
			return false
	return true


func nearest(at: Vector2, within := 4.0) -> Toy:
	var best: Toy = null
	for toy in all:
		var far := maxf(0.0, toy.at.distance_to(at) - float(KINDS[toy.kind].far) * 0.6)
		if far < within:
			within = far
			best = toy
	return best


func explosives() -> int:
	var out := 0
	for toy in all:
		out += int(toy.kind in FIRE)
	return out


# --- what one can drive on ---

## The place seen from the thing: x to its left, y ahead of it.
static func inside(toy: Toy, at: Vector2) -> Vector2:
	var ahead := SiteMachine.way(toy.yaw)
	var off := at - toy.at
	return Vector2(off.dot(Vector2(ahead.y, -ahead.x)), off.dot(ahead))


## The ramp a point is on, or null.
func ramp_at(at: Vector2, more := 0.0) -> Toy:
	for toy in all:
		var kind: Dictionary = KINDS[toy.kind]
		if kind.has("long"):
			var off := inside(toy, at)
			if absf(off.x) < float(kind.wide) * 0.5 + more and absf(off.y) < float(kind.long) * 0.5 + more:
				return toy
	return null


## How high the board of a ramp is so far ahead of its middle (the same curve as in tools/blender/site_fun.py).
static func slope(toy: Toy, ahead: float) -> float:
	var kind: Dictionary = KINDS[toy.kind]
	return float(kind.high) * pow(clampf(0.5 + ahead / float(kind.long), 0.0, 1.0), 1.6)


## The ground with what lies on it.
func top(at: Vector2) -> float:
	var out := ground.height(at)
	for toy in all:
		var off := inside(toy, at)
		match toy.kind:
			"ramp", "jump":
				if absf(off.x) < float(KINDS[toy.kind].wide) * 0.5 and absf(off.y) < float(KINDS[toy.kind].long) * 0.5:
					out = maxf(out, toy.high + slope(toy, off.y))
			"trampoline":
				out = maxf(out, toy.high + 0.5 * clampf((2.6 - off.length()) * 2.0, 0.0, 1.0))
			"cushion":
				out = maxf(out, toy.high + 0.65 * clampf((3.2 - maxf(absf(off.x), absf(off.y))) * 1.6, 0.0, 1.0))
			"button":
				out = maxf(out, toy.high + 0.4 * clampf((1.6 - maxf(absf(off.x), absf(off.y))) * 2.5, 0.0, 1.0))
	return out


func trampoline_at(at: Vector2) -> Toy:
	for toy in all:
		if toy.kind == "trampoline" and toy.at.distance_to(at) < 1.7:
			return toy
	return null


## Something has come down on a cushion.
func press_cushion(at: Vector2) -> void:
	for toy in all:
		if toy.kind == "cushion" and toy.at.distance_to(at) < 4.5:
			toy.down = 1.0


## 0 = no cushion here, 1 = anywhere on one, 2 = right in the middle.
func cushion_at(at: Vector2) -> int:
	for toy in all:
		if toy.kind == "cushion":
			var off := inside(toy, at)
			if maxf(absf(off.x), absf(off.y)) < 3.1:
				return 2 if off.length() < 1.5 else 1
	return 0


# --- water ---

func liftable(toy: Toy) -> bool:
	return not toy.kind in HEAVY and not toy.loose and not toy.flies and not toy.held


func lift(toy: Toy) -> void:
	toy.held = true
	toy.air = toy.place()
	toy.move = Vector2.ZERO
	toy.lean = 0.0
	toy.fall = 0.0
	toy.spin = Basis.IDENTITY
	if toy.kind == "duck":
		squeaked.emit(toy)


static func tall(kind: String) -> float:
	return RADIUS * 2.0 if kind == "ball" else float(TALLS.get(kind, 2.0))


## The nearest fire (or burning fuse) in front of somebody.
func burning(from: Vector2, face: float, far: float) -> Toy:
	var best: Toy = null
	var least := far
	for toy in all:
		if (toy.kind == "fire" and toy.down <= 0.0 or toy.fuse < INF) and not toy.flies:
			var off := toy.at - from
			if off.length() < least and absf(angle_difference(face, atan2(off.x, off.y))) < 1.1:
				least = off.length()
				best = toy
	return best


## A jet of water comes down here (ten times a second).
func soak(at: Vector3, push: Vector2) -> void:
	for toy: Toy in all.duplicate():
		var off: Vector2 = toy.at - Vector2(at.x, at.z)
		if toy.held or toy.loose or toy.flies or off.length() > 1.3 + float(KINDS[toy.kind].far) or at.y > toy.high + 3.6:
			continue
		if toy.fuse < INF:
			toy.fuse = INF
			if toy.kind == "box":
				toy.stars = 9
			doused.emit(toy)
		if toy.kind == "fire":
			if toy.down <= 0.0:
				doused.emit(toy)
			toy.down = 1.0
		elif toy.kind in GROWS:
			if toy.grown < 1.0:
				var before := toy.grown
				toy.grown = minf(1.0, toy.grown + 0.05)
				if int(before * 4.0) != int(toy.grown * 4.0):
					grew.emit(toy)
			toy.wet = true
		elif toy.kind in PUSH:
			toy.move = (toy.move + push * (1.1 if toy.kind == "ball" else 0.9)).limit_length(8.0)
			if toy.kind == "duck" and toy.calm <= 0.0:
				toy.calm = 0.9
				squeaked.emit(toy)
		elif toy.kind == "domino":
			topple(toy, push)


## A pump looks for a hole near it, turns to it and fills it to the brim.
func _pump(toy: Toy, delta: float) -> void:
	toy.calm -= delta
	if toy.calm > 0.0 or water == null:
		return
	toy.calm = 0.1
	toy.fall += 0.1
	if toy.fall > 0.7 or toy.goal != Vector2.INF and ground.height(toy.goal) > SiteWater.LEAST:
		toy.fall = 0.0
		toy.goal = Vector2.INF
		for far: float in [2.6, 3.4, 4.2, 5.1, HOSE]:
			var low := SiteWater.LEAST
			for k in 16:
				var spot := toy.at + way_of(toy.yaw + k * TAU / 16.0) * far
				if ground.height(spot) < low and water.thirsty(spot):
					low = ground.height(spot)
					toy.goal = spot
			if toy.goal != Vector2.INF:
				break
	toy.flows = false
	if toy.goal == Vector2.INF:
		return
	var off := toy.goal - toy.at
	toy.yaw = rotate_toward(toy.yaw, atan2(off.x, off.y), 0.3)
	if absf(angle_difference(toy.yaw, atan2(off.x, off.y))) < 0.1:
		toy.flows = water.pour(toy.goal, PUMPS * 0.1) > 0.0


static func way_of(angle: float) -> Vector2:
	return SiteMachine.way(angle)


## A camp fire: it burns again after a while, and lights what is pushed into it.
func _camp(toy: Toy, delta: float) -> void:
	toy.down = maxf(0.0, toy.down - delta / COLD)
	if water and water.depth(toy.at) > 0.2:
		if toy.down <= 0.0:
			doused.emit(toy)
		toy.down = 1.0
	if toy.down > 0.0:
		return
	for other in all:
		if other.kind in FIRE and other.fuse == INF and not other.held and other.age > 1.0 and other.at.distance_to(toy.at) < 1.1 + float(KINDS[other.kind].far):
			light(other, 0.8)


# --- fire ---

func light(toy: Toy, wait: float) -> void:
	if not toy.kind in FIRE or toy.flies or toy.fuse <= wait:
		return
	var fresh := toy.fuse == INF
	toy.fuse = wait
	if fresh:
		lit.emit(toy)


## Everything goes off, one after the other, the nearest first.
func light_all(from: Vector2) -> int:
	var some := all.filter(func(one: Toy) -> bool: return one.kind in FIRE and one.fuse == INF)
	some.sort_custom(func(a: Toy, b: Toy) -> bool: return a.at.distance_squared_to(from) < b.at.distance_squared_to(from))
	for i in some.size():
		light(some[i], 0.45 + i * 0.16)
	return some.size()


func press(toy: Toy) -> void:
	if toy.down <= 0.0:
		toy.down = 1.0
		pushed.emit(toy)
		light_all(toy.at)


## A thing feels a tool or a block.
func touch(at: Vector3, radius: float, how: float) -> void:
	for toy: Toy in all.duplicate():
		var off: Vector2 = toy.at - Vector2(at.x, at.z)
		var far := float(KINDS[toy.kind].far)
		if off.length() > radius + far or at.y > toy.high + 3.4 or toy.held:
			continue
		var away := off.normalized() if off.length() > 0.1 else Vector2(0, -1)
		if is_decor(toy.kind):
			toss(toy, away * (4.0 + 8.0 * how))
			continue
		match toy.kind:
			"barrel", "box", "rocket":
				light(toy, 0.3)
			"button":
				press(toy)
			"ball":
				toy.move += away * (4.0 + 9.0 * how)
				knocked.emit(toy, how)
			"duck":
				toy.move += away * (3.0 + 6.0 * how)
				squeaked.emit(toy)
			"domino":
				topple(toy, away)


## A blow with a direction: the robot's fist, a snowball. Returns how many things it has met. fire = it lights barrels, too.
func struck(at: Vector3, radius: float, push: Vector2, fire := true) -> int:
	var out := 0
	for toy: Toy in all.duplicate():
		var off: Vector2 = toy.at - Vector2(at.x, at.z)
		if toy.held or toy.loose or toy.flies or off.length() > radius + float(KINDS[toy.kind].far) or at.y - radius > toy.high + minf(tall(toy.kind), 3.0):
			continue
		if is_decor(toy.kind):
			toss(toy, push)
		elif toy.kind == "domino":
			if toy.lean != 0.0:
				continue
			topple(toy, push)
		elif toy.kind in PUSH:
			if toy.move.length() > push.length() * 0.7:
				continue
			toy.move = push * (1.25 if toy.kind == "ball" else 0.8)
			if toy.kind == "ball":
				knocked.emit(toy, 0.8)
			elif toy.kind == "duck":
				squeaked.emit(toy)
			elif fire:
				light(toy, 0.5)
		elif toy.kind == "rocket" and fire:
			light(toy, 0.3)
		elif toy.kind == "button":
			press(toy)
		else:
			continue
		out += 1
	return out


## Off it goes: a thing for the town that something has run into.
func toss(toy: Toy, push: Vector2) -> void:
	if toy.loose or toy.held:
		return
	toy.loose = true
	toy.age = 0.0
	toy.air = toy.place()
	push = push.limit_length(13.0)
	toy.throw = Vector3(push.x, 5.0 + push.length() * 0.35, push.y)
	toy.tumble = Vector3(push.y, randf_range(-3.0, 3.0), -push.x) * 0.55
	tossed.emit(toy)


func _toss(toy: Toy, delta: float) -> void:
	toy.throw.y -= 15.0 * delta
	toy.air += toy.throw * delta
	var turn := toy.tumble * delta
	if turn.length() > 0.0001:
		toy.spin = (Basis(turn.normalized(), turn.length()) * toy.spin).orthonormalized()
	var under := ground.height(Vector2(toy.air.x, toy.air.z)) + 0.3
	if toy.air.y < under and toy.throw.y < 0.0:
		if toy.throw.y > -4.0 or toy.age > 2.5:
			remove(toy)
			return
		toy.air.y = under
		toy.throw *= Vector3(0.6, -0.45, 0.6)
		knocked.emit(toy, 0.4)
	for block in blocks.inside(toy.air + Vector3(0, 0.6, 0), 0.5, true, false):  # it breaks a window, too
		blocks.hit(block, 1, toy.throw)
		toy.throw *= Vector3(-0.3, 0.6, -0.3)
		return


## An explosion reaches everything round it: this is how a chain runs.
func blow(at: Vector3, radius: float) -> void:
	for toy: Toy in all.duplicate():
		var off: Vector2 = toy.at - Vector2(at.x, at.z)
		var far := maxf(0.0, off.length() - float(KINDS[toy.kind].far))
		if far > radius + 1.6 or at.y > toy.high + 5.0:
			continue
		var away := off.normalized() if off.length() > 0.1 else Vector2(0, -1)
		if is_decor(toy.kind):
			toss(toy, away * 11.0)
			continue
		match toy.kind:
			"barrel", "box", "rocket":
				light(toy, 0.10 + far * 0.05)
			"button":
				if far < 1.0:
					press(toy)
			"ball":
				toy.move += away * 13.0 * (1.0 - far / (radius + 2.0))
				knocked.emit(toy, 1.0)
			"duck":
				toy.move += away * 8.0
				squeaked.emit(toy)
			"domino":
				topple(toy, away)


func _boom(toy: Toy) -> void:
	var at := toy.air if toy.flies else toy.place() + Vector3(0, 0.8, 0)
	var flat := Vector2(at.x, at.z)
	remove(toy)
	boomed.emit(toy, at)
	blocks.blast(at + Vector3(0, 0.4, 0), 2.7, 4, 11.0)
	if at.y < ground.height(flat) + 2.0:
		ground.dig(flat, 2.1, 0.55)
		blocks.wake_near(at, 4.5)
	blow(at, 3.6)
	machine.tossed(at)


# --- dominoes ---

func topple(toy: Toy, away: Vector2) -> void:
	if toy.kind != "domino" or toy.held or toy.lean != 0.0 or toy.fall != 0.0:
		return
	toy.fall = (1.0 if away.dot(SiteMachine.way(toy.yaw)) >= 0.0 else -1.0) * 1.1
	toy.hit = false
	toy.calm = 0.0


func _domino(toy: Toy, delta: float) -> void:
	if toy.fall == 0.0:
		if toy.lean != 0.0:  # it lies: after a while it gets up again
			toy.calm += delta
			var busy := all.any(func(one: Toy) -> bool: return one.kind == "domino" and one.fall != 0.0)
			if busy:
				toy.calm = minf(toy.calm, 1.0)
			if toy.calm > 5.0 and machine.at.distance_to(toy.at) > 4.5:
				toy.lean = move_toward(toy.lean, 0.0, delta * 3.2)
		return
	var way := signf(toy.fall)
	toy.fall += way * 7.5 * maxf(sin(absf(toy.lean)), 0.06) * delta
	toy.lean += toy.fall * delta
	var ahead := SiteMachine.way(toy.yaw) * way
	var tip := sin(minf(absf(toy.lean), PI / 2)) * TALL
	var up := cos(minf(absf(toy.lean), PI / 2)) * TALL
	var stop := PI / 2.0 - 0.09
	for other in all:
		if other == toy:
			continue
		var off := other.at - toy.at
		var far := off.dot(ahead)
		if far < 0.2 or absf(off.cross(ahead)) > float(KINDS[other.kind].far) + 0.6:
			continue
		if is_decor(other.kind):
			if tip > far - float(KINDS[other.kind].far):
				toss(other, ahead * 5.0)
			continue
		var gap := far - 0.35 if other.kind == "domino" else far - float(KINDS[other.kind].far)
		if tip < gap or gap > TALL:
			continue
		match other.kind:
			"domino":
				if other.lean == 0.0 and other.fall == 0.0:
					topple(other, ahead)
					other.fall *= 1.0 + minf(absf(toy.fall) * 0.25, 1.0)
					knocked.emit(other, 0.5)
				if absf(other.lean) < 1.2:  # it leans on the next one
					stop = minf(stop, maxf(asin(clampf(gap / TALL, 0.0, 1.0)) + absf(other.lean) * 0.5, 0.2))
			"barrel", "box", "rocket":
				light(other, 0.25)
			"button":
				if up < 1.2:
					press(other)
			"ball":
				if not toy.hit:
					other.move += ahead * 6.0
					knocked.emit(other, 0.4)
					toy.hit = true
	if absf(toy.lean) > 0.5 and not toy.hit:
		var head := toy.at + ahead * tip
		var met := blocks.inside(Vector3(head.x, toy.high + up, head.y), 0.5, true, false)
		if not met.is_empty():
			toy.hit = true
			for block in met:
				blocks.hit(block, 2, Vector3(ahead.x, 0.3, ahead.y) * 5.0)
			stop = absf(toy.lean)
	if absf(toy.lean) >= stop:
		toy.lean = way * stop
		if stop > 1.4:
			toy.fall = 0.0
			toy.calm = 0.0
			knocked.emit(toy, 0.9)
		else:
			toy.fall = way * 0.02
			toy.calm += delta
			if toy.calm > 1.2:
				toy.fall = 0.0
				toy.calm = 0.0


# --- one step ---

func step(delta: float) -> void:
	_machine_meets(delta)
	for toy: Toy in all.duplicate():
		if not toy in all:
			continue
		toy.age += delta
		if toy.loose:
			_toss(toy, delta)
			continue
		if toy.held:
			if toy.fuse < INF:
				toy.fuse -= delta
				if toy.fuse <= 0.0:
					_go_off(toy)
			continue
		if not toy.flies:
			var under := ground.height(toy.at) if not toy.kind in ["ramp", "jump"] else maxf(ground.height(toy.at), 0.0)
			if SWIMS.has(toy.kind) and water:
				var pool := water.pool_at(toy.at)
				if pool:
					under = maxf(under, pool.level - SWIMS[toy.kind])
			toy.high = lerpf(toy.high, under, 1.0 - exp(-10.0 * delta))
		match toy.kind:
			"barrel", "box":
				_roll(toy, delta, 3.0)
			"duck":
				toy.calm -= delta
				var swims := water != null and water.depth(toy.at) > SWIMS.duck
				if swims and toy.move.length() < 0.6:  # it paddles about
					toy.yaw += sin(toy.age * 0.5 + toy.number) * 0.6 * delta
					toy.move = toy.move.lerp(SiteMachine.way(toy.yaw) * 0.55, 1.0 - exp(-2.0 * delta))
					if water.depth(toy.at + SiteMachine.way(toy.yaw) * 1.6) < 0.4:
						toy.yaw += 1.6 * delta
						toy.move *= exp(-6.0 * delta)
				_roll(toy, delta, 3.0 if not swims else 0.9)
			"pump":
				_pump(toy, delta)
			"fire":
				_camp(toy, delta)
			"ball":
				_ball(toy, delta)
			"domino":
				_domino(toy, delta)
			"button":
				toy.down = maxf(0.0, toy.down - delta * 0.7) if machine.at.distance_to(toy.at) > 1.9 or machine.air else toy.down
			"trampoline":
				toy.down = maxf(0.0, toy.down - delta * 2.0)
				for block in blocks.all:
					if block.state == SiteBlocks.FALL and block.move.y < -2.0 and block.at.y < toy.high + 1.5 and Vector2(block.at.x, block.at.z).distance_to(toy.at) < 2.2:
						block.move.y = maxf(5.0, -block.move.y * 0.9)
						toy.down = 1.0
						knocked.emit(toy, 0.4)
			"cushion":
				toy.down = maxf(0.0, toy.down - delta * 1.2)
		if toy.flies:
			_rocket(toy, delta)
		elif toy.fuse < INF:
			toy.fuse -= delta
			if toy.fuse <= 0.0:
				_go_off(toy)


func _go_off(toy: Toy) -> void:
	match toy.kind:
		"barrel":
			_boom(toy)
		"rocket":
			toy.flies = true
			toy.air = toy.place() + Vector3(0, 1.62, 0)
			toy.age = 0.0
			pushed.emit(toy)
		"box":
			toy.stars -= 1
			toy.fuse = 0.24
			starred.emit(toy.place() + Vector3(0, 1.0, 0))
			if toy.stars <= 0:
				remove(toy)


## It climbs a little, then flies level until it meets a house.
func _rocket(toy: Toy, delta: float) -> void:
	var ahead := SiteMachine.way(toy.yaw)
	var speed := minf(6.0 + toy.age * 30.0, 24.0)
	var climb := maxf(0.0, 0.55 - toy.age * 0.9)
	toy.air += Vector3(ahead.x, climb, ahead.y) * speed * delta
	var flat := Vector2(toy.air.x, toy.air.z)
	var met := not blocks.inside(toy.air, 0.6, true, false).is_empty()
	if met or absf(flat.x) > SiteGround.HALF.x - 1.0 or absf(flat.y) > SiteGround.HALF.y - 1.0 or toy.age > 2.5 or toy.air.y < ground.height(flat):
		_boom(toy)


## The machine pushes what is in its way, knocks dominoes over, drives onto the button.
func _machine_meets(_delta: float) -> void:
	var m := machine
	var ahead := SiteMachine.way(m.yaw)
	var fast := ahead * m.speed
	for toy: Toy in all.duplicate():
		if m.at.distance_to(toy.at) > 7.5:
			continue
		var far := float(KINDS[toy.kind].far)
		if toy.kind == "button":
			if not m.air and m.at.distance_to(toy.at) < 1.9:
				press(toy)
			continue
		var decor := is_decor(toy.kind)
		if toy.loose or toy.held:
			continue
		if not decor and not toy.kind in PUSH and toy.kind != "domino" and toy.kind != "rocket" or m.high > toy.high + 1.6:
			continue
		if toy.kind == "domino" and toy.lean != 0.0:
			continue
		var spots: Array[Vector2] = [m.front(1.5), m.at, m.front(-1.5)]
		if m.kind == "dozer":
			spots.append_array([m.front(3.2) + ahead.orthogonal() * 1.1, m.front(3.2) - ahead.orthogonal() * 1.1])
		for spot in spots:
			var off := toy.at - spot
			var deep := 1.3 + minf(far, 1.3) - off.length()
			if deep <= 0.0:
				continue
			var away := off.normalized() if off.length() > 0.05 else ahead
			if decor:
				if absf(m.speed) > 0.6:
					toss(toy, away * 3.0 + fast * 1.1)
				break
			if toy.kind == "domino":
				topple(toy, away)
				break
			toy.at += away * minf(deep, 0.35)
			if toy.kind == "rocket":
				continue
			var want := maxf(0.0, fast.dot(away)) * (1.5 if toy.kind == "ball" else 1.05)
			var have := toy.move.dot(away)
			if have < want:
				if toy.kind == "ball" and want - have > 3.0:
					knocked.emit(toy, clampf(want / 12.0, 0.2, 1.0))
				elif toy.kind == "duck" and want - have > 1.0 and toy.calm <= 0.0:
					toy.calm = 0.7
					squeaked.emit(toy)
				toy.move += away * (want - have)
	if m.kind == "crane" and m.ball_move.length() > 2.5:
		var way := Vector2(m.ball_move.x, m.ball_move.z)
		for toy: Toy in all.duplicate():
			if m.ball.y < toy.high + 3.4 and toy.at.distance_to(Vector2(m.ball.x, m.ball.z)) < SiteMachine.BALL + float(KINDS[toy.kind].far):
				if toy.kind == "ball":
					if toy.move.length() < way.length():
						toy.move = way * 1.2
						knocked.emit(toy, 0.8)
				elif toy.kind == "domino":
					topple(toy, way)
				elif is_decor(toy.kind):
					toss(toy, way * 1.2)
				elif toy.kind in FIRE:
					light(toy, 0.15)


func _roll(toy: Toy, delta: float, rub: float) -> void:
	if toy.move.length() < 0.03:
		toy.move = Vector2.ZERO
		return
	toy.at += toy.move * delta
	toy.move *= exp(-rub * delta)
	_fence(toy)
	if toy.kind != "ball":
		for other in all:
			if other != toy and other.kind in PUSH and other.kind != "ball":
				var off := toy.at - other.at
				var deep := float(KINDS[toy.kind].far) + float(KINDS[other.kind].far) - off.length()
				if deep > 0.0 and off.length() > 0.05:
					other.at -= off.normalized() * deep
					other.move += toy.move * 0.4
		for block in blocks.inside(toy.place() + Vector3(0, 0.6, 0), 0.4, true, false):
			var off := toy.at - Vector2(block.at.x, block.at.z)
			toy.at += off.normalized() * maxf(0.0, 1.4 - off.length())
			toy.move = Vector2.ZERO


func _fence(toy: Toy) -> void:
	var far := float(KINDS[toy.kind].far) + 0.3
	for k in 2:
		var most := SiteGround.HALF[k] - far
		if absf(toy.at[k]) > most:
			toy.at[k] = clampf(toy.at[k], -most, most)
			toy.move[k] *= -0.7
	for wall in machine.walls:
		var big := wall.grow(far - 0.2)
		if big.has_point(toy.at):
			var off := toy.at - wall.get_center()
			var k := 0 if absf(off.x) / big.size.x > absf(off.y) / big.size.y else 1
			toy.at[k] = wall.get_center()[k] + signf(off[k]) * big.size[k] * 0.5
			toy.move[k] = absf(toy.move[k]) * signf(off[k]) * 0.7


## Heavy, it goes on for a long time, and nothing stands in its way.
func _ball(toy: Toy, delta: float) -> void:
	var here := toy.at
	var down := Vector2(ground.height(here - Vector2(0.8, 0)) - ground.height(here + Vector2(0.8, 0)), ground.height(here - Vector2(0, 0.8)) - ground.height(here + Vector2(0, 0.8)))
	if down.length() > 0.12:
		toy.move += down * 7.0 * delta
	var board := ramp_at(here)
	if board:  # ramps throw it, too: it simply rolls over them
		toy.high = maxf(toy.high, board.high + slope(board, inside(board, here).y))
	if toy.move.length() < 0.05:
		toy.move = Vector2.ZERO
		return
	toy.move = toy.move.limit_length(19.0)
	var by := toy.move * delta
	toy.at += by
	toy.move *= exp(-0.42 * delta)
	_fence(toy)
	toy.spin = (Basis(Vector3(by.y, 0, -by.x).normalized(), by.length() / RADIUS) * toy.spin).orthonormalized()
	var speed := toy.move.length()
	var middle := toy.place() + Vector3(0, RADIUS, 0)
	var push := Vector3(toy.move.x, 1.5, toy.move.y)
	var met := false
	for block in blocks.inside(middle, RADIUS - 0.1):
		if block.state == SiteBlocks.STAND:
			met = true
			if speed > 2.0:
				blocks.hit(block, 3 if speed > 6.0 else 2, push * 0.9)
			toy.move *= 0.86 if block.state != SiteBlocks.STAND else -0.35
		elif block.move.dot(push) < push.length_squared() * 0.5:
			blocks.hit(block, 1, push * 0.7)
	if met and speed > 2.0:
		knocked.emit(toy, clampf(speed / 12.0, 0.3, 1.0))
	if speed > 1.2:
		for other: Toy in all.duplicate():
			if other == toy or other.at.distance_to(toy.at) > RADIUS + float(KINDS[other.kind].far):
				continue
			if is_decor(other.kind):
				toss(other, toy.move * 1.1)
				continue
			match other.kind:
				"domino":
					topple(other, toy.move)
				"barrel", "box", "rocket":
					light(other, 0.12)
				"button":
					press(other)
				"ball":
					var off: Vector2 = (other.at - toy.at).normalized()
					var hard := toy.move.dot(off)
					if hard > 0.0:
						other.move += off * hard
						toy.move -= off * hard * 0.9
						knocked.emit(other, clampf(hard / 10.0, 0.2, 1.0))


# --- the file ---

func to_save() -> Array:
	return all.filter(func(one: Toy) -> bool: return one.fuse == INF and not one.loose).map(func(one: Toy) -> Array: return [one.kind, one.at, one.yaw, one.grown])


func put_back(saved: Variant) -> void:
	if not saved is Array:
		return
	for one: Variant in saved:
		if one is Array and one.size() in [3, 4] and one[0] is String and KINDS.has(one[0]) and one[1] is Vector2 and one[2] is float and (one[1] as Vector2).abs().x < SiteGround.HALF.x and (one[1] as Vector2).abs().y < SiteGround.HALF.y:
			var toy := add(one[0], one[1], one[2])
			if one.size() == 4 and one[3] is float:
				toy.grown = clampf(one[3], 0.0, 1.0)
