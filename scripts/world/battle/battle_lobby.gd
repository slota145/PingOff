class_name BattleLobby
extends Node3D
## Choosing the team: the player's penguin on the highest podium, two friends beside it, a fort in the evening light behind.
## A tapped penguin shows how it throws and what its star does.

const PODIUMS: Array[Vector3] = [Vector3(0, 1.5, 0), Vector3(-3.0, 1.0, 0), Vector3(3.0, 0.8, 0)]
const TALL: Array[float] = [1.75, 1.45, 1.45]

var team: Array[String] = ["", "", ""]
var penguins: Array[Penguin] = [null, null, null]
var _show: Array[Dictionary] = []
var _parts: Array[MeshInstance3D] = []
var _flags: Array[ShaderMaterial] = []
var _flakes: CPUParticles3D
var _time := 0.0
var _demo := 0.0
var _turn := 0
## The sparks of the penguin fly behind what it throws here, too.
var _sparks: BattleSparks


func _ready() -> void:
	add_child(BattleModel.make("team"))
	_sparks = BattleSparks.new()
	add_child(_sparks)
	for cloth: MeshInstance3D in find_children("Cloth*", "MeshInstance3D", true, false):
		var wave := ShaderMaterial.new()
		wave.shader = load("res://assets/shaders/flutter.gdshader")
		wave.set_shader_parameter("high", 0.10)
		cloth.material_override = wave
		_flags.append(wave)
	for i in 18:
		var part := MeshInstance3D.new()
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.hide()
		add_child(part)
		_parts.append(part)
	_flakes = CPUParticles3D.new()
	_flakes.mesh = Puff.ball(Color("#f4fbff"), 0.035)
	_flakes.amount = 50
	_flakes.lifetime = 6.0
	_flakes.preprocess = 6.0
	_flakes.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_flakes.emission_box_extents = Vector3(9, 0.2, 5)
	_flakes.position = Vector3(0, 7, 1)
	_flakes.direction = Vector3(0.3, -1, 0)
	_flakes.gravity = Vector3.ZERO
	_flakes.initial_velocity_min = 0.7
	_flakes.initial_velocity_max = 1.4
	add_child(_flakes)


## A round of one or two: only so many stand here.
func set_team(three: Array[String], count := 3) -> void:
	for i in 3:
		if i >= count:
			team[i] = ""
			if is_instance_valid(penguins[i]):
				penguins[i].queue_free()
			penguins[i] = null
			continue
		if team[i] == three[i] and is_instance_valid(penguins[i]):
			continue
		team[i] = three[i]
		if is_instance_valid(penguins[i]):
			penguins[i].queue_free()
		var who := Penguin.new()
		who.species = three[i]
		who.playful = i > 0
		who.pitch = Catalog.PITCH[three[i]]
		who.snow = Save.snow(three[i])
		var shape: Dictionary = Penguin.SHAPES[three[i]]
		who.scale = Vector3.ONE * TALL[i] / (float(shape.head_z) + float(shape.head))
		who.position = PODIUMS[i]
		who.rotation.y = [0.0, 0.30, -0.30][i]
		add_child(who)
		Wear.dress(who, Save.worn(three[i]))
		BattleModel.dress(who, "blue")
		penguins[i] = who
		who.scale *= 0.6
		who.create_tween().tween_property(who, "scale", who.scale / 0.6, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		if i == 0:
			_sparks.smoke = Save.battle_worn(three[0], "spark")
			_show.clear()
			for part in _parts:
				part.hide()
			_demo = 0.9
			_turn = 0


## New sparks: a throw with them. A new dance: it dances.
func show_own(kind: String) -> void:
	_sparks.smoke = Save.battle_worn(team[0], "spark")
	if kind == "spark":
		_turn = 0
		_demo = 0.35
	elif is_instance_valid(penguins[0]):
		var id := Save.battle_worn(team[0], "dance")
		_show.clear()
		_demo = 5.0
		penguins[0].trick(id if id != "" else "dance")


## Shows a throw, the next time the star.
func demo() -> void:
	var who := penguins[0]
	if not is_instance_valid(who):
		return
	var star := _turn % 2 == 1
	_turn += 1
	_demo = 5.0
	var species := team[0]
	var blocks: Array = BattleStyles.star_of(species).blocks if star else BattleStyles.throw_of(species).throw
	BattleMeshes.learn(species)
	if star:
		who.trick("signature")
	else:
		BattleMoves.throw(who, Catalog.THROWS[species])
	_show.clear()
	for block: Dictionary in blocks:
		if not block.has("shot"):
			continue
		var mine: bool = not star and Save.battle.look != "" and not block.shot.has("soft") and not block.has("once") and block.do != "orbit"  # the funny snowball
		var count := mini(16, int(block.get("count", 1)) * int(block.get("times", 1)))
		for i in count:
			if _show.size() >= _parts.size():
				return
			var side := (float(i) / (count - 1) - 0.5) if count > 1 else 0.0
			var turn := i * TAU / count if block.do == "orbit" or block.has("ring") else side * (2.4 if star else 1.2)
			_show.append({"look": Save.battle.look if mine else block.shot.look, "size": maxf(0.26, minf(0.6, block.shot.size)), "from": 0.4 * float(star) + (0.06 * i if star and not (block.do == "orbit" or block.has("ring")) else 0.0), "turn": turn,
				"rain": block.do == "rain", "ring": block.do == "orbit" or block.has("ring"), "high": 1.0 + 0.5 * (i % 3), "number": i})


func _process(delta: float) -> void:
	_time += delta
	for flag in _flags:
		flag.set_shader_parameter("time", _time)
	_demo -= delta
	if _demo <= 0.0 and visible:
		demo()
	var middle := PODIUMS[0] + Vector3(0, 0.9, 0)
	for i in _parts.size():
		var part := _parts[i]
		if i >= _show.size():
			part.visible = false
			continue
		var one := _show[i]
		one.from -= delta
		var t := -float(one.from) / 1.3
		part.visible = t > 0.0 and t < 1.0
		if not part.visible:
			continue
		part.mesh = BattleMeshes.of(one.look)
		var at := middle
		if one.rain:  # comes down in front of the podium
			at += Vector3((one.number * 0.618 - floorf(one.number * 0.618) - 0.5) * 4.2, 3.2 - 4.0 * t * t, 1.5 + 0.5 * (one.number % 3))
		elif one.ring:
			var way: float = one.turn + t * 1.5
			at += Vector3(sin(way) * (0.9 + 1.7 * t), 0.1 + cos(way) * (0.8 + 0.9 * t), 0.5)
		else:
			at += Vector3(sin(one.turn * 0.7 + 0.5), 0, cos(one.turn * 0.7 + 0.5)) * 6.0 * t + Vector3(0.35, sin(t * PI) * 0.9 - 1.2 * t, 0.3)
		var info: Array = BattleMeshes.info(one.look)
		part.position = at
		if t < 0.06:
			_sparks.forget(i)
		_sparks.follow(i, at)
		part.scale = Vector3.ONE * float(one.size) / float(info[1]) * minf(1.0, minf(t * 8.0, (1.0 - t) * 8.0))
		part.rotation = Vector3(t * 7.0, one.turn, 0) if info[2] in ["roll", "tumble", "spin"] else Vector3(0, one.turn * 0.7 + 0.5, 0) if info[2] == "fly" else Vector3(0, 0.3 * sin(t * 9.0), 0)


## Which penguin is under the finger: 0..2, -1 = none.
func tapped(camera: Camera3D, at: Vector2) -> int:
	for i in 3:
		if is_instance_valid(penguins[i]) and penguins[i].hit(camera, at):
			return i
	return -1
