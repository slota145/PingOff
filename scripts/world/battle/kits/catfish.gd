extends BattleKit
## Half a cat, half a fish: a little snow kitten with a fish tail hops to the nearest enemy and leaves paw prints. Its star: a giant laughing cat
## fish swims through the snow, and a whole swarm of snow kittens hops along.

const THROW := {"snow": 8.0, "speed": 4.4, "load": 1.95, "pause": 0.36, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "kitten_fish", "fly": 9.0, "size": 0.32, "damage": 1.65, "turn": 1.6, "hop": 0.65}}]}
const STAR := {"need": 12.0, "aim": "line", "reach": 7.5, "long": 1.5, "blocks": [{"do": "own", "at": 0.2},
	{"do": "shots", "at": 0.35, "times": 6, "every": 0.17, "wobble": 0.95, "shot": {"look": "kitten_fish", "fly": 7.5, "size": 0.30, "damage": 0.7, "turn": 3.5, "hop": 0.75, "far": 12.0}}]}
const LOOKS := {"kitten_fish": ["kitten_fish", 0.23, "front", ["#eef5ff"]]}
const SPLATS := {"kitten_fish": [Color("#f6fbff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["kitten_mew", "catfish_swarm", "splash"]
const THROW_SOUND: Array = ["kitten_mew", -9.0, 1.1]
const STAR_SOUND: Array = ["catfish_swarm", -2.0, 1.0]
const THROW_MOVE := "paw"
const STAR_MOVE := "call"
## The giant: seconds it swims, metres in a second, how near it bumps.
const LONG := 1.7
const FAST := 7.0
const WIDE := 1.45
const PRINTS := 48
const STAY := 1.6

var _left := 0.0
var _at := Vector2.ZERO
var _way := Vector2.RIGHT
var _hit := 0
var _giant: Node3D
var _tail: Node3D
var _fins: Array[Node3D] = []
var _snow: CPUParticles3D
var _paws: MultiMesh
var _paw_at := PackedVector3Array()
var _paw_turn := PackedFloat32Array()
var _paw_age := PackedFloat32Array()
var _next := 0
## Where each flying thing left its last print.
var _last: Dictionary[int, Vector2] = {}
var _was := false
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = LONG
	_hit = 0
	_way = me.show_way
	_at = me.at - _way * 0.8


func fallen() -> void:
	_left = 0.0


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	var goal := Vector2.ZERO
	var least := 7.0
	for who in enemies():  # a little towards the next one ahead
		var to := who.at - _at
		if not _hit & (1 << who.index) and who.visible and to.length() < least and to.dot(_way) > 0.0:
			least = to.length()
			goal = to
	if goal != Vector2.ZERO:
		_way = _way.rotated(clampf(_way.angle_to(goal), -1.7 * delta, 1.7 * delta))
	_at += _way * FAST * delta
	if battle.arena.outside(_at + _way * 0.6) and _way.dot(_at) > 0.0:
		_left = minf(_left, 0.3)  # dives at the rim
	for who in enemies():
		if not _hit & (1 << who.index) and who.at.distance_to(_at + _way * 0.4) < WIDE * me.star_more:
			_hit |= 1 << who.index
			battle._touch_with(who, {"dizzy": 0.8})
			battle._strike(who, 1.75 * me.star_more, _way + (who.at - _at).normalized() * 0.8, 9.0, me, false)


# --- the pictures ---

func ready() -> void:
	_giant = prop("giant_catfish")
	_tail = _giant.find_child("Tail") as Node3D
	_fins = [_giant.find_child("FinL") as Node3D, _giant.find_child("FinR") as Node3D]
	_snow = (field as BattleShows)._foam(BattleMeshes.of("snow"), 34, 1.7, 0.7)
	_snow.initial_velocity_max = 4.2
	_snow.gravity = Vector3(0, -8, 0)
	_paws = MultiMesh.new()
	_paws.transform_format = MultiMesh.TRANSFORM_3D
	_paws.mesh = _paw()
	_paws.instance_count = PRINTS
	_paws.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _paws
	node.material_override = BattleMeshes.film(Color(0.36, 0.56, 0.80, 0.75))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-26, -1, -20), Vector3(52, 12, 40))
	field.add_child(node)
	_paw_at.resize(PRINTS)
	_paw_turn.resize(PRINTS)
	_paw_age.resize(PRINTS)
	_paw_age.fill(9.0)


## The print of a paw, flat, 0.2 m wide, its toes at +Z.
static func _paw() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for one: Array in [[0.0, -0.02, 0.080, 0.062], [-0.085, 0.055, 0.030, 0.038], [-0.030, 0.095, 0.030, 0.042], [0.030, 0.095, 0.030, 0.042], [0.085, 0.055, 0.030, 0.038]]:
		for i in 10:
			for k: int in [-1, i, i + 1]:
				var a := k * TAU / 10.0
				tool.set_color(Color.WHITE)
				tool.set_normal(Vector3.UP)
				tool.add_vertex(Vector3(one[0], 0, one[1]) + (Vector3.ZERO if k < 0 else Vector3(cos(a) * float(one[2]), 0, sin(a) * float(one[3]))))
	return tool.commit()


func show(delta: float) -> void:
	_time += delta
	_walk(delta)
	var on := _left > 0.0 and not battle.over
	if on != _was:
		_was = on
		effects.puff(Vector3(_at.x, 0.3, _at.y), Color("#f6fbff"), 0.13, 6.5, 0.8, true, 75.0)
		if on:
			sound("splash", -9.0, 0.8)
	_giant.visible = on
	_snow.emitting = on
	if not on:
		return
	var age := LONG - _left
	# up out of the snow, over the waves, and down again; it leans back a little, so that one sees its face
	var up := lerpf(-1.9, 0.42, minf(smoothstep(0.0, 0.28, age), smoothstep(0.0, 0.32, _left)))
	_giant.position = Vector3(_at.x, up + 0.24 * sin(age * 7.5), _at.y)
	var tilt := -0.55 * smoothstep(0.35, 0.0, age) + 0.65 * smoothstep(0.40, 0.0, _left) - 0.24 - 0.13 * cos(age * 7.5)
	_giant.basis = Basis(Vector3.RIGHT, -0.42) * Basis(Vector3.UP, atan2(_way.x, _way.y) + 0.10 * sin(_time * 9.0)) * Basis(Vector3.RIGHT, tilt)
	_giant.scale = Vector3.ONE * 0.95 * me.star_more
	_tail.rotation.y = 0.60 * sin(_time * 14.0)
	for i in 2:
		_fins[i].rotation.z = (0.35 + 0.35 * sin(_time * 12.0)) * (1.0 if i else -1.0)
	_snow.position = Vector3(_at.x, 0.1, _at.y) + Vector3(_way.x, 0, _way.y) * 0.4


## Paw prints behind every kitten: left, right, left...
func _walk(delta: float) -> void:
	for shot in battle.shots:
		if not shot.alive or shot.owner != me or shot.look != "kitten_fish" or battle.over:
			continue
		if shot.age < 0.05 or not _last.has(shot.number):
			_last[shot.number] = shot.at
		elif _last[shot.number].distance_to(shot.at) > 0.42:
			_last[shot.number] = shot.at
			_next = (_next + 1) % PRINTS
			var side := shot.velocity.normalized().orthogonal() * (0.11 if _next % 2 else -0.11)
			_paw_at[_next] = Vector3(shot.at.x + side.x, 0.055, shot.at.y + side.y)
			_paw_turn[_next] = atan2(shot.velocity.x, shot.velocity.y)
			_paw_age[_next] = 0.0
	var count := 0
	for i in PRINTS:
		_paw_age[i] += delta
		if _paw_age[i] < STAY and not battle.over:
			var size := 1.25 * minf(1.0, (STAY - _paw_age[i]) * 2.5)
			_paws.set_instance_transform(count, Transform3D(Basis(Vector3.UP, _paw_turn[i]).scaled(Vector3(size, 1, size)), _paw_at[i]))
			count += 1
	_paws.visible_instance_count = count


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"paw":  # a soft push with the paw: off you go
			m.to(0.05, {"fwd_r": 1.9, "lift_r": 0.7, "twist": 0.40, "bend": 0.24, "jaw": 0.7, "joy": 1.0, "squash": -0.06}, PenguinMove.OUT)
			m.to(0.12, {"fwd_r": 1.4, "lift_r": 0.5, "twist": 0.55, "bend": 0.18, "tilt": -0.07}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"call":  # takes a breath: MEOW! And waves them on
			m.to(0.16, {"squash": -0.14, "nod": 0.22, "lift": 0.4, "fwd": 0.8}, PenguinMove.OUT)
			m.to(0.12, {"squash": 0.13, "nod": -0.34, "lift": 1.5, "fwd": 0.6, "jaw": 1.2, "joy": 1.0}, PenguinMove.BACK)
			m.wait(0.40)
			for i in 4:
				m.to(0.12, {"tilt": 0.10 if i % 2 == 0 else -0.10, "lift_r": 1.9 if i % 2 == 0 else 1.2, "fwd_r": 1.1, "nod": -0.12, "jaw": 0.7})
			m.rest(0.25)
		_:
			return null
	return m
