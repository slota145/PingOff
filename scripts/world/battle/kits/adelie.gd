extends BattleKit
## Adelie the fencer: a quick lunge with a fish as a little sword; whoever hits may lunge again at once. Her star: a whole school of silver fish
## jumps out of the snow and rushes over the arena, whoever is in the way is carried off.

const THROW := {"snow": 10.0, "speed": 4.7, "load": 1.1, "pause": 0.26, "range": 4.4, "aim": "dash",
	"throw": [{"do": "dash", "fly": 12.0, "seconds": 0.28, "damage": 2.4, "push": 6.0, "wide": 1.2, "upright": true}, {"do": "own", "what": "fence"}]}
const STAR := {"need": 9.0, "aim": "line", "reach": 7.0, "long": 0.7, "blocks": [{"do": "own", "what": "school", "at": 0.12}]}
const CLIPS: Array[String] = ["fish_thrust", "fish_school", "splash"]
const THROW_SOUND: Array = ["fish_thrust", -9.0, 1.1]
const STAR_SOUND: Array = ["fish_school", -1.0, 1.0]
const THROW_MOVE := "lunge"
const STAR_MOVE := "command"
const FAST := 8.0
const LONG := 2.1
const WIDE := 1.75
const FISH := 34

var _fence := 0.0
var _seen := 0
var _touche := false
var _left := 0.0
var _at := Vector2.ZERO
var _way := Vector2.RIGHT
var _hit := 0
var _again := 0.0
var _sword: Node3D
var _fishes: MultiMesh
var _node: MultiMeshInstance3D
var _drops := 0.0
var _show_age := 9.0


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	if block.what == "fence":
		_fence = 0.36
		_seen = 0
		return
	_left = LONG
	_way = me.show_way
	_at = me.at - _way * 2.0
	_hit = 0
	_again = 0.0


func fallen() -> void:
	_fence = 0.0


func step(delta: float) -> void:
	if _fence > 0.0:
		_fence -= delta
		if me.marks != _seen and me.dash > 0.0:  # touché
			_seen = me.marks
			me.ammo = minf(3.0, me.ammo + 0.5)
			me.dash = minf(me.dash, 0.05)  # and she stands in front of the one she has touched
			_touche = true
	if _left <= 0.0:
		return
	_left -= delta
	var goal := Vector2.ZERO
	var least := 7.0
	for who in enemies():
		var to := who.at - _at
		if to.length() < least and not _hit & (1 << who.index) and absf(_way.angle_to(to)) < 1.5:
			least = to.length()
			goal = to
	if goal != Vector2.ZERO:
		_way = Vector2.from_angle(rotate_toward(_way.angle(), goal.angle(), 1.8 * delta))
	_at += _way * FAST * delta
	_again += delta
	if _again > 0.55:
		_again = 0.0
		_hit = 0
	for who in enemies():
		if who.safe > 0.0 or who.at.distance_to(_at) > WIDE * me.star_more:
			continue
		if not _hit & (1 << who.index):
			_hit |= 1 << who.index
			battle._strike(who, 1.6 * me.star_more, _way, 3.0, me, false)
		who.push = _way * FAST * 0.7
	for who in friends():  # a cool shower: they run
		if who.at.distance_to(_at) < WIDE * me.star_more:
			who.fast = maxf(who.fast, 2.0)


# --- the pictures ---

func ready() -> void:
	_sword = prop("fishsword")
	_fishes = MultiMesh.new()
	_fishes.transform_format = MultiMesh.TRANSFORM_3D
	_fishes.mesh = BattleMeshes._merge(BattleModel.make("silverfish"))
	_fishes.instance_count = FISH
	_node = MultiMeshInstance3D.new()
	_node.multimesh = _fishes
	_node.custom_aabb = AABB(Vector3(-20, -1, -16), Vector3(40, 12, 32))
	_node.hide()
	field.add_child(_node)


func show(delta: float) -> void:
	_show_age += delta
	_sword.visible = on() and _show_age < 0.42
	if _sword.visible:
		var to := me.facing
		var out := smoothstep(0.0, 0.07, _show_age) * smoothstep(0.42, 0.32, _show_age)
		var side := to.orthogonal()
		_sword.position = Vector3(me.at.x + to.x * (0.30 + 0.45 * out) + side.x * 0.12, 1.02, me.at.y + to.y * (0.30 + 0.45 * out) + side.y * 0.12)
		_sword.rotation = Vector3(-0.10 + 0.12 * sin(_show_age * 60.0) * out, atan2(to.x, to.y), PI / 2.0 - 0.35)
		_sword.scale = Vector3(1.4, 1.7, 1.25) * (0.35 + 0.65 * out)
	if _touche:
		_touche = false
		effects.puff(Vector3(me.at.x + me.facing.x * 1.3, 1.1, me.at.y + me.facing.y * 1.3), Color("#ffe14d"), 0.09, 5.0, 0.4, false, 90.0)
	var rushing := _left > 0.0 and battle != null and not battle.over
	_node.visible = rushing
	if not rushing:
		return
	var age := LONG - _left
	var side := _way.orthogonal()
	var turn := atan2(_way.x, _way.y)
	var big := minf(1.0, age * 5.0) * minf(1.0, _left * 4.0 + 0.05) * me.star_more
	for i in FISH:
		var across := (fmod(i * 0.618, 1.0) - 0.5) * 2.0
		var along := (fmod(i * 0.382 + 0.2, 1.0) - 0.5) * 2.0
		var shape := sqrt(maxf(0.0, 1.0 - along * along * 0.8))
		var phase := age * 7.5 + i * 1.7
		var at := _at + side * across * shape * WIDE * 0.95 + _way * (along * 1.7 + 0.15 * sin(phase * 0.7))
		var high := 0.18 + 0.95 * absf(sin(phase * 0.5)) + 0.25 * fmod(i * 0.77, 1.0)
		var nose := 0.55 * cos(phase * 0.5) * signf(sin(phase * 0.5))
		_fishes.set_instance_transform(i, Transform3D((Basis(Vector3.UP, turn + 0.22 * sin(age * 24.0 + i)) * Basis(Vector3.RIGHT, -nose) * Basis(Vector3.BACK, 0.9 * sin(i * 2.1))).scaled(Vector3.ONE * big * (1.4 + 0.4 * fmod(i * 0.53, 1.0))),
			Vector3(at.x, high, at.y)))
	_drops -= delta
	if _drops <= 0.0:
		_drops = 0.06
		var at := _at + side * randf_range(-1.0, 1.0) * WIDE - _way * randf_range(0.5, 1.8)
		effects.puff(Vector3(at.x, 0.15, at.y), [Color("#8fd8fb"), Color.WHITE][randi() % 2], 0.08, 4.5, 0.5, false, 45.0)


func block(what: Dictionary, _at_: Vector2) -> void:
	if what.do != "own":
		return
	if what.what == "fence":
		_show_age = 0.0
		effects.puff(Vector3(me.at.x, 0.1, me.at.y), Color("#f4faff"), 0.07, 3.6, 0.4, false, 35.0, Vector3(-me.show_way.x, 0.7, -me.show_way.y))
	else:
		effects.puff(Vector3(_at.x, 0.2, _at.y), Color("#8fd8fb"), 0.13, 7.0, 0.7, true, 60.0)
		sound("splash", -7.0, 0.9)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"lunge":  # en garde!
			m.to(0.06, {"fwd_r": 1.6, "lift_r": 0.45, "lift_l": 1.5, "fwd_l": -0.6, "bend": 0.30, "twist": 0.35, "lz": 0.24, "rz": -0.16, "jaw": 0.6, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.24)
			m.rest(0.22, PenguinMove.BACK)
		"command":  # the wing calls the fish and shows them the way
			m.to(0.12, {"lift_r": 1.95, "fwd_r": 0.3, "squash": 0.10, "nod": -0.25, "jaw": 1.0, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.12, {"lift_r": 0.7, "fwd_r": 1.8, "bend": 0.22, "twist": 0.4, "squash": 0.0}, PenguinMove.BACK)
			m.wait(0.35)
			for i in 2:
				m.to(0.12, {"y": 0.2, "lift": 1.5, "twist": 0.0, "bend": 0.0}, PenguinMove.OUT)
				m.to(0.12, {"y": 0.0, "lift": 0.9}, PenguinMove.IN)
			m.rest(0.25)
		_:
			return null
	return m
