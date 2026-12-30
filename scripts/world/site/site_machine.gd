class_name SiteMachine
extends RefCounted
## One machine of the building site: how it drives and what its button does to the ground and the blocks. No graphics here (site_machine_actor.gd moves the model
## by the numbers below).
##
## The button: pressed once = one go, held = again and again. The tool point (tip) is told as reach (metres in front of the middle of the cab), high (above the
## ground at z = 0) and cab (turn of the cab from straight ahead).

signal scooped(at: Vector2, much: float)
signal tipped(at: Vector3, much: float, what: SiteGround.Look)
signal smashed(at: Vector3, how: float)
signal bitten(block: SiteBlocks.Block)
signal shot(from: Vector3, to: Vector3)
signal burst(at: Vector3)
signal squashed(block: SiteBlocks.Block)
signal bumped(how: float)
signal empty
## The magnet has caught so many things / lets them go; the water jet hits a place.
signal grabbed(at: Vector3, many: int)
signal dropped(at: Vector3, many: int)
signal sprayed(at: Vector3)
## The robot strikes (or something breaks loose without a bang) / both fists on the ground.
signal punched(at: Vector3, hit: bool)
signal pounded(at: Vector3)
## The vacuum cleaner has eaten something (so many are in) / shoots one out.
signal swallowed(at: Vector3, many: int)
signal spit(at: Vector3, way: Vector3)
## A snowball bursts / two become a snowman. The monster truck jumps / turns a somersault.
signal snowed(at: Vector3, big: float)
signal piled(at: Vector3)
signal jumped
signal flipped
## It has left a ramp (or a trampoline has thrown it up: over = false) / it is down again after so many metres; soft = 0 ground, 1 cushion, 2 the middle of the cushion.
signal took_off(over: bool)
signal touched_down(metres: float, how: float, soft: int)

## speed m/s, turn radians/s, long and wide (m), ram = power of a bump, reach = where the tool works.
const KINDS: Dictionary[String, Dictionary] = {
	"excavator": {"speed": 7.0, "turn": 2.6, "long": 4.6, "wide": 2.7, "ram": 0, "reach": 5.0, "rest": Vector2(4.4, 2.6)},
	"dozer": {"speed": 7.4, "turn": 2.6, "long": 6.6, "wide": 3.4, "ram": 2, "reach": 3.5, "rest": Vector2(3.0, 0.5)},
	"truck": {"speed": 10.0, "turn": 2.4, "long": 5.4, "wide": 2.7, "ram": 0, "reach": -3.4, "rest": Vector2.ZERO},
	"crane": {"speed": 6.5, "turn": 2.4, "long": 4.6, "wide": 2.7, "ram": 0, "reach": 5.6, "rest": Vector2(5.4, 2.0)},
	"roller": {"speed": 7.0, "turn": 2.2, "long": 5.4, "wide": 2.8, "ram": 1, "reach": 1.9, "rest": Vector2.ZERO},
	"jaws": {"speed": 7.0, "turn": 2.6, "long": 4.6, "wide": 2.7, "ram": 0, "reach": 5.2, "rest": Vector2(4.4, 3.0)},
	"mixer": {"speed": 9.4, "turn": 2.4, "long": 5.8, "wide": 2.7, "ram": 0, "reach": -3.8, "rest": Vector2.ZERO},
	"drill": {"speed": 7.0, "turn": 2.6, "long": 4.6, "wide": 2.7, "ram": 0, "reach": 4.6, "rest": Vector2(4.4, 2.8)},
	"tank": {"speed": 8.4, "turn": 2.6, "long": 4.8, "wide": 3.0, "ram": 1, "reach": 20.0, "rest": Vector2.ZERO},
	"magnet": {"speed": 8.6, "turn": 2.4, "long": 5.2, "wide": 2.75, "ram": 0, "reach": 6.3, "rest": Vector2(6.3, 4.2), "pivot": -1.06},
	"firetruck": {"speed": 10.0, "turn": 2.4, "long": 5.3, "wide": 2.75, "ram": 0, "reach": 18.0, "rest": Vector2.ZERO, "pivot": -0.8},
	"robot": {"speed": 8.4, "turn": 3.4, "long": 2.8, "wide": 3.0, "ram": 1, "reach": 2.6, "rest": Vector2.ZERO},
	"vacuum": {"speed": 9.0, "turn": 2.6, "long": 4.6, "wide": 2.7, "ram": 0, "reach": 4.0, "rest": Vector2.ZERO},
	"snowball": {"speed": 9.0, "turn": 2.7, "long": 3.8, "wide": 2.7, "ram": 1, "reach": 3.0, "rest": Vector2.ZERO},
	"monster": {"speed": 14.0, "turn": 2.9, "long": 5.4, "wide": 3.1, "ram": 2, "reach": 0.0, "rest": Vector2.ZERO},
}
## Machines whose upper half turns on its own.
const TURNS: Array[String] = ["excavator", "crane", "jaws", "drill", "tank", "magnet", "firetruck", "robot"]
## So long (s) after the last look round the upper half turns forwards again, once the machine drives.
const FORGET := 2.5
const BALL := 0.95
## Length of the crane's boom (SiteMachineActor makes the model as long).
const BOOM := 5.66
const SAND := 7.0
## The magnet: its boom, where the foot of it is (z from the pivot, y), how far it reaches, how many blocks, where they stick (seen from the top of the horseshoe).
const LONG := 9.2
const FOOT := Vector2(-0.24, 2.56)
const NEAREST := 3.7
const FARTHEST := 7.8
const SHOE := 1.5
const BUNCH: Array[Vector3] = [Vector3(0, -2.3, 0), Vector3(1.42, -1.9, 0.2), Vector3(-1.42, -1.9, -0.2), Vector3(0.1, -1.95, 1.45), Vector3(-0.1, -1.95, -1.45), Vector3(0, -3.75, 0)]
## The water cannon: how high and how far out its mouth is, how much water comes (m3/s).
const MOUTH := Vector2(1.87, 3.36)
const WATER := 1.5
## It falls so fast in the air (m/s2), and a ramp makes it so much faster.
const PULL := 13.0
const BOARD := 1.25

var kind := "excavator"
var spec: Dictionary = KINDS["excavator"]
var ground: SiteGround
var blocks: SiteBlocks
## Things nobody drives through: Rect2 on the ground (new houses, the silo's legs).
var walls: Array[Rect2] = []
## Ramps, barrels and so on (SiteToys sets it).
var toys: SiteToys
var water: SiteWater
## What hangs on the magnet.
var grip: Array[SiteBlocks.Block] = []
var grip_toy: SiteToys.Toy
var mark_toy: SiteToys.Toy
## The jet: how much of its way the water has gone (0 = off), where it comes down.
var jet := 0.0
var jet_at := Vector3.ZERO
var _soak := 0.0
var _wear := 0.0
var _pressed := false
## The crazy ones (site_crazy.gd). Robot: how many blows in a row; pause = until something may begin anew.
var blows := 0
var pause := 0.0
## What the vacuum cleaner has swallowed (blocks, or kinds of things for the town), and whether the button would shoot it out now.
var bag: Array = []
var spits := false
var spat := 0.0
## The snowball before the machine: radius, how it has turned; and those on their own way.
var snow := SiteCrazy.SMALL
var roll := Basis.IDENTITY
var balls: Array[SiteCrazy.Ball] = []
## Somersault, 0 = none, 1 = round.
var flip := 0.0
## In the air: how fast it goes up, and where it took off (INF = it was only thrown up).
var air := false
var up := 0.0
var leapt := Vector2.INF
## The board it is on, and how steep it is there.
var steep := 0.0
var _hops := 0
var at := Vector2(0, 8)
var yaw := PI
var speed := 0.0
var high := 0.0
## Way driven, for wheels and tracks (left, right).
var rolled := Vector2.ZERO
## Where the thumb points (screen: x right, y down = towards the camera), and the button.
var stick := Vector2.ZERO
var held := false
var cab := 0.0
## Where the upper half looks (an angle of the world), NAN = straight ahead. rise = how far or how high, 0..1.
var look := NAN
var rise := 0.35
## The place the button is going to work on, INF = none, and the block there (or null).
var mark := Vector3.INF
var mark_block: SiteBlocks.Block
## How fast the body turns (radians/s).
var veer := 0.0
var _swing := 0.0
var _shoot := false
var _since := 0.0
var reach := 4.0
var lift := 2.0
## 0 = open or down, 1 = closed or curled (bucket, jaws), blade: 1 = down, bed: 1 = tipped.
var curl := 0.5
var act := ""
var time := 0.0
## What it carries: earth (m3) in the bucket, before the blade or on the bed.
var load := 0.0
var load_look := SiteGround.Look.EARTH
var ball := Vector3.ZERO
var ball_move := Vector3.ZERO
var whirl := 0.0
## Something the player has tapped: used by the next go.
var wish := Vector3.INF
var working := false
var _once := false
var _done := false
var _target: SiteBlocks.Block
var _goal := Vector3.ZERO
var _calm := 0.0
var _ram_wait := 0.0
var _side := 1.0
var _shells: Array[Dictionary] = []


func _init(ground_: SiteGround, blocks_: SiteBlocks) -> void:
	ground = ground_
	blocks = blocks_


func change(to: String) -> void:
	let_go()
	SiteCrazy.empty(self)
	blows = 0
	pause = 0.0
	spits = false
	snow = SiteCrazy.SMALL
	flip = 0.0
	jet = 0.0
	mark_toy = null
	kind = to
	spec = KINDS[to]
	act = ""
	load = 0.0
	cab = 0.0
	look = NAN
	mark = Vector3.INF
	mark_block = null
	_swing = 0.0
	_shoot = false
	whirl = 0.0
	curl = 0.5 if to in ["excavator", "jaws", "drill"] else 0.0
	reach = (spec.rest as Vector2).x
	lift = (spec.rest as Vector2).y
	ball = hang() - Vector3(0, 3.0, 0)
	ball_move = Vector3.ZERO
	_target = null
	_once = false


static func way(angle: float) -> Vector2:
	return Vector2(sin(angle), cos(angle))


func turns() -> bool:
	return kind in TURNS


## The player has turned the upper half somewhere.
func looks() -> bool:
	return turns() and not is_nan(look)


func facing() -> float:
	return look if looks() else yaw


func front(far: float) -> Vector2:
	return at + way(yaw) * far


## The upper half turns round this place.
func pivot() -> Vector2:
	return front(float(spec.get("pivot", 0.0)))


## The tool in the world.
func tip() -> Vector3:
	var flat := at + way(yaw + cab) * reach
	return Vector3(flat.x, high + lift, flat.y)


## Where the chain of the crane hangs.
func hang() -> Vector3:
	var flat := pivot() + way(yaw + cab) * reach
	return Vector3(flat.x, high + boom_high(), flat.y)


## The crane's boom goes down when it reaches far.
func boom_high() -> float:
	if kind == "magnet":
		return FOOT.y + sqrt(maxf(1.0, LONG * LONG - (reach - FOOT.x) * (reach - FOOT.x)))
	return 1.74 + sqrt(maxf(1.0, BOOM * BOOM - (reach - 1.02) * (reach - 1.02)))


func press() -> void:
	_once = true


func shells() -> Array[Dictionary]:
	return _shells


func step(delta: float) -> void:
	_drive(delta)
	_since = _since + delta if stick.length() > 0.3 and not held and not _once else 0.0
	if _since > FORGET:
		look = NAN
	_aim()
	working = false
	if stick.length() > 0.12 and not held:
		_wait_go = false
	match kind:
		"robot":
			SiteCrazy.robot(self, delta)
		"vacuum":
			SiteCrazy.vacuum(self, delta)
		"snowball":
			SiteCrazy.snowball(self, delta)
		"monster":
			SiteCrazy.monster(self, delta)
		_:
			call("_" + kind, delta)
	SiteCrazy.roll_balls(self, delta)
	if act != "":
		_wait_go = false
	_once = false
	_fly(delta)


# --- driving ---

func _drive(delta: float) -> void:
	if air:
		_sail(delta)
		return
	var want := minf(stick.length(), 1.0)
	var busy := 0.45 if act != "" and kind in ["excavator", "jaws", "drill"] else 1.0
	if want > 0.12:
		var goal := atan2(stick.x, stick.y)
		var off := angle_difference(yaw, goal)
		# it has weight: gets going, and comes to rest softly
		veer = move_toward(veer, clampf(off * 8.0, -float(spec.turn), float(spec.turn)), delta * 16.0)
		var turn := veer * delta
		yaw = wrapf(yaw + turn, -PI, PI)
		rolled += Vector2(-1, 1) * turn * float(spec.wide) * 0.5 * -1.0
		want *= clampf(cos(off), 0.0, 1.0) if absf(off) < PI * 0.5 else 0.0
	else:
		want = 0.0
		veer = move_toward(veer, 0.0, delta * 20.0)
	var ahead := ground.height(front(1.6)) - ground.height(front(-1.6))
	var slow := clampf(1.0 - ahead * 0.35, 0.4, 1.15) if steep == 0.0 else BOARD
	if water and not water.pools.is_empty():
		slow *= 1.0 - 0.4 * clampf(water.depth(at), 0.0, 1.0)
	speed = move_toward(speed, want * float(spec.speed) * slow * busy, delta * (15.0 if want < 0.1 else 12.0))
	var from := at
	at += way(yaw) * speed * delta
	_bump(from)
	_board(from)
	var gone := (at - from).dot(way(yaw))
	rolled += Vector2(gone, gone)
	_rise(delta)
	_ram_wait -= delta
	_meet(delta)


func _under() -> float:
	var side := way(yaw).orthogonal() * float(spec.wide) * 0.4
	var out := 0.0
	for far: float in [1.5, -1.5]:
		if toys and not toys.all.is_empty():
			out += toys.top(front(far) + side) + toys.top(front(far) - side)
		else:
			out += ground.height(front(far) + side) + ground.height(front(far) - side)
	out *= 0.25
	var pool := water.pool_at(at) if water else null
	return maxf(out, pool.level - 1.15) if pool else out  # in deep water it swims


## On a ramp it stands on the board; whoever goes over its upper end flies.
func _rise(delta: float) -> void:
	var board := toys.ramp_at(at) if toys else null
	var before := steep
	steep = 0.0
	if board:
		var off := SiteToys.inside(board, at)
		var along := way(yaw).dot(way(board.yaw))
		var goal := board.high + SiteToys.slope(board, off.y)
		if goal < high + 0.9:
			high = lerpf(high, goal, 1.0 - exp(-25.0 * delta))
			steep = (SiteToys.slope(board, off.y + 0.3) - SiteToys.slope(board, off.y - 0.3)) / (0.6 if off.y < float(SiteToys.KINDS[board.kind].long) * 0.5 - 0.3 else 0.45) * along
			return
	if before > 0.12 and speed > 2.5:
		start_flight(speed * minf(before, 0.9) * 0.92, true)
		return
	var under := _under()
	if high - under > 1.1 and before != 0.0 or high - under > 2.0:  # nothing below it any more
		start_flight(0.0, false)
		return
	high = lerpf(high, under, 1.0 - exp(-12.0 * delta))
	var net := toys.trampoline_at(at) if toys else null
	if net:
		net.down = 1.0
		_hops += 1
		start_flight(7.5 + minf(_hops, 3) * 1.1, false)
	elif speed > 0.5:
		_hops = 0


func start_flight(fast: float, over: bool) -> void:
	air = true
	up = fast
	steep = 0.0
	leapt = at if over else Vector2.INF
	took_off.emit(over)


## An explosion right beside it makes it hop.
func tossed(from: Vector3) -> void:
	var far := Vector3(at.x, high, at.y).distance_to(from)
	if far < 5.0 and not air:
		start_flight(4.6 * (1.0 - far / 7.0), false)


## In the air: it keeps its speed, the thumb steers only a little.
func _sail(delta: float) -> void:
	if stick.length() > 0.3:
		yaw = rotate_toward(yaw, atan2(stick.x, stick.y), delta * 0.7)
	veer = 0.0
	var from := at
	at += way(yaw) * speed * delta
	_bump(from)
	up -= PULL * delta
	high += up * delta
	_ram_wait -= delta
	_meet(delta)
	var under := _under()
	if high > under or up > 0.0:
		return
	high = under
	air = false
	var how := clampf(-up / 11.0, 0.1, 1.0)
	var soft := toys.cushion_at(at) if toys else 0
	var metres := at.distance_to(leapt) if leapt != Vector2.INF else 0.0
	up = 0.0
	if soft > 0:
		toys.press_cushion(at)
		speed *= 0.35
	touched_down.emit(metres, how, soft)
	if kind == "monster" and soft == 0:
		SiteCrazy.stomp(self, how)
	if toys and toys.trampoline_at(at) == null and how > 0.45 and soft == 0:
		blocks.tremble(Vector3(at.x, high, at.y), 4.5)


## A ramp has only one way up: its back and its sides are walls.
func _board(from: Vector2) -> void:
	if toys == null or air:
		return
	var on := toys.ramp_at(at)
	for far: float in [2.0, -2.0, 0.0]:
		var spot := front(far)
		var board := toys.ramp_at(spot)
		if board == null or board == on and far != 0.0:
			continue
		if board.high + SiteToys.slope(board, SiteToys.inside(board, spot).y) > high + 0.95:
			at = from
			if absf(speed) > 4.0:
				bumped.emit(speed)
			speed = -1.5 if far > 0.0 else 1.0
			at -= way(yaw) * (0.12 if far >= 0.0 else -0.12)
			return


## Fence and houses: it slides along them.
func _bump(from: Vector2) -> void:
	var far := 2.2
	at.x = clampf(at.x, -SiteGround.HALF.x + far + 0.6, SiteGround.HALF.x - far - 0.6)
	at.y = clampf(at.y, -SiteGround.HALF.y + far + 0.6, SiteGround.HALF.y - far - 0.6)
	for wall in walls:
		var big := wall.grow(far - 0.35)
		if not big.has_point(at):
			continue
		var out := [at.x - big.position.x, big.end.x - at.x, at.y - big.position.y, big.end.y - at.y]
		var least := 0
		for k in 4:
			if out[k] < out[least]:
				least = k
		at += [Vector2(-out[0], 0), Vector2(out[1], 0), Vector2(0, -out[2]), Vector2(0, out[3])][least]
		if from.distance_to(at) > 1.5:
			at = at.lerp(from, 0.5)
		if speed > 4.0:
			bumped.emit(speed)
			speed *= 0.4


## Blocks in the way: loose ones are pushed, standing ones feel a bump.
func _meet(_delta: float) -> void:
	var fast := Vector3(way(yaw).x, 0, way(yaw).y) * speed
	for far: float in [1.5, 0.0, -1.5]:
		var spot := front(far * float(spec.long) / 5.0)
		if kind == "monster" and absf(speed) > 1.0 and not air:  # over everything
			for block in blocks.inside(Vector3(spot.x, high + 0.8, spot.y), 1.1, false):
				if not block.rolled:
					SiteCrazy.squash(self, block)
					high += 0.22
			continue
		blocks.shove(Vector3(spot.x, high + 0.8, spot.y), 1.35, fast)
	if kind == "dozer":
		for side: float in [-1.1, 1.1]:
			var spot := front(3.3) + way(yaw).orthogonal() * side
			blocks.shove(Vector3(spot.x, high + 0.7, spot.y), 1.0, fast * 1.1)
	var nose := front(float(spec.long) * 0.5 + 0.1 if kind != "snowball" or act == "kick" else 2.0 + snow * 1.8)
	var met := blocks.inside(Vector3(nose.x, high + 0.9, nose.y), float(spec.wide) * 0.36, true, false)
	if met.is_empty():
		return
	var hard := speed
	var power: int = spec.ram
	if air:  # it flies into a house!
		power = maxi(2, power)
		hard += 2.5
	if _ram_wait <= 0.0 and hard > (1.2 if power > 0 else 3.4):
		_ram_wait = 0.5 if power == 2 else 0.8
		var strong := 1
		for block in met:
			blocks.hit(block, strong + int(power == 2 and hard > 4.8) + 2 * int(kind == "monster" and hard > 7.0), fast * 0.75 + Vector3(0, 1.5, 0))
		smashed.emit(Vector3(nose.x, high + 1.0, nose.y), clampf(hard / 6.0, 0.3, 1.0))
		if power == 2:  # it costs a run-up every time
			speed *= 0.3
	if power == 0 and not met.is_empty():
		speed *= 0.5
	for block in met:
		if block.state == SiteBlocks.STAND:  # it holds: back a little
			at -= way(yaw) * minf(0.25, hard * 0.05 + 0.03)
			speed *= 0.35 if power < 2 else 0.5


# --- helpers of the arms ---

func _toward(to_reach: float, to_lift: float, to_cab: float, quick: float) -> void:
	reach = lerpf(reach, to_reach, quick)
	lift = lerpf(lift, to_lift, quick)
	cab = wrapf(lerp_angle(cab, to_cab, quick), -PI, PI)
	_swing = 0.0


func _rest(delta: float) -> void:
	var rest: Vector2 = spec.rest
	var quick := 1.0 - exp(-4.5 * delta)
	reach = lerpf(reach, rest.x + (rise - 0.35 if looks() else 0.0), quick)
	lift = lerpf(lift, rest.y + ((rise - 0.35) * 2.5 if looks() else 0.0), quick)
	_turn_cab(delta)


## The upper half turns where it looks: heavy, quick, and a tiny bit too far.
func _turn_cab(delta: float) -> void:
	_swing = clampf(_swing + (angle_difference(cab, angle_difference(yaw, facing())) * 80.0 - _swing * 13.0) * delta, -6.0, 6.0)
	cab = wrapf(cab + _swing * delta, -PI, PI)


## A stroke does not begin before the arm has come round.
func _late(to: float) -> void:
	if time < 0.3 and absf(angle_difference(cab, to)) > 0.7:
		time = 0.0


## How far away the bucket or the drill goes into the ground.
func _dig_far() -> float:
	return lerpf(4.6, 6.0, rise) if looks() else 5.4 if kind == "excavator" else 5.0


## What the button would do now (the mark on the screen shows it, and it is true).
func _aim() -> void:
	if kind in ["vacuum", "snowball"]:
		SiteCrazy.aim(self)
		return
	if not turns():
		mark = Vector3.INF
		mark_block = null
		return
	if act in ["dig", "smash", "tip", "bite", "snap", "drill", "grab", "drop", "punch", "slam"]:
		return
	mark_toy = null
	var spot := at + way(facing()) * 5.0
	mark_block = null
	match kind:
		"excavator":
			if load <= 0.0:
				mark_block = find(5.6, 0.9, 6.0, false)
				spot = at + way(facing()) * (_dig_far() - 0.6)
		"jaws":
			mark_block = find(6.2, 1.2, 7.6, false)
			if mark_block == null:
				mark_block = find(6.2, 1.2, 7.6)
		"drill":
			mark_block = find(5.4, 0.8, 6.0, false)
			spot = at + way(facing()) * _dig_far()
		"crane":
			mark_block = find(7.6, 1.1, 12.0, false, true)
		"robot":
			mark_block = find(SiteCrazy.ARM, 0.9, SiteCrazy.TOP)
			if mark_block == null:  # it would only punch the air
				mark = Vector3.INF
				return
		"magnet":
			_pick()
			return
		"firetruck":
			if looks():
				_gaze()
				return
			mark_toy = toys.burning(at, facing(), 17.0) if toys else null
			spot = at + way(facing()) * 10.0
			mark = mark_toy.place() + Vector3(0, 0.5, 0) if mark_toy else Vector3(spot.x, ground.height(spot), spot.y)
			return
		"tank":
			if looks():
				_gaze()
				return
			mark_block = find(21.0, 1.0, 9.0, false)
			spot = at + way(facing()) * 15.0
	mark = mark_block.at if mark_block else Vector3(spot.x, ground.height(spot), spot.y)
	if mark_block and kind == "tank":
		mark.y = minf(mark.y, high + 3.4)


## The gun: a look from behind and above the tank meets the ground or a house. Turning it up goes further away, and up the walls.
func _gaze() -> void:
	var ahead := way(look)
	var eye := Vector3(at.x, high + 9.0, at.y) - Vector3(ahead.x, 0, ahead.y) * 8.0
	var down := lerpf(0.60, 0.13, rise)
	var line := Vector3(ahead.x * cos(down), -sin(down), ahead.y * cos(down))
	var near: Array[SiteBlocks.Block] = []
	for block in blocks.all:
		if absf(block.at.x - at.x) > 27.0 or block.state != SiteBlocks.STAND:
			continue
		var off := Vector2(block.at.x, block.at.z) - at
		if off.dot(ahead) > 2.5 and absf(off.cross(ahead)) < 1.3:
			near.append(block)
	mark = Vector3.INF
	for i in range(26, 90):
		var spot := eye + line * (i * 0.45)
		var flat := Vector2(spot.x, spot.z)
		var far := flat.distance_to(at)
		if (flat - at).dot(ahead) < 4.0:
			continue
		for block in near:
			if absf(block.at.y - spot.y) < 1.0 and Vector2(block.at.x, block.at.z).distance_squared_to(flat) < 1.7:
				mark_block = block
				mark = block.at
				return
		if spot.y < ground.height(flat) or far > 25.0:
			mark = Vector3(flat.x, ground.height(flat), flat.y)
			break
	if mark == Vector3.INF:
		var spot := at + ahead * 5.0
		mark = Vector3(spot.x, ground.height(spot), spot.y)
	var edge := SiteGround.HALF - Vector2.ONE
	mark.x = clampf(mark.x, -edge.x, edge.x)
	mark.z = clampf(mark.z, -edge.y, edge.y)


func _start(what: String) -> void:
	act = what
	time = 0.0
	_done = false


## The turn of the cab towards a place, at most so far to the side.
func _cab_to(place: Vector2, most := PI) -> float:
	var off := place - at
	return clampf(angle_difference(yaw, atan2(off.x, off.y)), -most, most)


## The best standing (or lying) block to work on: near, in front, and not too high.
func find(far: float, wide: float, top: float, lying := true, prefer_high := false) -> SiteBlocks.Block:
	var best: SiteBlocks.Block = null
	var least := INF
	var face := facing()
	if looks() and act != "whirl":  # the player aims: only what is there, as high as wanted
		wide = minf(wide, 0.5)
	var wanted := lerpf(0.8, top, smoothstep(0.35, 1.0, rise))
	for block in blocks.all:
		if absf(block.at.x - at.x) > far + 0.8 or absf(block.at.z - at.y) > far + 0.8:
			continue
		if block.state in [SiteBlocks.GONE, SiteBlocks.HELD] or block.rolled or block.state != SiteBlocks.STAND and not lying:
			continue
		var off := Vector2(block.at.x, block.at.z) - at
		var away := off.length()
		if away > far + 0.8 or block.at.y - high > top:
			continue
		var side := absf(angle_difference(face, atan2(off.x, off.y)))
		if side > wide:
			continue
		var score := away + side * 2.5 + (0.0 if block.state == SiteBlocks.STAND else 3.0) + (-block.at.y * 0.8 if prefer_high else absf(block.at.y - high - 1.0) * 0.3)
		if looks():
			score = away * 0.6 + side * 5.0 + (0.0 if block.state == SiteBlocks.STAND else 3.0) + absf(block.at.y - high - wanted) * 0.7
		if wish != Vector3.INF:
			score = block.at.distance_to(wish)
		if score < least:
			least = score
			best = block
	return best


## A house just out of reach: the machine rolls up to it by itself.
func _closer(far: float, wide: float, top: float) -> bool:
	if stick.length() > 0.12 or wish != Vector3.INF or find(far + 1.6, wide, top, false) == null:
		return false
	var some := find(far + 1.6, wide, top, false)
	var off := Vector2(some.at.x, some.at.z) - at
	yaw = rotate_toward(yaw, atan2(off.x, off.y), 0.05)
	speed = 2.4
	_wait_go = true
	return true


var _wait_go := false


func _goes() -> bool:
	return held or _once or _wait_go


# --- the excavator ---

func _excavator(delta: float) -> void:
	time += delta
	working = act != ""
	match act:
		"":
			_rest(delta)
			curl = lerpf(curl, 1.0 if load > 0.0 else 0.6, 1.0 - exp(-6.0 * delta))
			if not _goes():
				return
			if load > 0.0:
				_goal.x = _cab_to(Vector2(wish.x, wish.z)) if wish != Vector3.INF else angle_difference(yaw, facing())
				wish = Vector3.INF
				_start("tip")
				return
			_target = find(5.6, 0.9, 6.0, false)
			if _target and (wish == Vector3.INF or wish.distance_to(_target.at) < 2.0):
				_goal = Vector3(_cab_to(Vector2(_target.at.x, _target.at.z)), clampf(_target.at.y - high, 0.6, 6.0), clampf(at.distance_to(Vector2(_target.at.x, _target.at.z)), 3.4, 6.2))
				_side = -1.0 if randf() < 0.5 else 1.0
				_start("smash")
			elif not _closer(5.6, 0.9, 6.0):
				_goal = Vector3(angle_difference(yaw, facing()), 0, _dig_far())
				if wish != Vector3.INF:
					_goal = Vector3(_cab_to(Vector2(wish.x, wish.z)), 0, clampf(at.distance_to(Vector2(wish.x, wish.z)), 3.6, 5.6))
				_start("dig")
			wish = Vector3.INF
		"dig":
			_late(_goal.x)
			var spot := at + way(yaw + _goal.x) * (_goal.z - 0.6)
			var low := ground.height(spot) - high
			if time < 0.32:
				_toward(_goal.z + 0.4, low + 0.5, _goal.x, 1.0 - exp(-13.0 * delta))
				curl = lerpf(curl, 0.1, 0.25)
			elif time < 0.68:
				_toward(_goal.z - 1.3, low - 0.55, _goal.x, 1.0 - exp(-10.0 * delta))
				curl = lerpf(curl, 0.8, 0.12)
				if time > 0.46 and not _done:
					_done = true
					for block in blocks.inside(Vector3(spot.x, ground.height(spot), spot.y), 1.2, false):
						blocks.hit(block, 1, Vector3(-way(yaw + cab).x, 1.2, -way(yaw + cab).y) * 2.5)
					load = ground.dig(spot, 1.55, 0.62)
					load_look = SiteGround.Look.EARTH
					blocks.wake_near(Vector3(spot.x, 0, spot.y), 3.2)
					scooped.emit(spot, load)
					if load < 0.12:
						load = 0.0
			else:
				_toward(4.4, 2.8, _goal.x, 1.0 - exp(-9.0 * delta))
				curl = lerpf(curl, 1.0, 0.2)
				if time > 1.0:
					if load > 0.0 and held:  # goes on digging: throws it to the side by itself
						_side = 1.0
						_goal.y = _goal.x
						_goal.x = _goal.x + 1.75
						_start("tip")
					else:
						_start("")
		"tip":
			_late(_goal.x)
			_toward(5.2, maxf(2.2, ground.height(at + way(yaw + _goal.x) * 5.0) - high + 1.6), _goal.x, 1.0 - exp(-10.0 * delta))
			if time > 0.36:
				curl = lerpf(curl, 0.0, 0.3)
			if time > 0.48 and not _done:
				_done = true
				var there := at + way(yaw + cab) * 5.0
				ground.heap(there, load, load_look, 1.5)
				tipped.emit(Vector3(there.x, high + lift - 0.4, there.y), load, load_look)
				load = 0.0
			if time > 0.8:
				_start("")
		"smash":
			var wide := 0.75
			_late(_goal.x - wide * _side)
			if time < 0.3:
				_toward(_goal.z, _goal.y, _goal.x - wide * _side, 1.0 - exp(-13.0 * delta))
			else:
				var t := clampf((time - 0.3) / 0.26, 0.0, 1.0)
				cab = wrapf(_goal.x + wide * _side * (2.0 * t - 1.0), -PI, PI)
				if t > 0.4 and not _done:
					_done = true
					var sweep := Vector3(cos(yaw + cab), 0.35, -sin(yaw + cab)) * _side * 5.0
					var met := blocks.inside(tip(), 0.75)
					if _target and _target.state == SiteBlocks.STAND and not _target in met:
						met.append(_target)
					for block in met:
						blocks.hit(block, 2, sweep)
					smashed.emit(tip(), 0.7)
				if time > 0.75:
					_start("")


# --- the bulldozer ---

func _dozer(delta: float) -> void:
	curl = move_toward(curl, 1.0 if held or _once else 0.0, delta * 4.0)
	if curl > 0.6 and speed > 0.3:
		working = true
		var before := load
		load = ground.push(front(3.5), way(yaw), 3.5, load)
		if load > 9.0:  # spills over
			ground.heap(front(5.3), load - 9.0, SiteGround.Look.EARTH, 1.9)
			load = 9.0
		if absf(load - before) > 0.02:
			blocks.wake_near(Vector3(front(3.5).x, 0, front(3.5).y), 2.6)
	elif curl < 0.4 and load > 0.0:
		ground.heap(front(4.3), load, SiteGround.Look.EARTH, 1.9)
		var there := front(4.3)
		tipped.emit(Vector3(there.x, high + 0.6, there.y), load, SiteGround.Look.EARTH)
		load = 0.0
	lift = 0.9 - 0.9 * curl


# --- the trucks ---

func _truck(delta: float) -> void:
	time += delta
	if act == "":
		curl = move_toward(curl, 0.0, delta * 1.8)
		if _once:
			if load > 0.0:
				_start("tip")
			else:
				empty.emit()
	elif act == "tip":
		working = true
		curl = move_toward(curl, 1.0, delta * 1.3)
		if curl > 0.45 and load > 0.0:
			var much := minf(load, delta * 8.0)
			load -= much
			var there := front(-4.3)
			ground.heap(there, much, SiteGround.Look.SAND, 1.9)
			if not _done:
				_done = true
				tipped.emit(Vector3(there.x, high + 1.2, there.y), SAND, SiteGround.Look.SAND)
		if load <= 0.0 and time > 1.6:
			_start("")


## Sand from the silo.
func fill(much: float) -> bool:
	if kind != "truck" or act != "" or load >= SAND:
		return false
	load_look = SiteGround.Look.SAND
	load = minf(SAND, load + much)
	return true


func _mixer(_delta: float) -> void:
	curl = move_toward(curl, 1.0 if _goes() else 0.0, 0.12)
	if curl > 0.5:
		working = true
		ground.pour(front(-4.4), 0.16)


func _roller(_delta: float) -> void:
	working = held
	if absf(speed) > 0.3:
		ground.roll(front(1.9), way(yaw), 2.6, held)
	var spot := front(2.2)
	for block in blocks.inside(Vector3(spot.x, high + 0.5, spot.y), 1.0, false):
		if not block.rolled and block.at.y < high + 1.6 and speed > 0.5:
			block.rolled = true
			block.age = 0.0
			block.state = SiteBlocks.FALL
			block.move = Vector3.ZERO
			squashed.emit(block)


# --- the wrecking ball ---

func _crane(delta: float) -> void:
	time += delta
	var top := 0.0
	var some := find(7.6, PI if act == "whirl" else 1.1, 12.0, false, true)
	if some == null and _goes():
		_closer(7.6, 1.1, 12.0)
	if some:
		top = some.at.y - high
	lift = lerpf(lift, clampf(top * 0.42, 1.3, 4.4), 1.0 - exp(-2.5 * delta))
	reach = lerpf(reach, clampf(at.distance_to(Vector2(some.at.x, some.at.z)), 3.7, 6.0) if some else 4.6, 1.0 - exp(-3.0 * delta))
	match act:
		"":
			_turn_cab(delta)
			if _goes():
				_goal.x = angle_difference(yaw, facing())
				if wish != Vector3.INF:
					_goal.x = _cab_to(Vector2(wish.x, wish.z))
				elif some:
					_goal.x = _cab_to(Vector2(some.at.x, some.at.z), 1.2 if not looks() else PI)
				wish = Vector3.INF
				_side = -_side
				_start("swing")
		"swing":  # back, then with all its weight to the other side
			working = true
			if time < 0.45:
				_late(_goal.x - 1.15 * _side)
				_swing = 0.0
				cab = lerp_angle(cab, _goal.x - 1.15 * _side, 1.0 - exp(-8.0 * delta))
			elif time < 1.15:
				cab = rotate_toward(cab, _goal.x + 1.25 * _side, delta * 4.6)
			elif held:
				_start("whirl")
				whirl = 2.4 * _side
			else:
				_start("")
		"whirl":  # held: round and round
			working = true
			if some and stick.length() < 0.12 and at.distance_to(Vector2(some.at.x, some.at.z)) > 5.4:  # rolls after the house
				yaw = rotate_toward(yaw, atan2(some.at.x - at.x, some.at.z - at.y), delta)
				speed = 1.8
			whirl = move_toward(whirl, 3.7 * _side if held else 0.0, delta * (3.0 if held else 6.0))
			cab = wrapf(cab + whirl * delta, -PI, PI)
			if not held and absf(whirl) < 0.5:
				_start("")
	# the ball hangs on its chain: a weight that wants to be below the end of the boom
	var from := hang()
	var long := maxf(1.2, boom_high() - lift)
	# whirling lifts the ball: it is pulled down to what is still standing
	ball_move.y -= (130.0 if act == "whirl" and ball.y > high + top * 0.7 else 22.0) * delta
	ball_move *= exp(-0.5 * delta)
	ball += ball_move * delta
	var off := ball - from
	if off.length() > 0.01:
		var fixed := from + off.normalized() * long
		ball_move += (fixed - ball) / maxf(delta, 0.004) * 0.92
		ball = fixed
	ball_move = ball_move.limit_length(24.0)
	var floor_ := ground.height(Vector2(ball.x, ball.z)) + BALL
	if ball.y < floor_:
		ball.y = floor_
		ball_move.y = maxf(0.0, ball_move.y)
	var fast := ball_move.length()
	if fast > 2.5:
		var met := blocks.inside(ball, BALL + 0.25)
		if not met.is_empty():
			var big := false
			for block in met:
				big = big or block.state == SiteBlocks.STAND
				blocks.hit(block, 3 if fast > 5.0 else 1, ball_move * 0.75 + Vector3(0, 2.2, 0))
			if big:
				ball_move *= 0.72
				if _calm <= 0.0:
					_calm = 0.12
					smashed.emit(ball, clampf(fast / 11.0, 0.35, 1.0))
	_calm -= delta


# --- jaws and drill ---

func _jaws(delta: float) -> void:
	time += delta
	working = act != ""
	match act:
		"":
			_rest(delta)
			curl = lerpf(curl, 0.35 + 0.1 * sin(time * 2.0), 0.15)
			if not _goes():
				return
			_target = find(6.2, 1.2, 7.6, false)
			if _target == null and _closer(6.2, 1.2, 7.6):
				return
			if _target == null:
				_target = find(6.2, 1.2, 7.6)
			wish = Vector3.INF
			_start("bite" if _target else "snap")
		"bite":
			if _target.state == SiteBlocks.GONE:
				_start("")
				return
			var flat := Vector2(_target.at.x, _target.at.z)
			_goal = Vector3(_cab_to(flat), _target.at.y - high, clampf(at.distance_to(flat) - 0.3, 3.0, 6.2))
			_late(_goal.x)
			if time < 0.3:
				curl = lerpf(curl, 0.0, 0.3)
			_toward(_goal.z, _goal.y, _goal.x, 1.0 - exp(-13.0 * delta))
			if time > 0.34:
				curl = move_toward(curl, 1.0, delta * 12.0)
			if time > 0.42 and not _done:
				_done = true
				bitten.emit(_target)
				blocks.take(_target, "eaten")
			if time > 0.62:
				_start("")
		"snap":
			curl = 1.0 if fmod(time, 0.3) > 0.15 else 0.0
			if time > 0.6:
				_start("")


func _drill(delta: float) -> void:
	time += delta
	working = act != ""
	if act == "":
		_rest(delta)
		if not _goes():
			return
		_target = find(5.4, 0.8, 6.0, false)
		if _target == null and _closer(5.4, 0.8, 6.0):
			return
		var place := at + way(facing()) * _dig_far()
		if wish != Vector3.INF:
			var off := Vector2(wish.x, wish.z) - at
			place = at + off.limit_length(5.4)
		if _target:
			place = Vector2(_target.at.x, _target.at.z)
		_goal = Vector3(place.x, 0, place.y)
		wish = Vector3.INF
		_start("drill")
		return
	var here := Vector2(_goal.x, _goal.z)
	var far := clampf(at.distance_to(here), 3.0, 6.0)
	_late(_cab_to(here))
	if _target:
		_toward(far - 0.4, _target.at.y - high, _cab_to(here), 1.0 - exp(-9.0 * delta))
		if time > 0.35 and fmod(time, 0.16) < delta:
			if _target.state == SiteBlocks.STAND:
				if blocks.hit(_target, 1, Vector3(way(yaw + cab).x, 0.6, way(yaw + cab).y) * 2.5):
					smashed.emit(tip(), 0.5)
			else:
				_target = null
				_start("")
				return
	else:
		_toward(far, ground.height(here) - high + 0.1, _cab_to(here), 1.0 - exp(-9.0 * delta))
		if time > 0.3:
			var out := ground.dig(here, 1.35, 1.9 * delta)
			if out > 0.0:
				var off := Vector2.from_angle(randf() * TAU) * randf_range(1.7, 2.3)
				ground.heap(here + off, out, SiteGround.Look.EARTH, 0.9)
				if not _done or fmod(time, 0.25) < delta:
					_done = true
					scooped.emit(here, out)
				if fmod(time, 0.3) < delta:
					blocks.wake_near(Vector3(here.x, 0, here.y), 2.6)
	if time > 0.75 and not held:
		_start("")
	elif time > 3.0:
		_start("")


# --- the tank ---

func _tank(delta: float) -> void:
	time += delta
	_shoot = _shoot or held or _once
	var to := wish if wish != Vector3.INF else mark
	var goal := _cab_to(Vector2(to.x, to.z))
	cab = wrapf(lerp_angle(rotate_toward(cab, goal, delta * 1.5), goal, 1.0 - exp(-9.0 * delta)), -PI, PI)
	curl = maxf(0.0, curl - delta * 3.0)
	if act == "load":
		if time > 0.75:
			_start("")
		return
	if not _shoot or absf(angle_difference(cab, goal)) > 0.12:  # the turret comes round first
		return
	_shoot = false
	wish = Vector3.INF
	var ahead := way(yaw + cab)
	var mouth := at + ahead * 3.0
	var from := Vector3(mouth.x, high + 2.0, mouth.y)
	_shells.append({"from": from, "to": to, "age": 0.0, "time": maxf(0.22, from.distance_to(to) / 26.0), "at": from})
	curl = 1.0
	speed -= 2.5 * ahead.dot(way(yaw))
	shot.emit(from, to)
	_start("load")


func _fly(delta: float) -> void:
	for i in range(_shells.size() - 1, -1, -1):
		var one := _shells[i]
		one.age += delta
		var t := minf(1.0, float(one.age) / float(one.time))
		one.at = (one.from as Vector3).lerp(one.to, t) + Vector3(0, sin(t * PI) * (0.5 + float(one.time) * 1.6), 0)
		if t >= 1.0:
			_shells.remove_at(i)
			explode(one.to)


func explode(there: Vector3) -> void:
	blocks.blast(there, 1.9, 4, 9.5)
	var flat := Vector2(there.x, there.z)
	if there.y < ground.height(flat) + 1.4:
		ground.dig(flat, 2.3, 0.75)
		blocks.wake_near(there, 4.0)
	burst.emit(there)


# --- the magnet ---

## The best thing for the magnet: a loose block, one of a house, or something from the bag. With its hands full: the place where it lets go.
func _pick() -> void:
	mark_block = null
	var from := pivot()
	var face := facing()
	var want := lerpf(4.4, FARTHEST - 0.2, rise) if looks() else 6.3
	if not grip.is_empty() or grip_toy:
		var there := from + way(face) * want
		var edge := SiteGround.HALF - Vector2.ONE * 1.6
		there = there.clamp(-edge, edge)
		mark = Vector3(there.x, blocks.top(there), there.y)
		return
	var least := INF
	var wide := 0.45 if looks() else 0.95
	for block in blocks.all:
		if block.state in [SiteBlocks.GONE, SiteBlocks.HELD] or block.rolled or block.at.y - high > 7.0:
			continue
		var score := _score(Vector2(block.at.x, block.at.z), from, face, want, wide) + (1.4 if block.state == SiteBlocks.STAND else 0.0) - block.at.y * 0.3
		if wish != Vector3.INF:
			score = block.at.distance_to(wish)
		if score < least:
			least = score
			mark_block = block
	if toys:
		for toy in toys.all:
			if not toys.liftable(toy):
				continue
			var score := _score(toy.at, from, face, want, wide)
			if wish != Vector3.INF:
				score = toy.place().distance_to(wish)
			if score < least:
				least = score
				mark_block = null
				mark_toy = toy
	if mark_block:
		mark = mark_block.at
	elif mark_toy:
		mark = mark_toy.place() + Vector3(0, minf(SiteToys.tall(mark_toy.kind), 2.0) * 0.5, 0)
	else:
		var there := from + way(face) * want
		mark = Vector3(there.x, ground.height(there), there.y)


func _score(spot: Vector2, from: Vector2, face: float, want: float, wide: float) -> float:
	var off := spot - from
	var away := off.length()
	var side := absf(angle_difference(face, atan2(off.x, off.y)))
	if away < NEAREST - 0.4 or away > FARTHEST + 0.5 or side > wide and wish == Vector3.INF:
		return INF
	return absf(away - want) * (1.2 if looks() else 0.5) + side * (5.0 if looks() else 2.6)


func full_hands() -> bool:
	return not grip.is_empty() or grip_toy != null


## All that hangs on the magnet falls down.
func let_go() -> void:
	var many := grip.size() + int(grip_toy != null)
	for block in grip:
		blocks.let_go(block, Vector3(ball_move.x, -1.0, ball_move.z) * 0.5)
	grip.clear()
	if grip_toy:
		grip_toy.held = false
		grip_toy = null
	if many > 0:
		dropped.emit(ball - Vector3(0, SHOE, 0), many)


func _magnet(delta: float) -> void:
	time += delta
	grip = grip.filter(func(one: SiteBlocks.Block) -> bool: return one.state == SiteBlocks.HELD)
	if grip_toy and (not toys or not grip_toy in toys.all):
		grip_toy = null
	working = act != ""
	_pressed = _pressed and held
	var below := 0.0
	for i in grip.size():
		below = maxf(below, -BUNCH[i].y - SHOE + SiteBlocks.HALF)
	if grip_toy:
		below = maxf(below, SiteToys.tall(grip_toy.kind))
	var under := blocks.top(Vector2(ball.x, ball.z)) - high
	var quick := 1.0 - exp(-5.0 * delta)
	var goal := 0.0
	match act:
		"":
			_turn_cab(delta)
			reach = lerpf(reach, lerpf(4.4, FARTHEST - 0.2, rise) if looks() else 6.3, quick)
			goal = maxf(4.0, under + SHOE + below + 0.7)
			if _once or held and not _pressed:  # one press, one go: whoever keeps the button down does not drop it at once
				_pressed = held
				_target = mark_block
				_goal = mark
				wish = Vector3.INF
				_start("drop" if full_hands() else "grab")
		"grab", "drop":
			var there := Vector2(_goal.x, _goal.z)
			var off := there - pivot()
			var turn := angle_difference(yaw, atan2(off.x, off.y))
			_swing = 0.0
			cab = wrapf(lerp_angle(cab, turn, 1.0 - exp(-8.0 * delta)), -PI, PI)
			reach = lerpf(reach, clampf(off.length(), NEAREST, FARTHEST), 1.0 - exp(-8.0 * delta))
			var low := _goal.y - high + SHOE + 0.8 if act == "grab" else blocks.top(there) - high + SHOE + below + 0.12
			var near := Vector2(ball.x, ball.z).distance_to(there) < 0.6
			goal = low if near or time > 0.8 else maxf(low + 1.4, minf(lift, 6.5))
			if not _done and (near and absf(ball.y - high - low) < 0.4 or time > 1.7):
				_done = true
				time = 0.0
				if act == "drop":
					let_go()
				else:
					_snap()
			if _done:
				goal = low
				if time > 0.22:
					_start("")
	lift = lerpf(lift, clampf(goal, 1.2, boom_high() - 0.7), 1.0 - exp(-(7.0 if act != "" else 4.0) * delta))
	# it hangs on its chain and swings a little
	var top := hang()
	ball_move += (Vector3(top.x - ball.x, 0, top.z - ball.z) * 60.0 - Vector3(ball_move.x, 0, ball_move.z) * 8.0) * delta
	ball_move.y = 0.0
	ball_move = ball_move.limit_length(16.0)
	ball += ball_move * delta
	ball.y = maxf(high + lift, ground.height(Vector2(ball.x, ball.z)) + SHOE + 0.05)
	var off := Vector2(ball.x - top.x, ball.z - top.z)
	if off.length() > 2.2:
		off = off.limit_length(2.2)
		ball = Vector3(top.x + off.x, ball.y, top.z + off.y)
	var turned := Basis(Vector3.UP, yaw + cab)
	for i in grip.size():
		var block := grip[i]
		block.at = block.at.lerp(ball + turned * BUNCH[i], 1.0 - exp(-14.0 * delta))
		block.turn = block.turn.slerp(Quaternion(turned), 1.0 - exp(-6.0 * delta))
	if grip_toy:
		grip_toy.air = grip_toy.air.lerp(ball - Vector3(0, SHOE + SiteToys.tall(grip_toy.kind), 0), 1.0 - exp(-14.0 * delta))
		grip_toy.at = Vector2(grip_toy.air.x, grip_toy.air.z)
		grip_toy.high = grip_toy.air.y


## Current on: what is below the horseshoe jumps up to it.
func _snap() -> void:
	var here := ball - Vector3(0, SHOE, 0)
	if mark_toy and toys and toys.liftable(mark_toy) and _target == null:
		if mark_toy.at.distance_to(Vector2(here.x, here.z)) < 2.6:
			grip_toy = mark_toy
			toys.lift(grip_toy)
	else:
		if _target and _target.state != SiteBlocks.GONE and _target.at.distance_to(here) < 3.2:
			blocks.grab(_target)
			grip.append(_target)
		var near := blocks.inside(here - Vector3(0, 0.6, 0), 1.7, false)
		near.sort_custom(func(a: SiteBlocks.Block, b: SiteBlocks.Block) -> bool: return a.at.distance_squared_to(here) < b.at.distance_squared_to(here))
		for block in near:
			if grip.size() < BUNCH.size() and not block.rolled:
				blocks.grab(block)
				grip.append(block)
	grabbed.emit(here, grip.size() + int(grip_toy != null))


# --- the fire engine ---

func mouth() -> Vector3:
	var flat := pivot() + way(yaw + cab) * MOUTH.x
	return Vector3(flat.x, high + MOUTH.y, flat.y)


## A place on the way of the water, t = 0 at the mouth, 1 where it comes down.
func jet_way(t: float) -> Vector3:
	var from := mouth()
	return from.lerp(jet_at, t) + Vector3(0, sin(t * PI) * (0.35 + from.distance_to(jet_at) * 0.075), 0)


func _firetruck(delta: float) -> void:
	time += delta
	if act == "" and _goes():
		_goal = wish
		wish = Vector3.INF
		_start("spray")
	elif act == "spray" and held:
		_goal = Vector3.INF
	var to := _goal if act == "spray" and _goal != Vector3.INF else mark
	var off := Vector2(to.x, to.z) - pivot()
	var turn := angle_difference(yaw, atan2(off.x, off.y))
	cab = wrapf(lerp_angle(rotate_toward(cab, turn, delta * 1.5), turn, 1.0 - exp(-9.0 * delta)), -PI, PI)
	if act != "spray":
		jet = move_toward(jet, 0.0, delta * 5.0)
		if jet <= 0.0:
			jet_at = to
		_wear = 0.0
		return
	if not held and time > 1.1:
		_start("")
		return
	working = true
	jet_at = to if jet <= 0.0 else jet_at.lerp(to, 1.0 - exp(-9.0 * delta))
	if absf(angle_difference(cab, turn)) > 0.25 and jet <= 0.0:  # the cannon comes round first
		time = minf(time, 0.1)
		return
	jet = move_toward(jet, 1.0, delta * 3.2)
	if jet < 1.0:
		return
	_soak -= delta
	if _soak > 0.0:
		return
	_soak = 0.1
	var flat := Vector2(jet_at.x, jet_at.z)
	var push := (flat - at).normalized()
	if water:
		water.pour(flat, WATER * 0.1)
	for block in blocks.inside(jet_at, 0.7, false):
		blocks.hit(block, 1, Vector3(push.x, 0.45, push.y) * 2.6)
	var wall := blocks.inside(jet_at, 0.35, true, false)
	_wear = _wear + 0.1 if not wall.is_empty() else 0.0
	if _wear > 0.65:  # even a house gives way after a while
		_wear = 0.0
		wall.sort_custom(func(a: SiteBlocks.Block, b: SiteBlocks.Block) -> bool: return a.at.distance_squared_to(jet_at) < b.at.distance_squared_to(jet_at))
		blocks.hit(wall[0], 1, Vector3(push.x, 0.5, push.y) * 6.0)
	if toys:
		toys.soak(jet_at, push)
	sprayed.emit(jet_at)
