class_name Trail
extends Node3D
## The snowy trail of "the last one on the floe" (docs/references/trail_scene.jpg): after every round the penguin walks on over the stones, collects what
## waits beside them, and at the end of each land there is a treasure and a gate to the next one. Everything already belongs to the player (Save.trail_walk);
## here it is only shown.

const FILE := "res://assets/models/trail/%s.glb"
const LAND := 40.0
const STONES := 20
const ICE := Color("#bfeaff")
const GOLD := Color("#ffcb3d")
## Colours of the sky from the top down, light of the sun, light from all sides, stars and aurora of every land.
const LANDS: Dictionary[String, Dictionary] = {
	"forest": {"sky": ["#4a5fae", "#8f7cc4", "#e2a3b4", "#ffd2b0"], "sun": "#fff0dc", "power": 0.80, "all": "#b9c8f5", "much": 0.62, "stars": 0.7, "aurora": 0.75, "fog": "#cdbde6"},
	"park": {"sky": ["#2f7fd6", "#6fb6ef", "#ffd9b8", "#ffe9cf"], "sun": "#fff1d6", "power": 0.90, "all": "#cfdcff", "much": 0.62, "stars": 0.0, "aurora": 0.0, "fog": "#dfeaff"},
	"volcano": {"sky": ["#5b3a78", "#b0526f", "#ff9a5c", "#ffd08a"], "sun": "#ffe0b8", "power": 0.80, "all": "#e6c0d2", "much": 0.60, "stars": 0.1, "aurora": 0.0, "fog": "#eab7a4"},
	"space": {"sky": ["#120f3d", "#2c2470", "#6a3fa6", "#c07ad0"], "sun": "#eae4ff", "power": 0.74, "all": "#a9a4ee", "much": 0.72, "stars": 1.0, "aurora": 0.55, "fog": "#6f5cb0"},
}

## Every lap is another time: the first as above, then (over the colours of the lands, mixed so much): night with aurora, sunset, snowstorm, rainbow, a feast
## with fireworks, and from the beginning. snow = how many flakes fall.
const TIMES: Array[Dictionary] = [
	{"mix": 0.0, "stone": "#bfeaff"},
	{"mix": 0.86, "sky": ["#0a1238", "#173a74", "#2a7f98", "#86d8c4"], "sun": "#bcd0ff", "power": 0.42, "all": "#8ea4f2", "much": 0.62, "stars": 1.0, "aurora": 1.0, "fog": "#4f7fa6", "stone": "#9fb6ff"},
	{"mix": 0.86, "sky": ["#5c3b95", "#d8587a", "#ff9448", "#ffdc82"], "sun": "#ffc58a", "power": 0.88, "all": "#f0b6c6", "much": 0.58, "stars": 0.15, "aurora": 0.0, "fog": "#ffc09a", "stone": "#ffd0b8"},
	{"mix": 0.82, "sky": ["#7f96b8", "#a3b8d3", "#c9d8ea", "#e6eef7"], "sun": "#e6efff", "power": 0.48, "all": "#cfdcf8", "much": 0.72, "stars": 0.0, "aurora": 0.0, "fog": "#d3dff0", "stone": "#c9d8f5", "snow": 260, "wind": 5.0},
	{"mix": 0.80, "sky": ["#3d9bea", "#86ccff", "#ffd9ee", "#fff0c4"], "sun": "#fff4da", "power": 0.90, "all": "#d6e2ff", "much": 0.62, "stars": 0.0, "aurora": 0.0, "fog": "#e8e4ff", "stone": "#ffc8ea", "rainbow": true},
	{"mix": 0.84, "sky": ["#150c42", "#47207c", "#a63d8c", "#ff9c70"], "sun": "#ffdcf0", "power": 0.60, "all": "#c0a2ea", "much": 0.66, "stars": 0.9, "aurora": 0.0, "fog": "#a470b8", "stone": "#ffe08a", "fireworks": true, "snow": 40, "wind": 0.6},
]
const SKY_SPARKS: Array[Color] = [Color("#ffe14d"), Color("#ff6fa6"), Color("#7fe0ff"), Color("#9dff9d"), Color("#ffb04a")]

@onready var camera: Camera3D = %Camera
@onready var hud: TrailHud = %Hud

## walk, prize or wait
var state := "wait"
var penguin: Penguin
var _sun: DirectionalLight3D
var _air: Environment
var _sky: MeshInstance3D
var _aurora: ShaderMaterial
var _stars: MeshInstance3D
var _stones: MultiMesh
var _steps: MultiMesh
## The lands that are built: number -> node; what lies at each stone of this walk: number of the step -> node.
var _built: Dictionary[int, Node3D] = {}
var _prizes: Dictionary[int, Node3D] = {}
var _lids: Dictionary[int, Node3D] = {}
var _spins: Array[Array] = []
var _steam: Array[Array] = []
var _look := 0.0
var _slide := 0.0
var _free := false
var _finger := -1
var _moved := 0.0
var _time := 0.0
var _hop := 1.0
var _hop_from := Vector3.ZERO
var _hop_to := Vector3.ZERO
var _next_step := 0.0
var _flakes: MultiMesh
var _rainbow: MeshInstance3D
var _next_rocket := 1.5
var _lap_sky := -1


static func mesh(what: String) -> Mesh:
	if _meshes.has(what):
		return _meshes[what]
	var scene: Node = (load(FILE % what) as PackedScene).instantiate()
	var found: Mesh
	for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		found = node.mesh
		break
	scene.free()
	for i in found.get_surface_count():
		found.surface_set_material(i, FloeScenery._paint())
	_meshes[what] = found
	return found


static var _meshes: Dictionary[String, Mesh] = {}


## The middle of the path.
static func bend(x: float) -> float:
	return 2.4 * sin(TAU * x / 20.0)


## Where the stone of a step stands (all lands in one row; the second walk begins at the first stone again). -1 = in front of the first one.
static func stone_at(step: int) -> Vector3:
	if step < 0:
		return Vector3(-0.4, 0, bend(-0.4))
	var i := step % (LANDS.size() * STONES)
	var x := i / STONES * LAND + 1.5 + 1.9 * (i % STONES)
	return Vector3(x, 0, bend(x))


## Prizes lie behind the path and before it by turns, never in front of the penguin's face.
static func prize_at(step: int) -> Vector3:
	var at := stone_at(step)
	if step % STONES == STONES - 1:  # the chest under the gate
		return Vector3(at.x + 2.0, 0, bend(at.x + 2.0))
	if step % STONES == 0:  # beside the foot of the gate
		return at + Vector3(0.9, 0, 3.3)
	return at + (Vector3(0.0, 0, -2.0) if step % 2 == 1 else Vector3(0.0, 0, 2.0))


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("trail_song" if Music.SONGS.has("trail_song") else "floe_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.play_pressed.connect(func() -> void: Game.go(Game.FLOE))
	hud.home_pressed.connect(func() -> void:
		_free = false
		_slide = 0.0)
	_make_air()
	_stones = _many(mesh("stone"), 80, self)
	_steps = _many(mesh("stone_steps"), 80, self)
	var who: String = Floe.favourite
	penguin = Slide._penguin(who if who in Save.penguins else Save.penguins[0])
	penguin.scale = Vector3.ONE * minf(1.2, 1.75 / float(Penguin.SHAPES[penguin.species].top))
	add_child(penguin)
	Save.floe_tasks()
	_new_lap()
	var at := stone_at(Save.floe.seen - 1) if not _lap_starts(Save.floe.seen) else stone_at(-1)
	penguin.position = at + Vector3(0, 0.25, 0)
	_hop_to = penguin.position
	penguin.rotation.y = 0.5
	_look = at.x
	_build_near()
	hud.set_up(_unseen_coins())
	hud.show_lap(lap_number())
	_light(1.0)
	_see()
	state = "walk" if Save.floe.seen < Save.floe.steps else "wait"
	_next_step = 0.9
	if not Save.floe.gifts.is_empty():
		state = "prize"
		get_tree().create_timer(0.9).timeout.connect(_hand_over)


## Things from chests that were passed when there were only coins in them.
func _hand_over() -> void:
	if not is_inside_tree():
		return
	if Save.floe.gifts.is_empty():
		state = "walk"
		_next_step = 0.35
		return
	var id: String = Save.floe.gifts.pop_front()
	Save.save_game()
	penguin.trick("dance")
	hud.show_prize(id, _hand_over)


## 1 = the first walk along the trail. On the last stone it is still the old one.
func lap_number() -> int:
	return _lap() / (LANDS.size() * STONES) + 1


func _now() -> Dictionary:
	return TIMES[(lap_number() - 1) % TIMES.size()]


func _lap_starts(step: int) -> bool:
	return step % (LANDS.size() * STONES) == 0


func _unseen_coins() -> int:
	var sum := 0
	for step in range(Save.floe.seen, Save.floe.steps):
		sum += int(Save.trail_prize(step).coins)
	return sum


## The step whose lap is shown: behind the last gate the new lap begins with its first hop, not on the last stone.
var _lap_of := 0


## Everything lies in its place again (the beginning, and a new walk after the last gate).
func _new_lap() -> void:
	for i in _built.keys():
		_built[i].queue_free()
	_built.clear()
	_lap_of = Save.floe.seen
	_prizes.clear()
	_lids.clear()
	_spins.clear()
	_steam.clear()
	_paint_stones()


func _lap() -> int:
	return _lap_of / (LANDS.size() * STONES) * LANDS.size() * STONES


func _paint_stones() -> void:
	var done: int = Save.floe.seen - _lap()
	var ice := Color(_now().stone as String)
	for i in LANDS.size() * STONES:
		var at := stone_at(i)
		var way := bend(at.x + 0.5) - bend(at.x - 0.5)
		var many := _steps if i < done else _stones
		var k := i if i < done else i - done
		many.set_instance_transform(k, Transform3D(Basis(Vector3.UP, -atan(way)), at))
		many.set_instance_custom_data(k, (GOLD if i < done else ice).srgb_to_linear())
	_steps.visible_instance_count = done
	_stones.visible_instance_count = LANDS.size() * STONES - done


func _many(what: Mesh, most: int, to: Node3D) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = what
	many.instance_count = most
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.custom_aabb = AABB(Vector3(-5, -5, -8), Vector3(170, 10, 16))
	to.add_child(node)
	return many


## Lands round the camera; the others are not there.
func _build_near() -> void:
	for i in range(-1, LANDS.size() + 1):
		var near := _look > i * LAND - 34.0 and _look < (i + 1) * LAND + 34.0
		if near and not _built.has(i):
			_build(i)
		elif not near and _built.has(i) and (_look < i * LAND - 44.0 or _look > (i + 1) * LAND + 44.0):
			_built[i].queue_free()
			_built.erase(i)
			for step in _prizes.keys():
				if (step - _lap()) / STONES == i:
					_prizes.erase(step)
			_lids.erase(i)
			_spins = _spins.filter(func(one: Array) -> bool: return one[2] != i)
			_steam = _steam.filter(func(one: Array) -> bool: return one[2] != i)


## i = -1 and 4: only the ground goes on, so that the world has no end.
func _build(i: int) -> void:
	var node := Node3D.new()
	node.position.x = i * LAND
	add_child(node)
	_built[i] = node
	var id: String = LANDS.keys()[clampi(i, 0, LANDS.size() - 1)]
	_put(node, mesh("land_" + id), Vector3.ZERO)
	if i < 0 or i >= LANDS.size():
		return
	_put(node, mesh("gate_" + id), Vector3(39.6, 0, bend(39.6)))
	for one: Dictionary in _moving().get(id, []):
		var stand := Node3D.new()
		stand.position = Vector3(one.at[0], one.at[1], one.at[2])
		stand.rotation.y = float(one.get("turn", 0.0))
		node.add_child(stand)
		var cabins: MultiMesh = null
		if one.has("seats"):
			cabins = _many(mesh(one.seats.model), int(one.seats.count), stand)
			cabins.visible_instance_count = cabins.instance_count
			for k in cabins.instance_count:
				cabins.set_instance_custom_data(k, FloeScenery.TINTS[k % FloeScenery.TINTS.size()].srgb_to_linear())
		_spins.append([_put(stand, mesh(one.model), Vector3.ZERO), float(one.spin), i, cabins, float(one.seats.radius) if cabins else 0.0])
		_turn(_spins[-1], 0.0)
	for at: Array in _moving().get("steam", {}).get(id, []):
		_steam.append([node, Vector3(at[0], at[1], at[2]), i])
	for k in STONES:
		var step := _lap() + i * STONES + k
		_lay(node, step)


## The big wheel turns, its cabins stay upright.
func _turn(one: Array, delta: float) -> void:
	var wheel: Node3D = one[0]
	wheel.rotation.z = fposmod(wheel.rotation.z + float(one[1]) * delta, TAU)
	var cabins: MultiMesh = one[3]
	if cabins:
		for k in cabins.instance_count:
			var a := wheel.rotation.z + TAU * k / cabins.instance_count
			cabins.set_instance_transform(k, Transform3D(Basis(), Vector3(cos(a), sin(a), 0) * float(one[4])))


static func _moving() -> Dictionary:
	if _moves.is_empty() and FileAccess.file_exists("res://assets/models/trail/lands.json"):
		_moves = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/trail/lands.json"))
	return _moves


static var _moves := {}


static func _hinge() -> Vector3:
	var at: Array = _moving().get("chest", {}).get("hinge", [0, 0.56, -0.43])
	return Vector3(at[0], at[1], at[2])


static func _wide_open() -> float:
	return float(_moving().get("chest", {}).get("open", -1.25))


func _put(to: Node3D, what: Mesh, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = what
	node.position = at
	to.add_child(node)
	return node


## The prize of one step on its mound.
func _lay(land: Node3D, step: int) -> void:
	var at := prize_at(step) - land.position
	var taken: bool = step < Save.floe.seen
	if step % STONES == STONES - 1:
		var chest := _put(land, mesh("chest"), at)
		chest.rotation.y = -0.45
		chest.scale = Vector3.ONE * 1.35
		var lid := _put(chest, mesh("chest_lid"), _hinge())
		lid.rotation.x = _wide_open() if taken else 0.0
		_lids[step / STONES % LANDS.size()] = lid
		var inside: String = Save.trail_prize(step).id
		if step >= LANDS.size() * STONES and inside and not taken:  # what is worth walking for
			var sign_ := _float_picture(land, inside, at + Vector3(0, 2.35, 0))
			sign_.set_meta("big", 1.25)
			_prizes[step] = sign_
		return
	_put(land, mesh("mound"), at).rotation.y = step * 1.3
	if taken:
		return
	var prize := Save.trail_prize(step)
	var node: Node3D
	if prize.has("gift"):
		node = _put(land, mesh("gift"), at + Vector3(0, 0.42, 0))
		node.rotation.y = 0.35
	elif prize.coins > 0:
		node = _put(land, mesh("coins"), at + Vector3(0, 0.45, 0))
		node.scale = Vector3.ONE * (0.85 + 0.005 * minf(60.0, prize.coins))
	elif (prize.id as String).begins_with("gun_"):
		node = _put(land, FloeKit.mesh(prize.id), at + Vector3(0, 1.0, 0))
		node.scale = Vector3.ONE * 1.7
		node.rotation = Vector3(0, PI / 2.0 + 0.35, 0)
		node.set_meta("floats", true)
	else:
		var thin := (prize.id as String).begins_with("smoke_")
		node = _float_picture(land, prize.id, at + Vector3(0, 1.35 if thin else 1.15, 0))
		if thin:
			node.set_meta("big", 1.35)
	_prizes[step] = node


func _float_picture(land: Node3D, id: String, at: Vector3) -> MeshInstance3D:
	var node := _put(land, _picture(load(Hud.ART % id)), at)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("floats", true)
	node.set_meta("flat", true)
	return node


static func _picture(texture: Texture2D) -> Mesh:
	var paper := QuadMesh.new()
	paper.size = Vector2.ONE * 1.35
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_texture = texture
	paper.material = look
	return paper


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_time += delta
	_move_penguin(delta)
	if state == "walk":
		_next_step -= delta
		if _next_step <= 0.0:
			_step()
	for step in _prizes:
		var node := _prizes[step]
		if is_instance_valid(node) and node.has_meta("floats"):
			node.position.y += cos(_time * 2.2 + step) * 0.10 * delta
			if node.has_meta("flat"):
				node.global_basis = camera.global_basis * Basis(Vector3.BACK, 0.07 * sin(_time * 1.7 + step)).scaled(Vector3.ONE * float(node.get_meta("big", 1.0)))
			else:
				node.rotation.y = PI / 2.0 - 0.2 + 0.45 * sin(_time * 0.9 + step)
	for one in _spins:
		_turn(one, delta)
	for one in _steam:
		if randf() < delta * 1.2 and absf((one[0] as Node3D).position.x + (one[1] as Vector3).x - _look) < 16.0:
			Puff.burst(one[0], one[1], 3, 25.0, 0.9, Color("#ffffff"), 0.13, 1.8, Vector3.UP, 0.4)
	if _finger < 0:
		_look += _slide * delta
		_slide *= exp(-3.0 * delta)
		if not _free:
			_look = lerpf(_look, penguin.position.x + (1.0 if state == "wait" else 0.0), 1.0 - exp(-3.2 * delta))
	_look = clampf(_look, 0.0, LANDS.size() * LAND - 2.0)
	hud.lap_at(camera.unproject_position(penguin.position + Vector3(0, 2.5, 0)))
	_weather(delta)
	hud.show_way_back(_free and absf(_look - penguin.position.x) > 9.0, _look > penguin.position.x)
	_build_near()
	_light(1.0 - exp(-4.0 * delta))
	_see()


## Hop to the next stone.
func _step() -> void:
	if Save.floe.seen >= Save.floe.steps:
		state = "wait"
		penguin.trick("hop")
		hud.ready_to_play()
		return
	var step: int = Save.floe.seen
	if step > 0 and _lap_starts(step) and _lap_of < step:
		hud.flash()  # through the last gate, and all begins again
		_new_lap()
		_hop_to = stone_at(-1) + Vector3(0, 0.25, 0)
		penguin.position = _hop_to
		_look = 0.0
		_next_step = 1.7
		Sounds.play(self, "portal", -8.0)
		Sounds.play(self, "party_popper", -7.0)
		penguin.trick("hop")
		hud.new_lap(lap_number())
		for i in 4:
			Puff.burst(self, penguin.position + Vector3(0, 1.2, 0), 14, 60.0, 5.5, SKY_SPARKS[i], 0.07, 1.4)
		return
	_free = false
	_hop_from = penguin.position
	_hop_to = stone_at(step) + Vector3(0, 0.25, 0)
	_hop = 0.0
	_next_step = 99.0
	Sounds.play(self, "jump", -12.0, randf_range(1.0, 1.15))


func _move_penguin(delta: float) -> void:
	if _hop >= 1.0:
		var face := 0.5 if state != "walk" else PI / 2.0
		penguin.rotation.y = lerp_angle(penguin.rotation.y, face, 1.0 - exp(-6.0 * delta))
		return
	var way := _hop_to - _hop_from
	_hop = minf(1.0, _hop + delta / (0.42 * maxf(1.0, way.length() / 2.6)))
	penguin.position = _hop_from.lerp(_hop_to, _hop) + Vector3(0, sin(_hop * PI) * (0.75 + (1.5 if way.length() > 3.0 else 0.0)), 0)
	penguin.rotation.y = lerp_angle(penguin.rotation.y, atan2(way.x, way.z), 1.0 - exp(-14.0 * delta))
	penguin.waddle = 1.0
	if _hop >= 1.0:
		penguin.waddle = 0.0
		_landed()


func _landed() -> void:
	var step: int = Save.floe.seen
	Save.floe.seen = step + 1
	Save.save_game()
	_paint_stones()
	Sounds.play(self, "trail_step", -7.0, 1.0 + 0.06 * (step % 8))
	Puff.burst(self, _hop_to, 12, 70.0, 2.6, Color("#ffe27a"), 0.05, 0.7)
	var prize := Save.trail_prize(step)
	var last := step % STONES == STONES - 1
	_next_step = 0.55
	if last:
		var sign_: Node3D = _prizes.get(step)
		_prizes.erase(step)
		if is_instance_valid(sign_):
			sign_.queue_free()
		_open(step, prize)
		return
	var node: Node3D = _prizes.get(step)
	_prizes.erase(step)
	var at := camera.unproject_position(prize_at(step) + Vector3(0, 0.9, 0))
	if is_instance_valid(node):
		var gone := node.create_tween()
		gone.tween_property(node, "position", node.position + Vector3(0, 0.9, 0), 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		gone.tween_property(node, "scale", Vector3.ONE * 0.05, 0.15)
		gone.tween_callback(node.queue_free)
	Puff.burst(self, prize_at(step) + Vector3(0, 1.0, 0), 16, 80.0, 3.0, Color("#fff3b0"), 0.05, 0.8)
	if prize.has("gift"):
		Sounds.play(self, "gift_break", -7.0)
		for i in 3:
			Puff.burst(self, prize_at(step) + Vector3(0, 0.9, 0), 12, 70.0, 4.6, SKY_SPARKS[i], 0.06, 1.0)
	if prize.coins > 0:
		hud.coins(at, prize.coins)
		_next_step = 0.9
	else:
		_show(prize.id)


## The treasure at the end of a land.
func _open(step: int, prize: Dictionary) -> void:
	state = "prize"
	Sounds.play(self, "trail_treasure", -4.0)
	var lid: Node3D = _lids.get(step / STONES % LANDS.size())
	if is_instance_valid(lid):
		lid.create_tween().tween_property(lid, "rotation:x", _wide_open(), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var at := prize_at(step) + Vector3(0, 1.2, 0)
	for i in 5:
		get_tree().create_timer(0.35 + i * 0.22).timeout.connect(func() -> void:
			if is_inside_tree():
				Puff.burst(self, at, 16, 50.0, 5.5, [Color("#ffe14d"), Color("#ff8fb5"), Color("#7fe0ff"), Color("#9dff9d")][i % 4], 0.07, 1.3))
	get_tree().create_timer(1.3).timeout.connect(func() -> void:
		if not is_inside_tree():
			return
		if prize.id:
			_show(prize.id)
		else:
			state = "walk"
			_next_step = 1.2
			hud.coins(camera.unproject_position(at), prize.coins))


## A thing in the middle of the screen; the walk goes on when it has been put on or closed.
func _show(id: String) -> void:
	state = "prize"
	penguin.trick("dance")
	hud.show_prize(id, func() -> void:
		state = "walk"
		_next_step = 0.35)


func _see() -> void:
	var at := Vector3(_look, 0, bend(clampf(_look, 0, LANDS.size() * LAND)) * 0.35)
	camera.position = Vector3(at.x - 1.4, 5.7, 11.4 + at.z * 0.5)
	camera.look_at(Vector3(at.x + 1.0, 1.95, at.z - 0.6))
	_sky.position = Vector3(camera.position.x, 0, -48)
	_stars.position = _sky.position + Vector3(0, 0, 1)


## Light and sky between two lands flow one into the other.
func _light(_k: float) -> void:
	var place := clampf(_look / LAND, 0.0, LANDS.size() - 0.001)
	var i := int(place)
	var t := smoothstep(0.86, 1.0, place - i) * 0.5 if i < LANDS.size() - 1 else 0.0
	var other := mini(i + 1, LANDS.size() - 1)
	if place - i < 0.14 and i > 0:
		other = i - 1
		t = 0.5 - smoothstep(0.0, 0.14, place - i) * 0.5
	var a: Dictionary = LANDS.values()[i]
	var b: Dictionary = LANDS.values()[other]
	var now := _now()
	var mix: float = now.mix
	var c: Dictionary = now if mix > 0.0 else a
	_sun.light_color = Color(a.sun as String).lerp(Color(b.sun as String), t).lerp(Color(c.sun as String), mix)
	_sun.light_energy = lerpf(lerpf(a.power, b.power, t), c.power, mix)
	_air.ambient_light_color = Color(a.all as String).lerp(Color(b.all as String), t).lerp(Color(c.all as String), mix)
	_air.ambient_light_energy = lerpf(lerpf(a.much, b.much, t), c.much, mix)
	_air.fog_light_color = Color(a.fog as String).lerp(Color(b.fog as String), t).lerp(Color(c.fog as String), mix)
	_aurora.set_shader_parameter("strength", lerpf(lerpf(a.aurora, b.aurora, t), c.aurora, mix))
	_stars.transparency = 1.0 - lerpf(lerpf(a.stars, b.stars, t), c.stars, mix)
	_stars.visible = _stars.transparency < 0.95
	var key := Vector3(i, other, snappedf(t, 0.02))
	if key != _sky_key or _lap_sky != _lap():
		_sky_key = key
		_lap_sky = _lap()
		_sky.mesh = _gradient(a.sky, b.sky, t, c.sky, mix)


var _sky_key := Vector3(-1, 0, 0)


## A big painted cloth far behind.
func _gradient(a: Array, b: Array, t: float, c: Array, mix: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var high: Array[float] = [46.0, 17.0, 6.0, -14.0]
	for row in 3:
		var up := Color(a[row] as String).lerp(Color(b[row] as String), t).lerp(Color(c[row] as String), mix)
		var down := Color(a[row + 1] as String).lerp(Color(b[row + 1] as String), t).lerp(Color(c[row + 1] as String), mix)
		for corner: Array in [[-1, 0], [1, 0], [1, 1], [-1, 0], [1, 1], [-1, 1]]:
			tool.set_color(up if corner[1] == 0 else down)
			tool.add_vertex(Vector3(corner[0] * 90.0, high[row + corner[1]], 0))
	return tool.commit()


## Snowflakes in the wind, the rainbow and the fireworks of a lap.
func _weather(delta: float) -> void:
	var now := _now()
	var count: int = now.get("snow", 0)
	_flakes.visible_instance_count = count
	var wind: float = now.get("wind", 0.0)
	for i in count:
		var own := fposmod(i * 0.618034, 1.0)
		var fall := 1.6 + own * 1.4
		var x := fposmod(i * 7.13 + _time * -wind * (0.7 + own * 0.6) - _look, 30.0) - 15.0
		var y := fposmod(i * 3.77 - _time * fall, 11.0) - 0.5
		var z := fposmod(i * 4.91, 13.0) - 5.5
		_flakes.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (0.07 + 0.09 * own)), Vector3(_look + x + 0.25 * sin(_time * 1.3 + i), y, z)))
	_rainbow.visible = now.has("rainbow")
	_rainbow.position = Vector3(camera.position.x + 5.0 - (_look - LANDS.size() * LAND / 2.0) * 0.06, -8.0, -45.0)
	if not now.has("fireworks"):
		return
	_next_rocket -= delta
	if _next_rocket <= 0.0:
		_next_rocket = randf_range(0.7, 1.7)
		var seen := get_viewport().get_visible_rect().size  # over the trees, between the buttons
		var at := camera.project_position(seen * Vector2(randf_range(0.10, 0.90), randf_range(0.17, 0.36)), 22.0)
		var tint: Color = SKY_SPARKS.pick_random()
		Puff.burst(self, at, 34, 180.0, 6.5, tint, 0.17, 1.5, Vector3.UP, -2.2)
		Puff.burst(self, at, 14, 180.0, 3.0, Color.WHITE, 0.13, 1.1, Vector3.UP, -2.0)
		if randf() < 0.35:
			Sounds.play(self, "fireworks", -24.0, randf_range(0.9, 1.15))


func _make_weather() -> void:
	var flake := SphereMesh.new()
	flake.radius = 0.5
	flake.height = 1.0
	flake.radial_segments = 6
	flake.rings = 3
	flake.material = FloeSparks._film(false)
	_flakes = _many(flake, 260, self)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for band in FloeSparks.RAINBOW.size():
		for i in 40:
			for corner: Array in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var a: float = PI * (i + corner[0]) / 40.0
				var far: float = 27.0 - (band + corner[1]) * 1.05
				tool.set_color(Color(FloeSparks.RAINBOW[band], 0.62))
				tool.add_vertex(Vector3(cos(a) * far, sin(a) * far * 0.86, 0))
	_rainbow = MeshInstance3D.new()
	_rainbow.mesh = tool.commit()
	var look := FloeSparks._film(true)
	look.disable_fog = true
	_rainbow.material_override = look
	_rainbow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_rainbow)


func _make_air() -> void:
	_make_weather()
	_sun = DirectionalLight3D.new()
	_sun.rotation = Vector3(deg_to_rad(-52), deg_to_rad(-34), 0)
	_sun.shadow_enabled = Game.shadows()
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 42.0
	add_child(_sun)
	_air = Environment.new()
	_air.background_mode = Environment.BG_COLOR
	_air.background_color = Color("#8f7cc4")
	_air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_air.fog_enabled = true
	_air.fog_mode = Environment.FOG_MODE_DEPTH
	_air.fog_density = 0.75
	_air.fog_depth_begin = 24.0
	_air.fog_depth_end = 62.0
	var world := WorldEnvironment.new()
	world.environment = _air
	add_child(world)
	_sky = MeshInstance3D.new()
	var look := FloeSparks._film(false)
	look.disable_fog = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.vertex_color_is_srgb = true
	_sky.material_override = look
	_sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_sky)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var random := RandomNumberGenerator.new()
	random.seed = 7
	for i in 90:
		var at := Vector3(random.randf_range(-45, 45), random.randf_range(5, 24), 0)
		var big := random.randf_range(0.05, 0.12) * (2.4 if i % 11 == 0 else 1.0)
		for k in 4:  # a little star with four points
			var out_ := Vector3(cos(k * PI / 2), sin(k * PI / 2), 0) * big * 2.0
			var side := Vector3(-out_.y, out_.x, 0) * 0.18
			for p: Vector3 in [out_, side, -side]:
				tool.set_color(Color("#fff6da"))
				tool.add_vertex(at + p)
	_stars = MeshInstance3D.new()
	_stars.mesh = tool.commit()
	var glow := FloeSparks._film(true)
	glow.disable_fog = true
	_stars.material_override = glow
	_stars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_stars)
	_aurora = ShaderMaterial.new()
	_aurora.shader = load("res://assets/shaders/football_aurora.gdshader")
	for i in 2:
		tool = SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var wide := 24
		for k in wide:
			for corner: Array in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var u := float(k + corner[0]) / wide
				tool.set_uv(Vector2(u, corner[1]))
				tool.add_vertex(Vector3((u - 0.5) * 96.0, 6.0 + 3.0 * sin(u * 7.0 + i * 2.0) + i * 4.0 + corner[1] * 13.0, 0))
		var curtain := MeshInstance3D.new()
		curtain.mesh = tool.commit()
		curtain.material_override = _aurora
		curtain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		curtain.position = Vector3(i * 14.0, 0, 2.0 + i)
		_sky.add_child(curtain)


func _on_quality_changed() -> void:
	if is_instance_valid(_sun):
		_sun.shadow_enabled = Game.shadows()


## A finger moves the trail to look what comes; a tap on a prize makes it jump.
func _unhandled_input(event: InputEvent) -> void:
	var touch := event as InputEventScreenTouch
	if touch:
		if touch.pressed and _finger < 0:
			_finger = touch.index
			_slide = 0.0
			_moved = 0.0
		elif not touch.pressed and touch.index == _finger:
			_finger = -1
			if _moved < 14.0:
				_tap(touch.position)
		return
	var drag := event as InputEventScreenDrag
	if drag and drag.index == _finger and state != "prize":
		_moved += drag.relative.length()
		if _moved > 14.0:
			_free = true
		var k := 13.0 / maxf(1.0, get_viewport().get_visible_rect().size.y)
		_look -= drag.relative.x * k
		_slide = clampf(-drag.velocity.x * k, -40.0, 40.0)


func _tap(at: Vector2) -> void:
	var best := -1
	var near := 110.0
	for step in _prizes:
		var node := _prizes[step]
		if is_instance_valid(node) and absf(node.global_position.x - _look) < 14.0:
			var far := camera.unproject_position(node.global_position).distance_to(at)
			if far < near:
				near = far
				best = step
	if best < 0:
		if camera.unproject_position(penguin.position + Vector3(0, 0.7, 0)).distance_to(at) < 120.0 and state == "wait":
			penguin.trick(Save.floe.dance if Save.floe.dance else "hop")
			penguin.quack()
		return
	var node := _prizes[best]
	if node.has_meta("jumps"):
		return
	node.set_meta("jumps", true)
	Sounds.play(self, "boing", -10.0, 1.2)
	var up := node.create_tween()
	up.tween_property(node, "position:y", node.position.y + 0.6, 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	up.tween_property(node, "position:y", node.position.y, 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	up.tween_callback(func() -> void: node.remove_meta("jumps"))


func go_back() -> void:
	if hud.close_window():
		return
	Game.go(Game.FLOE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
