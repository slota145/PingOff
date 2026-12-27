extends BattleKitchen
## Ice: points of ice grow out of the snow one after another towards the aim. They stand for a moment like a fence: snowballs of the others break on
## them. Its star: a great crystal, and in rings around it everybody freezes.

const THROW := {"snow": 9.0, "speed": 4.0, "load": 1.8, "pause": 0.42, "range": 6.8, "aim": "line", "throw": [{"do": "own", "fly": 11.0}]}
const STAR := {"need": 10.0, "aim": "around", "reach": 3.8, "long": 1.0, "blocks": [{"do": "own"}, {"do": "own", "at": 0.25, "times": 3, "every": 0.15, "wave": true}]}
const CLIPS: Array[String] = ["ice_grow"]
const THROW_SOUND: Array = ["ice_grow", -11.0, 1.15]
const STAR_SOUND: Array = ["ice_grow", -3.0, 0.75]
const THROW_MOVE := "stomp"
const STAR_MOVE := "raise"
const SPIKES := 48
const STAND := 0.75
const GAP := 0.78
const LONG := 1.9

## A row that is still growing.
class Row:
	var from: Vector2
	var way: Vector2
	var gone := 0.0
	var next := 0.95
	var marks := 0

var _rows: Array[Row] = []
var _at := PackedVector2Array()
## Seconds since it came out of the snow.
var _age := PackedFloat32Array()
var _size := PackedFloat32Array()
var _next := 0
var _left := 0.0
var _spot: Vector2
var _hit := 0
var _nodes: Array[Node3D] = []
var _shown := PackedByteArray()
var _crystal: Node3D


func begin() -> void:
	_at.resize(SPIKES)
	_age.resize(SPIKES)
	_age.fill(9.0)
	_size.resize(SPIKES)


func _spike(at: Vector2, size: float) -> void:
	if at.distance_to(battle.arena.hole) < battle.arena.hole_radius + 0.25:  # not out of the water
		return
	_at[_next] = at
	_age[_next] = 0.0
	_size[_next] = size
	_next = (_next + 1) % SPIKES


func act(block: Dictionary, turn: int) -> void:
	if not me.show_star:
		var row := Row.new()
		row.from = me.at
		row.way = me.show_way
		_rows.append(row)
	elif not block.has("wave"):
		_left = LONG
		_hit = 0
		_spot = me.at
	else:
		var wide := 1.7 + 1.2 * turn
		for i in 6 + 3 * turn:
			var at := me.at + Vector2.from_angle((i + 0.5 * (turn % 2)) * TAU / (6 + 3 * turn)) * wide
			if battle.arena.touched(at, 0.2) == -1 and not battle.arena.outside(at):
				_spike(at, 0.85)
		for who in enemies():
			if not _hit & (1 << who.index) and who.at.distance_to(me.at) < (wide + 0.5) * me.star_more:
				_hit |= 1 << who.index
				battle._touch_with(who, {"freeze": 1.0})
				battle._strike(who, 2.0 * me.star_more, who.at - me.at, 1.0, me, false)


func fallen() -> void:
	_rows.clear()
	_left = 0.0


func step(delta: float) -> void:
	_left -= delta
	for i in SPIKES:
		_age[i] += delta
	for k in range(_rows.size() - 1, -1, -1):
		var row := _rows[k]
		row.gone += 11.0 * delta
		while row.next <= row.gone:
			var at := row.from + row.way * row.next
			if row.next > me.reach + 0.1 or battle.arena.touched(at, 0.2) != -1 or battle.arena.outside(at):
				_rows.remove_at(k)
				break
			_spike(at, 1.0 + 0.05 * row.next)
			row.next += GAP
			for who in enemies():
				if not row.marks & (1 << who.index) and who.at.distance_to(at) < 0.82:
					row.marks |= 1 << who.index
					battle._touch_with(who, {"slow": 0.5})
					battle._strike(who, 1.5, row.way, 3.0, me, true)
	for shot in battle.shots:  # the fence
		if not shot.alive or shot.team == me.team or shot.heavy or shot.soft or shot.way == BattleShot.ORBIT or shot.height > 1.3:
			continue
		for i in SPIKES:
			if _age[i] < STAND and _at[i].distance_squared_to(shot.at) < 0.14:
				battle._burst(shot)
				break


func ready() -> void:
	for i in SPIKES:
		_nodes.append(prop("icespikes"))
	_shown.resize(SPIKES)
	_crystal = prop("bigcrystal")


func show(_delta: float) -> void:
	for i in SPIKES:
		var on_ := _age[i] < STAND and not battle.over
		if on_ and not _shown[i]:
			_nodes[i].rotation.y = i * 2.4
			effects.puff(spot3(_at[i], 0.1), Color.WHITE, 0.06, 2.6, 0.35)
		_shown[i] = int(on_)
		_nodes[i].visible = on_
		if on_:
			var up := grown(_age[i], STAND, 0.14, 0.22)
			_nodes[i].position = spot3(_at[i])
			_nodes[i].scale = Vector3(lerpf(0.7, 1.0, up), up, lerpf(0.7, 1.0, up)) * _size[i]
	_crystal.visible = _left > 0.0 and going()
	if _crystal.visible:
		var up := grown(LONG - _left, LONG, 0.28, 0.3)
		_crystal.position = spot3(_spot + Vector2(0, -0.85))  # behind the penguin, seen from the player
		_crystal.scale = Vector3(lerpf(0.6, 1.0, up), up, lerpf(0.6, 1.0, up)) * 1.05


func block(what: Dictionary, _at_: Vector2) -> void:
	if what.do == "own" and me.show_star:
		if what.has("wave"):
			effects.ring(me.at, 1.7 + 1.2 * (me.show_done[1] - 1), Color("#8fdcff"), 0.4)
		else:
			sound("crystal", -7.0, 0.8)
			effects.puff(spot3(me.at, 0.4), Color("#d5f3ff"), 0.10, 6.0, 0.6, true, 85.0)


static func move(what: String) -> PenguinMove:
	return gesture(what)
