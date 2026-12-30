class_name SiteBlocks
extends RefCounted
## The blocks of the old houses: standing in their house, tumbling, or lying about. A small physics of its own (every loose block is a ball that likes to lie on a
## face), so that a hundred of them cost a phone next to nothing and never tremble. No graphics here.

## A block has been knocked but holds / has come loose / a loose one has landed (how hard) / is gone for good.
signal knocked(block: Block)
signal loosened(block: Block)
signal landed(block: Block, how: float)
signal gone(block: Block, why: String)
## Nothing holds the rest of the house any more; it has fallen completely.
signal falling(house: Ruin)
signal fallen(house: Ruin)
## The first crack in a new house: from now on it is blocks.
signal opened(house: Ruin)

## HELD = the magnet has it.
enum {STAND, FALL, REST, GONE, HELD}
const HALF := 0.8
const NEAR := 1.42
const PULL := 17.0
const SIDES: Array[Vector3i] = [Vector3i.LEFT, Vector3i.RIGHT, Vector3i.FORWARD, Vector3i.BACK]
## More loose blocks than that: the oldest ones vanish.
const MOST := 110
const NONE: Array = []


class Block:
	extends RefCounted
	var number := 0
	var piece := ""
	var tint := Color.WHITE
	var at := Vector3.ZERO
	var turn := Quaternion.IDENTITY
	var move := Vector3.ZERO
	var spin := Vector3.ZERO
	var state := STAND
	var hard := 2
	## How many knocks it has felt already.
	var hurt := 0
	var color := Color.TRANSPARENT
	var cell := Vector3i.ZERO
	var house: Ruin
	## Seconds it has lain still, since it came loose.
	var calm := 0.0
	var age := 0.0
	## 0..1: rolled out like dough.
	var flat := 0.0
	var rolled := false
	## Trembles after a knock (seconds left).
	var shiver := 0.0
	## Shot out of the vacuum cleaner: it hits harder until it lands.
	var thrown := false


class Ruin:
	extends RefCounted
	var id := ""
	var lot := 0
	var coat := 0
	var at := Vector2.ZERO
	var size := Vector3i.ZERO
	var standing: Dictionary[Vector3i, Block] = {}
	var total := 0
	var bottom := 0
	var doomed := false
	var done := false
	var wait := 0.0
	## Nobody has touched it yet (new houses are drawn in one piece so long).
	var whole := false
	## Blocks nothing stands under from the start: awnings, a scoop of ice cream. Any neighbour holds them.
	var hanging: Dictionary[Vector3i, bool] = {}

	func part_down() -> float:
		return 1.0 - standing.size() / float(maxi(1, total))


var all: Array[Block] = []
var houses: Array[Ruin] = []
var ground: SiteGround
## Blocks swim (SiteGame sets it).
var water: SiteWater
var _next := 0
var _grid: Dictionary[int, Array] = {}
## The same for what stands; made anew only when something has changed (a town has hundreds of blocks).
var _walls: Dictionary[int, Array] = {}
var _stale := true
var _look_at := 0


func _init(ground_: SiteGround) -> void:
	ground = ground_


func raise(id: String, lot: int, at: Vector2, coat := 0, only: Array = []) -> Ruin:
	var house := Ruin.new()
	house.id = id
	house.lot = lot
	house.coat = coat
	house.at = at
	house.size = SitePlans.size_of(id)
	var plan := SitePlans.blocks(id, coat)
	if not only.is_empty() and plan.all(func(one: Dictionary) -> bool: return one.piece == SitePlans.STUFF or one.cell in only):
		only = []  # nobody has touched it; saves up to 0.66.0 do not know the bricks in the middle
	var full: Dictionary[Vector3i, bool] = {}
	for one in plan:
		full[one.cell] = true
	for cell in full:
		if not _stands(full, cell):
			house.hanging[cell] = true
	for one in plan:
		house.total += 1
		house.bottom += int(one.cell.y == 0)
		if not only.is_empty() and not one.cell in only:
			continue
		var block := Block.new()
		block.number = _next
		_next += 1
		block.piece = one.piece
		block.tint = one.tint
		block.hard = one.hard
		block.color = one.get("color", Color.TRANSPARENT)
		block.cell = one.cell
		block.house = house
		block.at = Vector3(at.x, 0, at.y) + (one.at as Vector3)
		block.turn = Quaternion(Vector3.UP, one.turn * PI / 2.0)
		house.standing[block.cell] = block
		all.append(block)
	house.whole = not SitePlans.HOUSES.has(id) and house.standing.size() == house.total
	houses.append(house)
	_stale = true
	return house


func _open(house: Ruin) -> void:
	if house.whole:
		house.whole = false
		opened.emit(house)


func remove_house(house: Ruin) -> void:
	houses.erase(house)
	for block in all:
		if block.house == house and block.state == STAND:
			block.state = GONE
	_stale = true
	_sweep()


func loose() -> int:
	var out := 0
	for block in all:
		out += int(block.state == FALL or block.state == REST)
	return out


# --- what machines do to them ---

## A knock: power counts against how hard it is; push = how it flies if it comes loose.
func hit(block: Block, power: int, push: Vector3) -> bool:
	if block.state == GONE or block.state == HELD:
		return false
	if block.state != STAND:
		_wake(block)
		block.move += push * 0.8
		block.spin += _whirl(push)
		return true
	_open(block.house)
	block.hard -= power
	block.hurt += 1
	if block.hard > 0:
		block.shiver = 0.35
		knocked.emit(block)
		return false
	_loosen(block, push)
	return true


func _whirl(push: Vector3) -> Vector3:
	return Vector3(push.z, randf_range(-1.5, 1.5), -push.x) * 0.55 + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))


func _loosen(block: Block, push: Vector3) -> void:
	if block.state != STAND:
		return
	_open(block.house)
	_stale = true
	block.house.standing.erase(block.cell)
	block.house.wait = minf(block.house.wait, 0.0) if block.house.wait <= 0.0 else block.house.wait
	block.state = FALL
	block.move = push
	block.spin = _whirl(push) if push.length() > 0.5 else Vector3(randf_range(-1, 1), randf_range(-0.6, 0.6), randf_range(-1, 1))
	loosened.emit(block)


func _wake(block: Block) -> void:
	if block.state == REST:
		block.state = FALL
		block.calm = 0.0
		block.spin = Vector3.ZERO


func take(block: Block, why: String) -> void:
	if block.state == GONE:
		return
	if block.state == STAND:
		_open(block.house)
		_stale = true
		block.house.standing.erase(block.cell)
	block.state = GONE
	gone.emit(block, why)
	wake_near(block.at, 2.4)


## The magnet pulls it off its house or off the ground / lets go of it.
func grab(block: Block) -> void:
	if block.state == STAND:
		_loosen(block, Vector3.ZERO)
	if block.state == FALL or block.state == REST:
		var at := block.at
		block.state = HELD
		block.move = Vector3.ZERO
		block.spin = Vector3.ZERO
		wake_near(at, 2.4)


func let_go(block: Block, move: Vector3) -> void:
	if block.state == HELD:
		block.state = FALL
		block.calm = 0.0
		block.age = 0.0
		block.move = move


## One that was gone flies again.
func throw(block: Block, move: Vector3) -> void:
	if not block in all:
		all.append(block)
	block.state = FALL
	block.calm = 0.0
	block.age = 0.0
	block.move = move
	block.spin = Vector3(randf_range(-4, 4), randf_range(-4, 4), randf_range(-4, 4))
	block.thrown = true


## The ground a block lies on; in water it swims, three quarters of it below.
func _floor(here: Vector2) -> float:
	var high := ground.height(here)
	var pool := water.pool_at(here) if water else null
	return maxf(high, pool.level - 1.1) if pool else high


## How high the topmost thing is that lies or stands here.
func top(here: Vector2, far := 0.95) -> float:
	var out := _floor(here)
	for block in all:
		if absf(block.at.x - here.x) < far and absf(block.at.z - here.y) < far and (block.state == STAND or block.state == REST):
			out = maxf(out, block.at.y + HALF * (1.0 - 0.86 * block.flat))
	return out


func wake_near(at: Vector3, radius: float) -> void:
	for block in all:
		if block.state == REST and block.at.distance_squared_to(at) < radius * radius:
			_wake(block)


## Everything in a ball: machines, the wrecking ball. Returns the blocks met.
func inside(at: Vector3, radius: float, standing := true, lying := true) -> Array[Block]:
	var out: Array[Block] = []
	var reach := radius + 0.75
	var far := reach * reach
	for block in all:
		if absf(block.at.x - at.x) < reach and (block.state == STAND and standing or lying and (block.state == FALL or block.state == REST)) and block.at.distance_squared_to(at) < far:
			out.append(block)
	return out


## Loose blocks are shoved out of the way of something round that moves.
func shove(at: Vector3, radius: float, way: Vector3) -> int:
	var out := 0
	for block in inside(at, radius, false):
		var off := block.at - at
		off.y = 0.0
		var away := off.normalized() if off.length() > 0.05 else Vector3(1, 0, 0)
		var deep := radius + 0.72 - off.length()
		if deep <= 0.0:
			continue
		_wake(block)
		block.at += away * minf(deep, 0.25)
		var speed := block.move.dot(away)
		var want := maxf(0.0, way.dot(away)) * 1.15
		if speed < want:
			block.move += away * (want - speed)
			block.spin += _whirl(away * (want - speed) * 0.5)
		out += 1
	return out


## A blast: standing ones come loose, everything flies away from it.
func blast(at: Vector3, radius: float, power: int, strength: float) -> int:
	var out := 0
	for block in inside(at, radius):
		var off := block.at - at
		var near := 1.0 - clampf(off.length() / (radius + 0.75), 0.0, 1.0)
		var push := (off.normalized() + Vector3(0, 0.55, 0)).normalized() * strength * (0.45 + near)
		out += int(hit(block, power if near > 0.25 else maxi(1, power - 2), push))
	return out


# --- one step ---

func step(delta: float) -> void:
	_houses(delta)
	_grid.clear()
	var moving: Array[Block] = []
	for block in all:
		if block.shiver > 0.0:
			block.shiver = maxf(0.0, block.shiver - delta)
		if block.state == STAND:
			continue
		if block.state == FALL:
			moving.append(block)
		if block.state == FALL or block.state == REST:
			block.age += delta
			if block.rolled:
				block.flat = minf(1.0, block.flat + delta * 5.0)
				if block.age > 5.0:
					take(block, "faded")
					continue
			_grid.get_or_add(_key(block.at), []).append(block)
	if _stale:
		_stale = false
		_walls.clear()
		for block in all:
			if block.state == STAND:
				_walls.get_or_add(_key(block.at), []).append(block)
	for block in moving:
		_tumble(block, delta)
	_rest_check()
	if Engine.get_process_frames() % 20 == 0:
		_sweep()


static func _key(at: Vector3) -> int:
	return (floori(at.x / 1.6) + 512) * 1024 + floori(at.z / 1.6) + 512


func _tumble(block: Block, delta: float) -> void:
	if block.state != FALL:
		return
	block.move.y -= PULL * delta
	block.at += block.move * delta
	var touching := false
	var here := Vector2(block.at.x, block.at.z)
	# the fence
	for k: int in [0, 2]:
		var wall := 30.6 if k == 0 else 24.6
		if absf(block.at[k]) > wall:
			block.at[k] = clampf(block.at[k], -wall, wall)
			block.move[k] *= -0.4
	var half := HALF * (1.0 - 0.86 * block.flat)
	var floor_ := _floor(here) + half
	if block.at.y < floor_:
		touching = true
		block.thrown = false
		block.at.y = floor_
		if block.move.y < -3.0:
			landed.emit(block, -block.move.y)
			block.move.y *= -0.22
			block.spin *= 0.6
		else:
			block.move.y = 0.0
		block.move.x *= exp(-3.8 * delta)
		block.move.z *= exp(-3.8 * delta)
		var down := Vector2(ground.height(here - Vector2(0.6, 0)) - ground.height(here + Vector2(0.6, 0)), ground.height(here - Vector2(0, 0.6)) - ground.height(here + Vector2(0, 0.6)))
		if down.length() > 0.5:  # rolls down into a hole
			block.move += Vector3(down.x, 0, down.y) * 6.0 * delta
	var key := _key(block.at)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var some: Array = _grid.get(key + dx * 1024 + dz, NONE) + _walls.get(key + dx * 1024 + dz, NONE)
			for other: Block in some:
				if other == block or other.state == GONE or other.rolled or block.rolled:
					continue
				var off := block.at - other.at
				if absf(off.y) > NEAR or absf(off.x) > NEAR or absf(off.z) > NEAR:
					continue
				var far := off.length()
				if far >= NEAR:
					continue
				var away := off / far if far > 0.02 else Vector3(randf_range(-0.3, 0.3), 1, 0.1).normalized()
				var deep := NEAR - far
				var hard := other.state != FALL
				block.at += away * minf(deep, 0.22) * (1.0 if hard else 0.5)
				if not hard:
					other.at -= away * minf(deep, 0.22) * 0.5
				var speed := block.move.dot(away) - (0.0 if hard else other.move.dot(away))
				if away.y > 0.45:
					touching = true
				if speed < 0.0:
					block.move -= away * speed * (1.12 if hard else 0.6)
					if not hard:
						other.move += away * speed * 0.6
					elif speed < -3.6:
						if other.state == REST:
							_wake(other)
							other.move += away * speed * 0.35
						elif speed < -6.5:
							hit(other, 3 if block.thrown else 1, away * speed * (0.3 if not block.thrown else 0.5))
							block.thrown = false
						landed.emit(block, -speed)
	if block.at.y < floor_:
		block.at.y = floor_
	if touching:
		block.move.x *= exp(-1.6 * delta)
		block.move.z *= exp(-1.6 * delta)
		var goal := _on_a_face(block.turn)
		block.turn = block.turn.slerp(goal, 1.0 - exp(-7.0 * delta))
		block.spin *= exp(-9.0 * delta)
	if block.spin.length() > 0.05:
		block.turn = (Quaternion(block.spin.normalized(), minf(block.spin.length(), 9.0) * delta) * block.turn).normalized()
	if touching and Vector3(block.move.x, block.move.y * 0.5, block.move.z).length() < 0.6:
		block.calm += delta
		if block.calm > 0.3:
			block.state = REST
			block.move = Vector3.ZERO
			block.turn = _on_a_face(block.turn)
	else:
		block.calm = 0.0


## The nearest way to lie with one face down, turned round the vertical as it happens to be.
static func _on_a_face(turn: Quaternion) -> Quaternion:
	var basis := Basis(turn)
	var best := Vector3.UP
	var most := -1.0
	for k in 3:
		var up := absf(basis[k].y)
		if up > most:
			most = up
			best = basis[k] * signf(basis[k].y)
	var axis := best.cross(Vector3.UP)
	if axis.length() < 0.001:
		return turn
	return (Quaternion(axis.normalized(), best.angle_to(Vector3.UP)) * turn).normalized()


## A few resting ones in every step: does something still hold them?
func _rest_check() -> void:
	for i in mini(6, all.size()):
		_look_at = (_look_at + 1) % all.size()
		var block := all[_look_at]
		if block.state != REST:
			continue
		var under := block.at.y - HALF * (1.0 - 0.86 * block.flat) - _floor(Vector2(block.at.x, block.at.z))
		if under > 0.12:
			var held := false
			var key := _key(block.at)
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for other: Block in _grid.get(key + dx * 1024 + dz, NONE) + _walls.get(key + dx * 1024 + dz, NONE):
						if other != block and other.state != GONE and other.at.y < block.at.y - 0.4 and other.at.distance_to(block.at) < NEAR + 0.12:
							held = true
			if not held:
				_wake(block)
		elif under < -0.1:  # earth has come over it
			block.at.y = minf(block.at.y - under, block.at.y + 0.2)


## Blocks nothing holds come down, floor by floor; a house without its ground floor falls as a whole.
func _houses(delta: float) -> void:
	for house in houses:
		if house.done:
			continue
		house.wait -= delta
		if house.wait > 0.0 or house.standing.size() == house.total:
			continue
		house.wait = 0.075
		if not house.doomed:
			var feet := 0
			for cell in house.standing:
				feet += int(cell.y == 0)
			if feet < house.bottom * 0.5 or house.part_down() > 0.5:
				house.doomed = true
				falling.emit(house)
		var out: Array[Block] = []
		var lowest := 99
		for cell in house.standing:
			if not _held(house, cell):
				out.append(house.standing[cell])
			lowest = mini(lowest, cell.y)
		if out.is_empty() and house.doomed:  # one floor after another, from below
			for cell in house.standing:
				if cell.y == lowest and randf() < 0.6:
					out.append(house.standing[cell])
		for block in out:
			var away := block.at - Vector3(house.at.x, block.at.y, house.at.y)
			_loosen(block, away.normalized() * randf_range(0.4, 2.2) + Vector3(randf_range(-0.5, 0.5), 0, randf_range(-0.5, 0.5)))
		if house.standing.is_empty():
			house.done = true
			fallen.emit(house)


func _held(house: Ruin, cell: Vector3i) -> bool:
	if _stands(house.standing, cell):
		return true
	if house.hanging.has(cell):
		for by: Vector3i in SIDES:
			if house.standing.has(cell + by):
				return true
		return house.standing.has(cell + Vector3i.UP)
	return false


static func _stands(cells: Dictionary, cell: Vector3i) -> bool:
	if cell.y == 0 or cells.has(cell + Vector3i.DOWN):
		return true
	for by: Vector3i in SIDES:
		if cells.has(cell + by) and cells.has(cell + by + Vector3i.DOWN):
			return true
	return false


## The ground trembles: what lies about hops.
func tremble(at: Vector3, radius: float) -> void:
	for block in all:
		if block.state == REST and not block.rolled and block.at.distance_squared_to(at) < radius * radius:
			_wake(block)
			block.move = Vector3(randf_range(-0.6, 0.6), randf_range(2.2, 4.2), randf_range(-0.6, 0.6))
			block.spin = Vector3(randf_range(-2, 2), randf_range(-2, 2), randf_range(-2, 2))


func _sweep() -> void:
	var many := loose()
	if many > MOST:
		var old: Array[Block] = []
		for block in all:
			if block.state == REST:
				old.append(block)
		old.sort_custom(func(a: Block, b: Block) -> bool: return a.age > b.age)
		for i in mini(many - MOST, old.size()):
			take(old[i], "faded")
	all = all.filter(func(block: Block) -> bool: return block.state != GONE)
