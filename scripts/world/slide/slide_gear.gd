class_name SlideGear
extends Node3D
## What the penguin slides on (docs/references/slide_gear.jpg): how it looks, how the penguin sits on it and what it is good at.
## slide.gd puts it on its rig; the workshop (scripts/ui/slide_workshop.gd) shows the same on the turntable. Prices: Catalog.SLIDE_GEAR.
##   ring    bounces off the first snowman after every gate          tray    faster, spins in the air
##   tub     takes coins from far away                                surf    jumps high, coins for jumps
##   melon   shoots seeds at snowmen                                  carpet  glides long after ramps
##   bob     the fastest                                              cloud   powers last longer
##   sledge  every third coin counts double

## stance, up = height of the penguin over the gear's floor, back = metres backwards, turn = where it looks, lift = how high the gear floats.
const SEATS: Dictionary[String, Dictionary] = {
	"ring": {"mesh": "Ring", "stance": "sit", "up": 0.04, "back": 0.0},
	"tray": {"mesh": "Tray", "stance": "belly", "up": 0.06, "back": 0.0},
	"tub": {"mesh": "Tub", "stance": "sit", "up": 0.34, "back": 0.10},
	"surf": {"mesh": "Surf", "stance": "stand", "up": 0.215, "back": 0.10, "turn": 1.15},
	"melon": {"mesh": "Melon", "stance": "sit", "up": 0.40, "back": 0.0},
	"carpet": {"mesh": "Carpet", "stance": "sit", "up": 0.0, "back": 0.10, "lift": 0.42},
	"bob": {"mesh": "Bob", "stance": "sit", "up": 0.24, "back": 0.30},
	"cloud": {"mesh": "Cloud", "stance": "belly", "up": 0.40, "back": 0.26, "lift": 0.10},
	"sledge": {"mesh": "Sledge", "stance": "sit", "up": 0.44, "back": 0.16},
}
const FASTER: Dictionary[String, float] = {"tray": 1.5, "bob": 4.0}
## Metres to the side from which coins still jump in.
const REACH: Dictionary[String, float] = {"tub": 0.8}
## Stronger jumps, and how much of the earth's pull is left in the air.
const JUMP: Dictionary[String, float] = {"surf": 1.35, "ring": 1.1}
const FALL: Dictionary[String, float] = {"carpet": 0.55, "cloud": 0.85}
const LONGER: Dictionary[String, float] = {"cloud": 1.4}
const JUMP_COINS := 3
const SEED_TIME := 3.0
const SEED_FAR := 20.0

static var _meshes: Dictionary[String, Mesh] = {}
static var _waves: ShaderMaterial

var id := "belly"
var _node: Node3D
var _parts: Array[MeshInstance3D] = []
var _time := 0.0
var _away := 0.0
var _spin := 0.0
var _size := 1.0


static func mesh(what: String) -> Mesh:
	if _meshes.is_empty():
		_meshes = SlideTheme._meshes("res://assets/models/slide_gear.glb")
		for one in _meshes:
			var look := _meshes[one].surface_get_material(0) as StandardMaterial3D
			look.vertex_color_use_as_albedo = true
			look.roughness = {"G_Tray": 0.18, "G_Sledge": 0.25, "G_Cloud": 0.95, "G_Foam": 0.8}.get(one, 0.35)
			look.metallic = {"G_Tray": 0.45, "G_Sledge": 0.35}.get(one, 0.0)
	return _meshes["G_" + what]


## Puts the gear under the penguin; "belly" = nothing at all.
func wear(what: String, species: String) -> void:
	id = what
	if is_instance_valid(_node):
		_node.queue_free()
	_node = null
	_parts.clear()
	if not SEATS.has(id):
		return
	var body: Array = [Penguin.SHAPES[species]["body"].x, Penguin.SHAPES[species]["top"]]
	_size = clampf(float(body[0]) / 0.43, 0.92, 1.6)
	if SEATS[id].stance == "belly":
		_size = maxf(_size, clampf(float(body[1]) / 1.6, 0.92, 1.4))
	_node = Node3D.new()
	add_child(_node)
	_node.scale = Vector3.ONE * _size
	_add(SEATS[id].mesh)
	if id == "tub":
		_add("Foam")
	if id == "carpet":
		if _waves == null:
			_waves = ShaderMaterial.new()
			_waves.shader = load("res://assets/shaders/slide_carpet.gdshader")
		_parts[0].material_override = _waves


func _add(what: String) -> void:
	var part := MeshInstance3D.new()
	part.mesh = mesh(what)
	_node.add_child(part)
	_parts.append(part)


func has_gear() -> bool:
	return SEATS.has(id)


func stance() -> String:
	return SEATS[id].stance if has_gear() else "belly"


func faster() -> float:
	return FASTER.get(id, 0.0)


## Moves the gear and the penguin on it. Both are children of a node whose floor is y = floor_ and whose penguin looks along +z.
## away 0..1: the gear stands beside the penguin (the end of a ride). spin: turns in the air, 0..1. swerve: metres a second to the side.
func step(delta: float, runner: Penguin, floor_: float, on: bool, beside := false, spin := 0.0, swerve := 0.0) -> void:
	_time += delta
	visible = on and has_gear()
	if not visible:
		return
	var seat := SEATS[id]
	_away = move_toward(_away, 1.0 if beside else 0.0, delta * 1.6)
	var t := smoothstep(0.0, 1.0, _away)
	var lift: float = seat.get("lift", 0.0)
	var bob := 0.0
	match id:
		"carpet":
			bob = 0.07 * sin(_time * 2.6)
		"cloud":
			bob = 0.05 * sin(_time * 3.1)
		"tub":
			bob = 0.012 * sin(_time * 21.0)
	var turn := Basis(Vector3.UP, TAU * spin)
	if id == "melon":  # a slice rocks
		turn = turn * Basis(Vector3.RIGHT, 0.09 * sin(_time * 4.4))
	elif id == "ring":
		turn = turn * Basis(Vector3.UP, swerve * -0.10)
	elif id == "surf":
		turn = turn * Basis(Vector3.BACK, swerve * -0.035)
	if beside:
		turn = Basis.IDENTITY
	position = Vector3(1.55 * t, floor_ + (lift + bob) * _size + sin(t * PI) * 0.8, 0.7 * t)
	basis = turn * Basis(Vector3.UP, PI)
	if id == "tub" and _parts.size() > 1:
		_parts[1].position.y = 0.015 * sin(_time * 5.0)
	var up := (float(seat.up) + lift + bob) * _size
	var at := turn * Vector3(0, up * (1.0 - t), -float(seat.back) * _size * (1.0 - t))
	runner.transform = Transform3D(turn * Basis(Vector3.UP, float(seat.get("turn", 0.0)) * (1.0 - t)), Vector3(0, floor_, 0) + at)
