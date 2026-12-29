extends BattleKit
## The banana: its banana flies like a boomerang and hits on both ways. Its star: a rain of bananas; every one leaves a peel on the snow, and
## whoever of the others steps on it... whoops!

const THROW := {"snow": 9.0, "speed": 4.3, "load": 1.5, "pause": 0.38, "range": 7.0, "aim": "line",
	"throw": [{"do": "shots", "shot": {"way": "boomerang", "look": "banana_b", "fly": 12.0, "size": 0.38, "damage": 1.6}}]}
const PEEL := {"radius": 0.62, "seconds": 5.0, "slip": 0.8, "look": "banana_slip"}
const STAR := {"need": 9.0, "blocks": [
	{"do": "rain", "at": 0.25, "times": 11, "every": 0.12, "area": 2.5, "shot": {"look": "banana_b", "fly": 9.5, "size": 0.40, "damage": 1.0, "splash": 0.95, "fall": true, "leave": PEEL}},
	{"do": "rain", "at": 0.40, "times": 3, "every": 0.38, "area": 1.4, "shot": {"look": "banana_bunch", "fly": 9.5, "size": 0.50, "damage": 1.5, "splash": 1.2, "fall": true, "leave": PEEL}}]}
const LOOKS := {"banana_b": ["banana_b", 0.30, "spin", ["#ffffff"]], "banana_bunch": ["banana_bunch", 0.34, "face", ["#ffffff"]], "banana_skin": ["banana_peel", 0.45, "spin", ["#ffffff"]]}
const POOLS := {"banana_slip": Color(1.0, 0.95, 0.62, 0.45)}
const SPLATS := {"banana_b": [Color("#fff1c4"), "", 0.0, 1.0], "banana_bunch": [Color("#fff1c4"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["banana_whirl", "slime_slip", "boing"]
const THROW_SOUND: Array = ["banana_whirl", -9.0, 1.1]
const STAR_SOUND: Array = ["boing", -6.0, 1.3]
const THROW_MOVE := "fling"
const STAR_MOVE := "sunny"
## Seconds a stepped-on peel flies.
const AWAY := 0.30

## The last peel somebody slipped on: how many so far, where, who.
var _slips := 0
var _where := Vector2.ZERO
var _who := 0
var _seen := 0
var _skins: MultiMesh
var _time := 0.0


# --- the rules ---

func _mine(zone: BattleRound.Zone) -> bool:
	return zone.alive and zone.owner == me and zone.look == "banana_slip"


func step(_delta: float) -> void:
	for zone in battle.zones:
		if not _mine(zone) or zone.left <= AWAY or zone.long - zone.left < 0.15:
			continue
		for who in enemies():
			if who.safe > 0.0 or who.velocity.length() < 1.0 or who.at.distance_to(zone.at) > zone.radius:
				continue
			zone.left = AWAY
			_slips += 1
			_where = zone.at
			_who = who.index
			battle._touch_with(who, {"dizzy": 0.8})
			battle._strike(who, 0.5, who.velocity, 7.5, me, false)
			break


# --- the pictures ---

func ready() -> void:
	_skins = MultiMesh.new()
	_skins.transform_format = MultiMesh.TRANSFORM_3D
	_skins.mesh = BattleMeshes.of("banana_skin")
	_skins.instance_count = battle.zones.size()
	_skins.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _skins
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-26, -1, -20), Vector3(52, 12, 40))
	field.add_child(node)


func show(delta: float) -> void:
	_time += delta
	var count := 0
	for i in battle.zones.size():
		var zone := battle.zones[i]
		if battle.over or not _mine(zone):
			continue
		var size := 1.30 * KitBits.pop(zone.long - zone.left, 1.0, 5.0)
		var at := Vector3(zone.at.x, 0.03, zone.at.y)
		var turn := Basis(Vector3.UP, i * 1.7)
		if zone.left < AWAY:  # up in the air, over and over
			var t := 1.0 - zone.left / AWAY
			at.y += 1.5 * sin(t * PI * 0.75)
			turn = turn * Basis(Vector3.RIGHT, t * 7.0)
			size *= 1.0 - 0.6 * t
		_skins.set_instance_transform(count, Transform3D(turn.scaled(Vector3.ONE * size), at))
		count += 1
	_skins.visible_instance_count = count
	if _slips != _seen:
		_seen = _slips
		sound("slime_slip", -8.0, 1.2, 80, _where)
		effects.puff(Vector3(_where.x, 0.2, _where.y), Color("#ffe58a"), 0.06, 3.4, 0.5)
		var other := actors[_who] if _who < actors.size() else null
		if is_instance_valid(other) and battle.fighters[_who].playing():
			other.hop(0.6, 0.45)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"fling":  # flat out of the wrist
			m.to(0.05, {"fwd_r": 0.9, "lift_r": 1.7, "twist": 0.65, "tilt": 0.10, "bend": 0.08, "jaw": 0.6, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.12, {"fwd_r": 1.7, "lift_r": 0.9, "twist": 0.85, "lift_l": 0.9}, PenguinMove.OUT)
			m.rest(0.26, PenguinMove.BACK)
		"sunny":  # both wings to the sky: come down!
			m.to(0.12, {"squash": -0.17, "lift": 0.3, "nod": 0.15}, PenguinMove.OUT)
			m.to(0.12, {"squash": 0.15, "lift": 2.0, "nod": -0.35, "y": 0.25, "joy": 1.0, "jaw": 1.0}, PenguinMove.OUT)
			m.to(0.12, {"y": 0.0, "squash": -0.05}, PenguinMove.IN)
			for i in 5:
				m.to(0.13, {"tilt": 0.14 if i % 2 == 0 else -0.14, "lift_l": 2.1 if i % 2 == 0 else 1.5, "lift_r": 1.5 if i % 2 == 0 else 2.1, "ly": 0.07 if i % 2 == 0 else 0.0, "ry": 0.0 if i % 2 == 0 else 0.07, "squash": 0.04})
			m.rest(0.25)
		_:
			return null
	return m
